"""Pure authorization policy for future operator API; not yet wired to HTTP."""
from dataclasses import dataclass
from typing import FrozenSet, Mapping

@dataclass(frozen=True)
class Operator:
    role: str
    sites: FrozenSet[str] = frozenset()

def may_read(operator: Operator, computer_id: str, assignments: Mapping[str, str]) -> bool:
    if not computer_id:
        return False
    if operator.role == "it_admin":
        return True
    if operator.role != "site_reader":
        return False
    site = assignments.get(computer_id)
    return bool(site and site in operator.sites)

def scoped_snapshot(snapshot: dict, operator: Operator, assignments: Mapping[str, str]) -> dict:
    devices = [d for d in snapshot["devices"] if may_read(operator, d["computer_id"], assignments)]
    return {
        "generated_at_utc": snapshot["generated_at_utc"],
        "stale_after_seconds": snapshot["stale_after_seconds"],
        "devices": devices,
        "total": len(devices),
        "online": sum(d["status"] == "online" for d in devices),
        "no_recent_contact": sum(d["status"] == "no_recent_contact" for d in devices),
    }
