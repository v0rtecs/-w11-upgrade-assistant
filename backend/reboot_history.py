"""Read-only reboot history query; caller must authorize the computer ID."""
from boot_events import parse_utc

def read_reboot_history(db, computer_id, limit=50, now=None):
    if not isinstance(computer_id, str) or not 1 <= len(computer_id) <= 128:
        raise ValueError("invalid computer_id")
    if type(limit) is not int or not 1 <= limit <= 200:
        raise ValueError("invalid limit")
    import datetime as dt
    clock = parse_utc(now) if now is not None else dt.datetime.now(dt.timezone.utc)
    rows = db.execute("""SELECT boot_id, heartbeat_gap_seconds,
        boot_to_observation_seconds, boot_duration_ms, first_received_at_utc
        FROM reboot_observations WHERE computer_id=?
        ORDER BY first_received_at_utc DESC, boot_id DESC LIMIT ?""",
        (computer_id, limit)).fetchall()
    result = []
    for boot, gap, uptime, duration, received in rows:
        age = (clock - parse_utc(received)).total_seconds()
        status = "available" if duration is not None else (
            "pending" if age < 600 else "unavailable")
        result.append(dict(boot_id=boot, heartbeat_gap_seconds=gap,
            boot_to_observation_seconds=uptime, boot_duration_ms=duration,
            first_received_at_utc=received, boot_metric_status=status))
    return result
