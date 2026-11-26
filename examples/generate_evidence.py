"""Regenerates the synthetic evidence for the fictional 'Meridian Global Bank'. No real data."""
import json
from pathlib import Path

OUT = Path(__file__).parent / "evidence"
OUT.mkdir(exist_ok=True)


def doc(cloud, account, alias, resources):
    return {"schema": "wafr.evidence/v1", "cloud": cloud, "account": account, "alias": alias,
            "collected_at": "2026-11-26T06:00:00Z", "source": "synthetic-example", "resources": resources}


def r(type_, id_, **props):
    return {"type": type_, "id": id_, "props": props}


def wl(id_, crit, **over):
    p = dict(criticality=crit, iac_managed=True, runbook_linked=True, monitoring_alerts=True,
             has_owner_tag=True, has_cost_center_tag=True, slo_defined=True, dr_tested_days_ago=90,
             load_tested_days_ago=200, region_low_carbon=False, steady_state=True,
             commitment_coverage_pct=72)
    p.update(over)
    return r("workload", id_, **p)


aws = doc("aws", "111122223333", "mbk-prod-payments", [
    r("object_storage", "mbk-card-settlement-files", encrypted=True, cmk=True, public_access=False,
      versioning=True, data_class="regulated"),
    r("object_storage", "mbk-marketing-assets", encrypted=True, cmk=False, public_access=True,
      versioning=False, data_class="public"),
    r("object_storage", "mbk-fraud-model-artifacts", encrypted=True, cmk=False, public_access=False,
      versioning=True, data_class="regulated"),
    r("relational_db", "payments-core-pg", encrypted=True, multi_az=True, backup_retention_days=35,
      public=False, deletion_protection=True, criticality="tier0"),
    r("relational_db", "reporting-replica", encrypted=False, multi_az=False, backup_retention_days=1,
      public=True, deletion_protection=False, criticality="tier2"),
    r("network_rule", "sg-0a1-payments-app", exposes_admin_to_internet=False),
    r("network_rule", "sg-0b2-legacy-jump", exposes_admin_to_internet=True),
    r("identity_account", "root", kind="root", mfa_enabled=True),
    r("identity_account", "svc-batch-loader", kind="service", key_age_days=412, mfa_enabled=False),
    r("identity_account", "a.okafor", kind="human", privileged=True, mfa_enabled=True, key_age_days=20),
    r("identity_account", "t.nwosu", kind="human", privileged=True, mfa_enabled=False, key_age_days=75),
    r("audit_log", "org-trail", multi_region=True, log_integrity=True, retention_days=400),
    r("kms_key", "key-settlement", rotation_enabled=True),
    r("kms_key", "key-legacy-batch", rotation_enabled=False),
    r("budget", "monthly-prod", has_alerts=True),
    r("compute_group", "asg-payments-api", zones=3, autoscaling=True, criticality="tier0", idle=False,
      avg_cpu_pct=46, arch="arm64"),
    r("compute_group", "asg-batch-recon", zones=1, autoscaling=False, criticality="tier1", idle=False,
      avg_cpu_pct=12, arch="x86"),
    wl("payments-authorization", "tier0", region_low_carbon=True),
    wl("batch-reconciliation", "tier1", dr_tested_days_ago=410, slo_defined=False, runbook_linked=False),
])

azure = doc("azure", "sub-lending-core-0001", "mbk-lending-core", [
    r("object_storage", "stlendingdocs", encrypted=True, cmk=True, public_access=False, versioning=True,
      data_class="regulated"),
    r("object_storage", "stexportstaging", encrypted=True, cmk=False, public_access=True, versioning=False,
      data_class="internal"),
    r("relational_db", "sql-loan-origination", encrypted=True, multi_az=True, backup_retention_days=14,
      public=False, deletion_protection=True, criticality="tier0"),
    r("relational_db", "sql-scorecard-dev", encrypted=True, multi_az=False, backup_retention_days=7,
      public=False, deletion_protection=False, criticality="tier3"),
    r("network_rule", "nsg-loan-app", exposes_admin_to_internet=False),
    r("network_rule", "nsg-vendor-access", exposes_admin_to_internet=True),
    r("identity_account", "break-glass-1", kind="root", mfa_enabled=True),
    r("identity_account", "p.venter", kind="human", privileged=True, mfa_enabled=True, key_age_days=10),
    r("identity_account", "spn-etl", kind="service", key_age_days=210, mfa_enabled=False),
    r("audit_log", "diag-export", multi_region=True, log_integrity=True, retention_days=180),
    r("kms_key", "kv-key-loans", rotation_enabled=True),
    r("budget", "sub-budget", has_alerts=False),
    r("compute_group", "vmss-loan-api", zones=3, autoscaling=True, criticality="tier0", idle=False,
      avg_cpu_pct=55, arch="x86"),
    r("compute_group", "vmss-scoring", zones=2, autoscaling=True, criticality="tier1", idle=False,
      avg_cpu_pct=91, arch="x86"),
    r("compute_group", "vm-forgotten-poc", zones=1, autoscaling=False, criticality="tier3", idle=True,
      avg_cpu_pct=2, arch="x86"),
    wl("loan-origination", "tier0", iac_managed=False, load_tested_days_ago=500),
    wl("credit-scoring", "tier1", has_cost_center_tag=False, commitment_coverage_pct=22),
])

gcp = doc("gcp", "proj-risk-analytics-77", "mbk-risk-analytics", [
    r("object_storage", "mbk-risk-datalake", encrypted=True, cmk=True, public_access=False, versioning=True,
      data_class="regulated"),
    r("object_storage", "mbk-ml-scratch", encrypted=True, cmk=False, public_access=False, versioning=False,
      data_class="internal"),
    r("relational_db", "cloudsql-risk-meta", encrypted=True, multi_az=True, backup_retention_days=7,
      public=False, deletion_protection=True, criticality="tier1"),
    r("network_rule", "fw-allow-iap", exposes_admin_to_internet=False),
    r("identity_account", "super-admin", kind="root", mfa_enabled=True),
    r("identity_account", "sa-dataflow", kind="service", key_age_days=60),
    r("audit_log", "org-log-sink", multi_region=True, log_integrity=True),   # retention intentionally unknown
    r("kms_key", "ring-risk/key-datalake", rotation_enabled=True),
    r("budget", "billing-budget", has_alerts=True),
    r("compute_group", "mig-risk-engine", zones=3, autoscaling=True, criticality="tier1", idle=False,
      avg_cpu_pct=38, arch="x86"),
    wl("var-engine", "tier1", region_low_carbon=True, dr_tested_days_ago=60, load_tested_days_ago=90),
])

for d in (aws, azure, gcp):
    (OUT / f"{d['cloud']}.json").write_text(json.dumps(d, indent=2) + "\n")

waivers = [
    {"control_id": "SEC-006", "cloud": "aws", "resource": "sg-0b2-legacy-jump", "owner": "head-of-infra@meridian.example",
     "justification": "Vendor jump host decommission scheduled; compensating IP allow-list in WAF.", "expires": "2027-01-31"},
    {"control_id": "SEC-010", "resource": "key-legacy-batch", "owner": "ciso-office@meridian.example",
     "justification": "Key bound to legacy batch format; re-key in Q1.", "expires": "2026-09-30"},
]
(OUT.parent / "waivers.json").write_text(json.dumps(waivers, indent=2) + "\n")
print("generated")
