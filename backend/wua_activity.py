"""Optional heartbeat WUA snapshot validation; no database side effects."""
from datetime import datetime, timezone

def normalize_activity(sample, now=None):
    """Return a fresh canonical snapshot or None. Never coerce unknown to false."""
    now = now or datetime.now(timezone.utc)
    if not isinstance(sample, dict) or type(sample.get("schema_version")) is not int or sample["schema_version"] != 1:
        return None
    stamp = sample.get("sampled_at_utc")
    if not isinstance(stamp, str):
        return None
    try:
        dt = datetime.fromisoformat(stamp.replace("Z", "+00:00"))
        if dt.tzinfo is None:
            return None
        age = (now - dt).total_seconds()
    except (ValueError, TypeError, OverflowError):
        return None
    if not 0 <= age <= 180:
        return None
    result = {"schema_version": 1, "sampled_at_utc": dt.astimezone(timezone.utc).isoformat()}
    for key in ("wua_busy", "wua_reboot_required"):
        if key not in sample or (sample[key] is not None and type(sample[key]) is not bool):
            return None
        result[key] = sample[key]
    return result

def activity_label(sample, now=None):
    value = normalize_activity(sample, now)
    if value is None:
        return "unknown"
    if value["wua_busy"] is True:
        return "busy"
    if value["wua_reboot_required"] is True:
        return "reboot_required"
    if value["wua_busy"] is False and value["wua_reboot_required"] is False:
        return "idle"
    return "unknown"
