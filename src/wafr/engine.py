"""Check engine: evaluates cloud-agnostic controls over normalized resources.

Design rules (see docs/adr/0002-unknown-is-not-pass.md):
  * A missing property is UNKNOWN, never PASS and never FAIL.
  * Unknown evidence is excluded from the score but surfaced as an evidence gap.
"""
from __future__ import annotations

from .models import CLOUDS, Control, ControlResult, Finding, Resource

MISSING = object()

OPS = {
    "eq": lambda a, b: a == b,
    "ne": lambda a, b: a != b,
    "gte": lambda a, b: a >= b,
    "lte": lambda a, b: a <= b,
    "in": lambda a, b: a in b,
    "not_in": lambda a, b: a not in b,
    "truthy": lambda a, _: bool(a),
    "falsy": lambda a, _: not a,
    "contains": lambda a, b: b in a,
    "not_contains": lambda a, b: b not in a,
}


def get_prop(props: dict, path: str):
    cur = props
    for part in path.split("."):
        if not isinstance(cur, dict) or part not in cur:
            return MISSING
        cur = cur[part]
    return MISSING if cur is None else cur


def _test(op: str, actual, expected) -> bool:
    if op not in OPS:
        raise ValueError(f"unknown operator: {op}")
    try:
        return bool(OPS[op](actual, expected))
    except TypeError:
        return False


def in_scope(resource: Resource, where: list) -> bool:
    for prop, op, value in where:
        actual = get_prop(resource.props, prop)
        if actual is MISSING or not _test(op, actual, value):
            return False
    return True


def check_resource(resource: Resource, asserts: list) -> tuple[str, str]:
    """Return (ok|fail|unknown, human-readable detail)."""
    unknown, fails = [], []
    for prop, op, value in asserts:
        actual = get_prop(resource.props, prop)
        if actual is MISSING:
            unknown.append(prop)
        elif not _test(op, actual, value):
            fails.append(f"{prop}={actual!r} (required: {op} {value!r})")
    if fails:
        return "fail", "; ".join(fails)
    if unknown:
        return "unknown", "no evidence for: " + ", ".join(unknown)
    return "ok", ""


def evaluate_control(control: Control, resources: list[Resource]):
    """Evaluate one control across every cloud present in the evidence."""
    results: list[ControlResult] = []
    findings: list[Finding] = []
    clouds = [c for c in CLOUDS if any(r.cloud == c for r in resources)]
    for cloud in clouds:
        scoped = [r for r in resources
                  if r.cloud == cloud and r.type == control.resource
                  and in_scope(r, control.where)]
        res = ControlResult(control.id, cloud, "na", evaluated=len(scoped))
        for r in scoped:
            state, detail = check_resource(r, control.asserts)
            if state == "fail":
                res.failing += 1
                findings.append(Finding(control.id, cloud, r.account, r.id, "fail",
                                        control.severity, control.pillar, detail))
            elif state == "unknown":
                res.unknown += 1
                findings.append(Finding(control.id, cloud, r.account, r.id, "unknown",
                                        control.severity, control.pillar, detail))
        results.append(res)
    return results, findings
