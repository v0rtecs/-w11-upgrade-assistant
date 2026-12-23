"""Latest WUA snapshot per authenticated device; independent of heartbeat liveness."""
import json
from datetime import datetime, timezone
from wua_activity import normalize_activity

def init_store(conn):
    conn.execute("""CREATE TABLE IF NOT EXISTS wua_snapshot (
        device_id TEXT PRIMARY KEY, sampled_us INTEGER NOT NULL, payload TEXT NOT NULL
    )""")

def save_snapshot(conn, device_id, sample, now=None):
    """Caller owns transaction and must supply authenticated device identity."""
    value = normalize_activity(sample, now)
    if value is None:
        return False
    dt = datetime.fromisoformat(value["sampled_at_utc"])
    delta = dt - datetime(1970, 1, 1, tzinfo=timezone.utc)
    stamp = (delta.days * 86400 + delta.seconds) * 1000000 + delta.microseconds
    cur = conn.execute("""INSERT INTO wua_snapshot(device_id, sampled_us, payload)
        VALUES (?, ?, ?) ON CONFLICT(device_id) DO UPDATE SET
        sampled_us=excluded.sampled_us, payload=excluded.payload
        WHERE excluded.sampled_us > wua_snapshot.sampled_us""",
        (device_id, stamp, json.dumps(value)))
    return cur.rowcount == 1

def read_snapshot(conn, device_id, now=None):
    row = conn.execute("SELECT payload FROM wua_snapshot WHERE device_id=?", (device_id,)).fetchone()
    return normalize_activity(json.loads(row[0]), now) if row else None
