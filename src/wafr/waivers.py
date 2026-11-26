"""Risk-acceptance register. Waivers expire; expired waivers are surfaced, never honored."""
from __future__ import annotations

from datetime import date
from fnmatch import fnmatch

REQUIRED = ("control_id", "resource", "owner", "justification", "expires")


def validate_waiver(w: dict) -> None:
    missing = [k for k in REQUIRED if not w.get(k)]
    if missing:
        raise ValueError(f"waiver missing fields: {missing}")
    date.fromisoformat(w["expires"])


def is_active(w: dict, as_of: date) -> bool:
    return date.fromisoformat(w["expires"]) >= as_of


def match(w: dict, finding) -> bool:
    if w["control_id"] != finding.control_id:
        return False
    if w.get("cloud") and w["cloud"] != finding.cloud:
        return False
    return fnmatch(finding.resource_id, w["resource"])
