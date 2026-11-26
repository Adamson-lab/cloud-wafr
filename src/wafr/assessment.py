"""Orchestrates a run: evidence -> controls -> waivers -> scores -> JSON-able result."""
from __future__ import annotations

from collections import defaultdict
from datetime import date, datetime, timezone

from . import __version__
from .catalog import CONTROLS
from .engine import evaluate_control
from .evidence import to_resources
from .models import CLOUDS, PILLARS, SEVERITY_ORDER, SEVERITY_WEIGHT
from .scoring import evidence_coverage, rating, score
from .waivers import is_active, match, validate_waiver


def run_assessment(docs, waivers=(), as_of: date | None = None, controls=CONTROLS) -> dict:
    as_of = as_of or date.today()
    by_id = {c.id: c for c in controls}
    resources = [r for d in docs for r in to_resources(d)]
    for w in waivers:
        validate_waiver(w)
    active = [w for w in waivers if is_active(w, as_of)]
    expired = [w for w in waivers if not is_active(w, as_of)]

    results, findings = [], []
    for c in controls:
        res, fnd = evaluate_control(c, resources)
        results.extend(res)
        findings.extend(fnd)

    # apply waivers to failing findings
    for f in findings:
        if f.status != "fail":
            continue
        for w in active:
            if match(w, f):
                f.status, f.waiver = "waived", w
                break
    wcount = defaultdict(int)
    for f in findings:
        if f.status == "waived":
            wcount[(f.control_id, f.cloud)] += 1
    for r in results:
        r.waived = wcount[(r.control_id, r.cloud)]
        r.failing -= r.waived
        if r.evaluated == 0:
            r.status = "na"
        elif r.failing > 0:
            r.status = "fail"
        elif r.unknown > 0:
            r.status = "unknown"
        elif r.waived > 0:
            r.status = "waived"
        else:
            r.status = "pass"

    clouds = [c for c in CLOUDS if any(d["cloud"] == c for d in docs)]
    critical_open = sum(1 for f in findings if f.status == "fail" and f.severity == "critical")
    overall = score(results, by_id)

    scores = {
        "overall": overall,
        "by_cloud": {c: score([r for r in results if r.cloud == c], by_id) for c in clouds},
        "by_pillar": {p: score([r for r in results if by_id[r.control_id].pillar == p], by_id)
                      for p in PILLARS},
        "by_pillar_cloud": {
            p: {c: score([r for r in results if r.cloud == c and by_id[r.control_id].pillar == p], by_id)
                for c in clouds} for p in PILLARS},
    }

    risks = defaultdict(lambda: {"count": 0, "clouds": set(), "resources": []})
    for f in findings:
        if f.status == "fail":
            k = risks[f.control_id]
            k["count"] += 1
            k["clouds"].add(f.cloud)
            k["resources"].append(f"{f.cloud}:{f.resource_id}")
    top = []
    for cid, k in risks.items():
        c = by_id[cid]
        top.append({
            "control_id": cid, "title": c.title, "severity": c.severity, "pillar": c.pillar,
            "why": c.why, "remediation": c.remediation, "failing_resources": k["count"],
            "clouds": sorted(k["clouds"]), "risk_index": SEVERITY_WEIGHT[c.severity] * k["count"],
            "sample": k["resources"][:5], "compliance": c.compliance,
        })
    top.sort(key=lambda x: (-x["risk_index"], SEVERITY_ORDER.index(x["severity"]), x["control_id"]))

    return {
        "meta": {
            "tool": "cloud-wafr", "version": __version__, "as_of": as_of.isoformat(),
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "accounts": [{"cloud": d["cloud"], "account": d["account"], "alias": d.get("alias", ""),
                          "collected_at": d["collected_at"]} for d in docs],
            "controls": len(controls),
        },
        "scores": scores,
        "rating": rating(overall, critical_open),
        "critical_open": critical_open,
        "evidence_coverage": evidence_coverage(results),
        "results": [r.__dict__ for r in results],
        "findings": [f.__dict__ for f in findings],
        "top_risks": top,
        "expired_waivers": expired,
        "active_waivers": len(active),
    }


def diff(current: dict, baseline: dict) -> dict:
    def keys(a):
        return {(f["control_id"], f["cloud"], f["resource_id"])
                for f in a["findings"] if f["status"] == "fail"}
    cur, base = keys(current), keys(baseline)
    d = None
    if current["scores"]["overall"] is not None and baseline["scores"]["overall"] is not None:
        d = round(current["scores"]["overall"] - baseline["scores"]["overall"], 1)
    return {"score_delta": d, "new": sorted(cur - base), "resolved": sorted(base - cur)}
