"""Read-side WUA projection; caller must authorize device access first."""
from datetime import datetime, timezone
from wua_snapshot_store import read_snapshot
from wua_activity import activity_label

def project_wua(conn, device_id, *, online, now=None):
    """Never expose a historical snapshot as current for an offline device."""
    now = now or datetime.now(timezone.utc)
    if online is not True:
        return {"state": "not_verifiable", "sampled_at_utc": None}
    sample = read_snapshot(conn, device_id, now)
    if sample is None:
        return {"state": "unknown", "sampled_at_utc": None}
    return {"state": activity_label(sample, now),
            "sampled_at_utc": sample["sampled_at_utc"]}
