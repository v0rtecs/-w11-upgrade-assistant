"""Compute reboot observations without claiming exact downtime. Python 3.9+."""
from boot_events import parse_utc

def reboot_metrics(previous_boot_id, boot_id, previous_received_at,
                   received_at, observed_at):
    """Call only with consecutive accepted heartbeats and server receipt times.
    Missing/invalid clock relationships produce None, not zero.
    """
    if not previous_boot_id or not boot_id:
        return None
    old_boot, new_boot = map(parse_utc, (previous_boot_id, boot_id))
    if new_boot <= old_boot:
        return None
    received = parse_utc(received_at)
    observed = parse_utc(observed_at)
    gap = None
    if previous_received_at is not None:
        delta = (received - parse_utc(previous_received_at)).total_seconds()
        if delta >= 0:
            gap = delta
    uptime = (observed - new_boot).total_seconds()
    return {
        "boot_id": new_boot.isoformat(),
        "heartbeat_gap_seconds": gap,
        "boot_to_observation_seconds": uptime if uptime >= 0 else None,
        "boot_duration_ms": None,
        "first_received_at_utc": received.isoformat(),
    }
