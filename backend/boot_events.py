"""Idempotent heartbeat/boot-change recorder. Python 3.9+, standard library only.
This is a storage component, NOT a network endpoint. Authenticate HTTPS requests upstream.
"""
import datetime as dt
import sqlite3
from contextlib import nullcontext

def parse_utc(value):
    if not isinstance(value, str):
        raise ValueError("timestamp must be a string")
    parsed = dt.datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        raise ValueError("timestamp must include timezone")
    return parsed.astimezone(dt.timezone.utc)

def init_db(db):
    db.execute("""CREATE TABLE IF NOT EXISTS devices (
        computer_id TEXT PRIMARY KEY, boot_id TEXT, last_seen_utc TEXT NOT NULL
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS events (
        id INTEGER PRIMARY KEY AUTOINCREMENT, computer_id TEXT NOT NULL,
        event_type TEXT NOT NULL, previous_boot_id TEXT, boot_id TEXT NOT NULL,
        received_at_utc TEXT NOT NULL,
        UNIQUE(computer_id, event_type, boot_id)
    )""")

def migrate_metrics(db):
    """Run inside the serialized write transaction."""
    if "last_received_at_utc" not in {row[1] for row in db.execute("PRAGMA table_info(devices)")}:
        db.execute("ALTER TABLE devices ADD COLUMN last_received_at_utc TEXT")
    db.execute("""CREATE TABLE IF NOT EXISTS reboot_observations (
        computer_id TEXT NOT NULL, boot_id TEXT NOT NULL,
        heartbeat_gap_seconds REAL, boot_to_observation_seconds REAL,
        boot_duration_ms INTEGER, first_received_at_utc TEXT NOT NULL,
        PRIMARY KEY(computer_id, boot_id)
    )""")

def apply_boot_metric(db, cid, boot, payload):
    """Enrich an existing observation only; never create a reboot from telemetry."""
    metric = payload.get("boot_metric")
    if not isinstance(metric, dict) or metric.get("probe_status") != "ok":
        return
    try:
        metric_boot = parse_utc(metric.get("boot_id")).isoformat()
    except (ValueError, TypeError, OverflowError):
        return
    duration = metric.get("boot_duration_ms")
    if metric_boot != boot or type(duration) is not int or not 0 < duration <= 86400000:
        return
    db.execute("""UPDATE reboot_observations SET boot_duration_ms=?
        WHERE computer_id=? AND boot_id=? AND boot_duration_ms IS NULL""",
        (duration, cid, boot))

def record_heartbeat(db, payload, received_at=None):
    """Returns first_seen, unchanged, boot_changed, stale, or probe_error.
    Caller must serialize writes per SQLite database (BEGIN IMMEDIATE).
    """
    cid = payload.get("computer_id")
    if not isinstance(cid, str) or not (1 <= len(cid) <= 128):
        raise ValueError("invalid computer_id")
    now = parse_utc(received_at or dt.datetime.now(dt.timezone.utc).isoformat())
    observed = parse_utc(payload["observed_at_utc"])
    if observed > now + dt.timedelta(minutes=5):
        raise ValueError("observation too far in future")
    status = payload.get("probe_status")
    boot = payload.get("boot_id")
    if status == "ok":
        boot_dt = parse_utc(boot)
        if boot_dt > observed + dt.timedelta(minutes=2):
            raise ValueError("boot later than observation")
        boot = boot_dt.isoformat()
    elif status == "error":
        boot = None
    else:
        raise ValueError("invalid probe_status")
    with (nullcontext() if db.in_transaction else db):
        db.execute("BEGIN IMMEDIATE") if not db.in_transaction else None
        migrate_metrics(db)
        old = db.execute("SELECT boot_id,last_seen_utc,last_received_at_utc FROM devices WHERE computer_id=?", (cid,)).fetchone()
        if old and observed <= parse_utc(old[1]):
            return "stale"
        if not old:
            db.execute("INSERT INTO devices (computer_id,boot_id,last_seen_utc,last_received_at_utc) VALUES (?,?,?,?)", (cid, boot, observed.isoformat(), now.isoformat()))
            return "first_seen" if boot else "probe_error"
        previous = old[0]
        if boot and previous and parse_utc(boot) < parse_utc(previous):
            return "stale"
        effective = boot or previous
        db.execute("UPDATE devices SET boot_id=?,last_seen_utc=?,last_received_at_utc=? WHERE computer_id=?",
                   (effective, observed.isoformat(), now.isoformat(), cid))
        if boot is None:
            return "probe_error"
        if previous and previous != boot:
            db.execute("""INSERT OR IGNORE INTO events
                (computer_id,event_type,previous_boot_id,boot_id,received_at_utc)
                VALUES (?,?,?,?,?)""", (cid, "BOOT_CHANGED", previous, boot, now.isoformat()))
            from reboot_metrics import reboot_metrics
            metrics = reboot_metrics(previous, boot, old[2], now.isoformat(), observed.isoformat())
            if metrics:
                db.execute("""INSERT OR IGNORE INTO reboot_observations
                    (computer_id,boot_id,heartbeat_gap_seconds,boot_to_observation_seconds,
                     boot_duration_ms,first_received_at_utc) VALUES (?,?,?,?,?,?)""",
                    (cid, metrics["boot_id"], metrics["heartbeat_gap_seconds"],
                     metrics["boot_to_observation_seconds"], metrics["boot_duration_ms"],
                     metrics["first_received_at_utc"]))
            apply_boot_metric(db, cid, boot, payload)
            return "boot_changed"
        apply_boot_metric(db, cid, boot, payload)
        return "unchanged"
