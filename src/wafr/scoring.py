"""Scoring. Severity-weighted, evidence-aware, with a critical-finding cap."""
from __future__ import annotations

from .models import SEVERITY_WEIGHT

RATINGS = [(90, "Strong"), (75, "Adequate"), (60, "Needs Improvement"), (0, "At Risk")]


def score(results, controls_by_id) -> float | None:
    num = den = 0.0
    for r in results:
        scored = r.evaluated - r.unknown
        if scored <= 0:
            continue
        w = SEVERITY_WEIGHT[controls_by_id[r.control_id].severity]
        num += w * (scored - r.failing) / scored
        den += w
    return round(100 * num / den, 1) if den else None


def rating(overall: float | None, critical_open: int) -> str:
    if overall is None:
        return "Insufficient Evidence"
    label = next(name for floor, name in RATINGS if overall >= floor)
    if critical_open and label in ("Strong", "Adequate"):
        return "Needs Improvement"   # open critical findings cap the rating
    return label


def evidence_coverage(results) -> float | None:
    ev = sum(r.evaluated for r in results)
    if not ev:
        return None
    return round(100 * (ev - sum(r.unknown for r in results)) / ev, 1)
