import json
import subprocess
import sys
import tempfile
import unittest
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "src"))

from wafr.assessment import diff, run_assessment          # noqa: E402
from wafr.catalog import BY_ID, CONTROLS, validate_catalog  # noqa: E402
from wafr.engine import check_resource, in_scope, get_prop, MISSING  # noqa: E402
from wafr.evidence import load_paths, validate_evidence    # noqa: E402
from wafr.models import CLOUDS, Resource                   # noqa: E402
from wafr.scoring import rating                            # noqa: E402

EV = ROOT / "examples" / "evidence"
WAIVERS = json.loads((ROOT / "examples" / "waivers.json").read_text())


def doc(cloud="aws", resources=()):
    return {"schema": "wafr.evidence/v1", "cloud": cloud, "account": "a", "collected_at": "t",
            "resources": list(resources)}


class CatalogTests(unittest.TestCase):
    def test_catalog_valid_and_unique(self):
        self.assertTrue(validate_catalog())
        self.assertEqual(len({c.id for c in CONTROLS}), len(CONTROLS))

    def test_every_control_maps_all_three_clouds(self):
        for c in CONTROLS:
            for cloud in CLOUDS:
                self.assertTrue(c.mappings[cloud], f"{c.id} missing {cloud}")


class EngineTests(unittest.TestCase):
    def test_missing_is_unknown_not_pass_or_fail(self):
        r = Resource("aws", "a", "audit_log", "t", {"multi_region": True})
        state, _ = check_resource(r, [("multi_region", "eq", True), ("log_integrity", "eq", True)])
        self.assertEqual(state, "unknown")

    def test_fail_beats_unknown(self):
        r = Resource("aws", "a", "audit_log", "t", {"multi_region": False})
        state, _ = check_resource(r, [("multi_region", "eq", True), ("log_integrity", "eq", True)])
        self.assertEqual(state, "fail")

    def test_scope_filter(self):
        r = Resource("aws", "a", "relational_db", "d", {"criticality": "tier3"})
        self.assertFalse(in_scope(r, [("criticality", "in", ["tier0", "tier1"])]))
        self.assertFalse(in_scope(Resource("aws", "a", "x", "d", {}), [("criticality", "eq", "tier0")]))

    def test_get_prop_nested_and_none(self):
        self.assertEqual(get_prop({"a": {"b": 1}}, "a.b"), 1)
        self.assertIs(get_prop({"a": None}, "a"), MISSING)

    def test_type_error_is_a_fail_not_a_crash(self):
        r = Resource("aws", "a", "identity_account", "k", {"kind": "human", "key_age_days": "old"})
        state, _ = check_resource(r, [("key_age_days", "lte", 90)])
        self.assertEqual(state, "fail")


class AssessmentTests(unittest.TestCase):
    def setUp(self):
        self.docs = load_paths([EV])
        self.res = run_assessment(self.docs, WAIVERS, date(2026, 11, 26))

    def test_all_three_clouds_scored(self):
        self.assertEqual(set(self.res["scores"]["by_cloud"]), set(CLOUDS))

    def test_expired_waiver_not_honored_active_waiver_honored(self):
        f = {(x["control_id"], x["resource_id"]): x["status"] for x in self.res["findings"]}
        self.assertEqual(f[("SEC-006", "sg-0b2-legacy-jump")], "waived")
        self.assertEqual(f[("SEC-010", "key-legacy-batch")], "fail")
        self.assertEqual(len(self.res["expired_waivers"]), 1)

    def test_waiver_expiry_is_date_driven(self):
        later = run_assessment(self.docs, WAIVERS, date(2027, 6, 1))
        f = {(x["control_id"], x["resource_id"]): x["status"] for x in later["findings"]}
        self.assertEqual(f[("SEC-006", "sg-0b2-legacy-jump")], "fail")

    def test_evidence_gap_reported_gcp_retention(self):
        gaps = [x for x in self.res["findings"] if x["status"] == "unknown" and x["control_id"] == "SEC-012"]
        self.assertEqual([g["cloud"] for g in gaps], ["gcp"])
        self.assertLess(self.res["evidence_coverage"], 100)

    def test_critical_caps_rating(self):
        self.assertEqual(rating(95, 1), "Needs Improvement")
        self.assertEqual(rating(95, 0), "Strong")
        self.assertEqual(rating(None, 0), "Insufficient Evidence")

    def test_scores_bounded(self):
        vals = [self.res["scores"]["overall"], *self.res["scores"]["by_cloud"].values()]
        for v in vals:
            self.assertTrue(0 <= v <= 100)

    def test_fixing_a_finding_improves_score_and_diff_reports_it(self):
        fixed = json.loads(json.dumps(self.docs))
        for d in fixed:
            for r in d["resources"]:
                if r["id"] == "mbk-marketing-assets":
                    r["props"]["public_access"] = False
        after = run_assessment(fixed, WAIVERS, date(2026, 11, 26))
        d = diff(after, self.res)
        self.assertGreater(d["score_delta"], 0)
        self.assertIn(("SEC-002", "aws", "mbk-marketing-assets"), [tuple(x) for x in d["resolved"]])

    def test_single_cloud_works(self):
        res = run_assessment([doc("gcp", [{"type": "budget", "id": "b", "props": {"has_alerts": True}}])])
        self.assertEqual(list(res["scores"]["by_cloud"]), ["gcp"])
        self.assertEqual(res["scores"]["overall"], 100.0)


class EvidenceTests(unittest.TestCase):
    def test_validation_catches_bad_input(self):
        errs = validate_evidence({"schema": "nope", "cloud": "oracle", "resources": [{"type": "x"}]})
        self.assertTrue(len(errs) >= 4)


class CliTests(unittest.TestCase):
    def run_cli(self, *args):
        return subprocess.run([sys.executable, "-m", "wafr", *args], cwd=ROOT, text=True,
                              capture_output=True, env={"PYTHONPATH": str(ROOT / "src"), "PATH": "/usr/bin:/bin"})

    def test_assess_writes_reports(self):
        with tempfile.TemporaryDirectory() as t:
            p = self.run_cli("assess", "examples/evidence", "--waivers", "examples/waivers.json", "--out", t)
            self.assertEqual(p.returncode, 0, p.stderr)
            for f in ("assessment.json", "executive-summary.md", "dashboard.html"):
                self.assertTrue((Path(t) / f).exists())
            self.assertIn("<table", (Path(t) / "dashboard.html").read_text())

    def test_gate_fails_on_critical(self):
        with tempfile.TemporaryDirectory() as t:
            p = self.run_cli("assess", "examples/evidence", "--out", t, "--fail-on", "critical")
            self.assertEqual(p.returncode, 2)
            self.assertIn("GATE FAILED", p.stderr)

    def test_gate_fails_on_min_score(self):
        with tempfile.TemporaryDirectory() as t:
            p = self.run_cli("assess", "examples/evidence", "--out", t, "--min-score", "99")
            self.assertEqual(p.returncode, 2)

    def test_catalog_command(self):
        p = self.run_cli("catalog")
        self.assertEqual(p.returncode, 0)
        self.assertIn("SEC-001", p.stdout)


if __name__ == "__main__":
    unittest.main()
