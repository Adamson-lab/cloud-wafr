from __future__ import annotations

import argparse
import json
import sys
from datetime import date
from pathlib import Path

from .assessment import diff, run_assessment
from .catalog import CONTROLS, validate_catalog
from .evidence import load_paths
from .models import CLOUDS, PILLARS, SEVERITY_ORDER
from .reports import to_html, to_json, to_markdown


def _load_waivers(path):
    return json.loads(Path(path).read_text()) if path else []


def cmd_assess(a) -> int:
    docs = load_paths(a.evidence)
    waivers = _load_waivers(a.waivers)
    as_of = date.fromisoformat(a.as_of) if a.as_of else None
    result = run_assessment(docs, waivers, as_of)
    delta = None
    if a.baseline:
        delta = diff(result, json.loads(Path(a.baseline).read_text()))
        result["delta"] = delta
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / "assessment.json").write_text(to_json(result))
    (out / "executive-summary.md").write_text(to_markdown(result, delta))
    (out / "dashboard.html").write_text(to_html(result, delta))
    s = result["scores"]
    print(f"rating={result['rating']} overall={s['overall']} critical_open={result['critical_open']} "
          f"coverage={result['evidence_coverage']}% -> {out}/")
    # policy gate for CI/CD and change-advisory automation
    fail = False
    if a.min_score is not None and (s["overall"] is None or s["overall"] < a.min_score):
        print(f"GATE FAILED: score {s['overall']} < {a.min_score}", file=sys.stderr)
        fail = True
    if a.fail_on:
        floor = SEVERITY_ORDER.index(a.fail_on)
        hits = [f for f in result["findings"] if f["status"] == "fail"
                and SEVERITY_ORDER.index(f["severity"]) <= floor]
        if hits:
            print(f"GATE FAILED: {len(hits)} open finding(s) at or above '{a.fail_on}'", file=sys.stderr)
            fail = True
    if result["expired_waivers"] and a.fail_on_expired_waivers:
        print("GATE FAILED: expired waivers present", file=sys.stderr)
        fail = True
    return 2 if fail else 0


def cmd_catalog(a) -> int:
    validate_catalog()
    if a.json:
        print(json.dumps([c.__dict__ for c in CONTROLS], indent=2))
        return 0
    for c in CONTROLS:
        print(f"{c.id:9} {c.severity:8} {PILLARS[c.pillar]:24} {c.title}")
    print(f"\n{len(CONTROLS)} controls")
    return 0


def cmd_coverage(a) -> int:
    print("Framework crosswalk (control -> reference per cloud)\n")
    for c in CONTROLS:
        print(f"{c.id}  {c.title}")
        for cloud in CLOUDS:
            print(f"    {cloud:6} {c.mappings[cloud]}")
        if c.compliance:
            print(f"    maps   {', '.join(c.compliance)}")
    return 0


def cmd_serve(a) -> int:
    from .serve import serve
    docs = load_paths(a.evidence)
    waivers = _load_waivers(a.waivers)
    serve(run_assessment(docs, waivers), waivers, a.host, a.port)
    return 0


def cmd_collect(a) -> int:
    if a.cloud != "aws":
        print(f"live collector for {a.cloud} is not implemented yet; see docs/COLLECTORS.md", file=sys.stderr)
        return 3
    from .collectors.aws import collect
    doc = collect(profile=a.profile, region=a.region)
    Path(a.out).write_text(json.dumps(doc, indent=2))
    print(f"wrote {len(doc['resources'])} resources -> {a.out}")
    return 0


def main(argv=None) -> int:
    p = argparse.ArgumentParser(prog="wafr", description=__doc__)
    sub = p.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("assess", help="run an assessment and write reports")
    s.add_argument("evidence", nargs="+")
    s.add_argument("--waivers")
    s.add_argument("--baseline", help="previous assessment.json for trend/delta")
    s.add_argument("--out", default="out")
    s.add_argument("--as-of", help="YYYY-MM-DD (default today); used for waiver expiry")
    s.add_argument("--min-score", type=float)
    s.add_argument("--fail-on", choices=SEVERITY_ORDER)
    s.add_argument("--fail-on-expired-waivers", action="store_true")
    s.set_defaults(fn=cmd_assess)

    s = sub.add_parser("catalog", help="list controls")
    s.add_argument("--json", action="store_true")
    s.set_defaults(fn=cmd_catalog)

    s = sub.add_parser("coverage", help="print the AWS/Azure/GCP crosswalk")
    s.set_defaults(fn=cmd_coverage)

    s = sub.add_parser("serve", help="serve the dashboard (no auth; localhost only by default)")
    s.add_argument("--evidence", nargs="+", required=True)
    s.add_argument("--waivers")
    s.add_argument("--host", default="127.0.0.1")
    s.add_argument("--port", type=int, default=8080)
    s.set_defaults(fn=cmd_serve)

    s = sub.add_parser("collect", help="collect live evidence")
    s.add_argument("cloud", choices=CLOUDS)
    s.add_argument("--profile")
    s.add_argument("--region")
    s.add_argument("--out", default="evidence-aws.json")
    s.set_defaults(fn=cmd_collect)

    a = p.parse_args(argv)
    return a.fn(a)
