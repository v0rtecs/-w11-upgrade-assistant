"""Bridge authenticated heartbeat ingestion and WUA snapshot storage."""
from datetime import datetime, timezone
from wua_snapshot_store import save_snapshot

def ingest_wua(conn, device_id, heartbeat, *, historical, now=None):
    """Call after authentication, inside caller's transaction.
    Historical envelopes never update the live diagnostic projection.
    Return whether a newer valid snapshot was stored; never commit here.
    """
    if historical is not False or not isinstance(heartbeat, dict):
        return False
    if not isinstance(device_id, str) or not device_id.strip():
        raise ValueError("authenticated device identity required")
    return save_snapshot(conn, device_id, heartbeat.get("wua_activity"),
                         now or datetime.now(timezone.utc))
