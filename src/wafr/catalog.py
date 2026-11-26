"""Canonical control catalog.

One control, three framework mappings. Checks run over the NORMALIZED resource
model, so a single definition covers AWS, Azure and GCP.

Framework references are indicative and versioned in data, not code: validate
them against the current published frameworks before using in an audit
(see docs/FRAMEWORK_MAPPING.md).
"""
from __future__ import annotations

from .models import Control

T01 = ("criticality", "in", ["tier0", "tier1"])


def _c(id_, pillar, sev, title, why, resource, asserts, fix, aws, azure, gcp, comp, where=None):
    return Control(
        id=id_, pillar=pillar, severity=sev, title=title, why=why, resource=resource,
        asserts=[tuple(a) for a in asserts], where=[tuple(w) for w in (where or [])],
        remediation=fix, mappings={"aws": aws, "azure": azure, "gcp": gcp}, compliance=comp,
    )


CONTROLS: list[Control] = [
    # ---------------------------------------------------------------- SECURITY
    _c("SEC-001", "security", "high", "Object storage encrypted at rest",
       "Unencrypted data stores turn any storage-layer exposure into a reportable breach.",
       "object_storage", [("encrypted", "eq", True)],
       "Enable default server-side encryption on every bucket/container; enforce with policy.",
       "SEC08 Protect data at rest", "SE:07 Encryption", "Security: data protection",
       ["NIST 800-53 SC-28", "PCI DSS 4.0 3.5", "ISO 27001 A.8.24"]),
    _c("SEC-002", "security", "critical", "Object storage not publicly accessible",
       "Public storage is the most common root cause of headline-grade data leaks.",
       "object_storage", [("public_access", "eq", False)],
       "Block public access at the org/management-group/folder level, not per bucket.",
       "SEC03 Permissions / SEC05 Network protection", "SE:06 Networking", "Security: exposure controls",
       ["NIST 800-53 AC-3", "ISO 27001 A.8.3"]),
    _c("SEC-003", "security", "medium", "Customer-managed keys for regulated data",
       "Regulators and data-residency regimes increasingly expect key custody to sit with the firm.",
       "object_storage", [("cmk", "eq", True)],
       "Move regulated-class data to customer-managed keys with separation of duties.",
       "SEC08 Protect data at rest", "SE:07 Encryption", "Security: data protection",
       ["NIST 800-53 SC-12", "DORA Art. 9"], where=[("data_class", "eq", "regulated")]),
    _c("SEC-004", "security", "high", "Relational databases encrypted at rest",
       "System-of-record databases hold the data a breach notice is written about.",
       "relational_db", [("encrypted", "eq", True)],
       "Enable storage encryption; for existing unencrypted DBs, snapshot-copy-restore with encryption.",
       "SEC08 Protect data at rest", "SE:07 Encryption", "Security: data protection",
       ["NIST 800-53 SC-28", "PCI DSS 4.0 3.5"]),
    _c("SEC-005", "security", "critical", "Databases not publicly reachable",
       "A database with a public endpoint is one credential-stuffing run from an incident.",
       "relational_db", [("public", "eq", False)],
       "Disable public endpoints; use private connectivity (PrivateLink/Private Endpoint/PSC).",
       "SEC05 Protect networks", "SE:06 Networking", "Security: network security",
       ["NIST 800-53 SC-7", "PCI DSS 4.0 1.4"]),
    _c("SEC-006", "security", "critical", "No administrative ports exposed to the internet",
       "Open SSH/RDP to 0.0.0.0/0 is continuously scanned and exploited within minutes.",
       "network_rule", [("exposes_admin_to_internet", "eq", False)],
       "Remove the rule; use session manager / bastion / IAP with MFA and logging.",
       "SEC05 Protect networks", "SE:06 Networking", "Security: network security",
       ["NIST 800-53 SC-7", "PCI DSS 4.0 1.3"]),
    _c("SEC-007", "security", "critical", "Root / break-glass identity protected by MFA",
       "Compromise of the top-level identity is loss of the entire cloud estate.",
       "identity_account", [("mfa_enabled", "eq", True)],
       "Hardware-token MFA, no access keys, vaulted credentials, alert on every use.",
       "SEC02 Manage identities", "SE:05 Identity and access", "Security: identity and access",
       ["NIST 800-53 IA-2(1)", "PCI DSS 4.0 8.4", "FFIEC Auth. Guidance"], where=[("kind", "eq", "root")]),
    _c("SEC-008", "security", "high", "Privileged human identities protected by MFA",
       "Privileged users are the primary target of phishing and token theft.",
       "identity_account", [("mfa_enabled", "eq", True)],
       "Enforce phishing-resistant MFA through the IdP; remove local cloud users.",
       "SEC02 Manage identities", "SE:05 Identity and access", "Security: identity and access",
       ["NIST 800-53 IA-2(1)", "PCI DSS 4.0 8.4"], where=[("kind", "eq", "human"), ("privileged", "eq", True)]),
    _c("SEC-009", "security", "medium", "Long-lived credentials rotated within 90 days",
       "Stale static keys are the credential most often found in leaked repositories.",
       "identity_account", [("key_age_days", "lte", 90)],
       "Replace static keys with workload identity/federation; rotate any that remain.",
       "SEC02 Manage identities", "SE:05 Identity and access", "Security: identity and access",
       ["NIST 800-53 IA-5", "PCI DSS 4.0 8.3"], where=[("kind", "in", ["human", "service"])]),
    _c("SEC-010", "security", "medium", "Customer-managed encryption keys rotate automatically",
       "Un-rotated keys lengthen the blast radius of any key exposure.",
       "kms_key", [("rotation_enabled", "eq", True)],
       "Enable automatic rotation; track exceptions through the waiver register.",
       "SEC08 Protect data at rest", "SE:07 Encryption", "Security: data protection",
       ["NIST 800-53 SC-12", "PCI DSS 4.0 3.6"]),
    _c("SEC-011", "security", "high", "Tamper-evident audit logging across all regions",
       "Without complete, integrity-protected logs there is no defensible incident timeline.",
       "audit_log", [("multi_region", "eq", True), ("log_integrity", "eq", True)],
       "Organization-wide trail/diagnostic export/log sink to a locked, separate logging account.",
       "SEC04 Detect security events", "SE:10 Monitoring and threat detection", "Security: detection",
       ["NIST 800-53 AU-9", "PCI DSS 4.0 10.3", "DORA Art. 10"]),
    _c("SEC-012", "security", "medium", "Audit logs retained for at least 365 days",
       "Regulators and forensics routinely need look-back beyond 90 days.",
       "audit_log", [("retention_days", "gte", 365)],
       "Set retention to >= 365 days hot/warm, longer in archive tiers where mandated.",
       "SEC04 Detect security events", "SE:10 Monitoring and threat detection", "Security: detection",
       ["NIST 800-53 AU-11", "PCI DSS 4.0 10.5"]),
    # ------------------------------------------------------------- RELIABILITY
    _c("REL-001", "reliability", "high", "Tier-0/1 databases are zone-redundant",
       "A single-zone failure should not stop payments, trading or claims.",
       "relational_db", [("multi_az", "eq", True)],
       "Enable multi-AZ / zone-redundant HA; test failover quarterly.",
       "REL10 Fault isolation", "RE:05 Redundancy", "Reliability: redundancy", ["DORA Art. 11", "FFIEC BCM"],
       where=[T01]),
    _c("REL-002", "reliability", "medium", "Database backups retained at least 7 days",
       "Short retention converts ransomware or bad deploys into permanent data loss.",
       "relational_db", [("backup_retention_days", "gte", 7)],
       "Set retention >= 7 days; add cross-region/immutable copies for tier-0.",
       "REL09 Back up data", "RE:09 Disaster recovery", "Reliability: backup and recovery",
       ["NIST 800-53 CP-9"]),
    _c("REL-003", "reliability", "medium", "Database deletion protection enabled",
       "One mistyped command should not be able to delete a system of record.",
       "relational_db", [("deletion_protection", "eq", True)],
       "Enable deletion protection and restrict who can disable it.",
       "REL09 Back up data", "RE:07 Self-preservation", "Reliability: failure prevention",
       ["NIST 800-53 CP-9"]),
    _c("REL-004", "reliability", "high", "Tier-0/1 compute spans at least two zones",
       "Single-zone compute makes an availability-zone event a customer-facing outage.",
       "compute_group", [("zones", "gte", 2)],
       "Spread instance groups / scale sets / MIGs across >= 2 zones behind a zonal-aware LB.",
       "REL10 Fault isolation", "RE:05 Redundancy", "Reliability: redundancy", ["DORA Art. 11"], where=[T01]),
    _c("REL-005", "reliability", "medium", "Compute groups scale automatically",
       "Static capacity fails under surge and wastes money off-peak.",
       "compute_group", [("autoscaling", "eq", True)],
       "Enable autoscaling with tested min/max and health-based replacement.",
       "REL07 Adapt to demand", "RE:07 Self-preservation", "Reliability: scalability", []),
    _c("REL-006", "reliability", "high", "Disaster recovery exercised within 180 days",
       "An untested recovery plan is a hypothesis; regulators now ask for evidence of testing.",
       "workload", [("dr_tested_days_ago", "lte", 180)],
       "Run and record a failover/restore exercise at least twice a year for tier-0/1.",
       "REL13 Plan for disaster recovery", "RE:09 Disaster recovery", "Reliability: DR planning",
       ["DORA Art. 11-12", "FFIEC BCM", "NIST 800-53 CP-4"], where=[T01]),
    _c("REL-007", "reliability", "medium", "Object storage versioning / soft-delete enabled",
       "Versioning is the cheapest defence against overwrite and ransomware events.",
       "object_storage", [("versioning", "eq", True)],
       "Enable versioning or soft-delete with lifecycle rules to control cost.",
       "REL09 Back up data", "RE:09 Disaster recovery", "Reliability: backup and recovery", []),
    _c("REL-008", "reliability", "medium", "Service-level objectives defined",
       "Without SLOs there is no objective basis for reliability investment or incident severity.",
       "workload", [("slo_defined", "eq", True)],
       "Define customer-centric SLIs/SLOs and error budgets for each tier-0/1 service.",
       "REL11 Withstand component failures", "RE:04 Reliability targets", "Reliability: SLOs", []),
    # ------------------------------------------------- OPERATIONAL EXCELLENCE
    _c("OPS-001", "operational_excellence", "medium", "Workloads deployed through infrastructure-as-code",
       "Hand-built infrastructure cannot be reviewed, reproduced or audited.",
       "workload", [("iac_managed", "eq", True)],
       "Move to IaC with peer review, drift detection and policy-as-code gates.",
       "OPS05 Develop and deliver", "OE:05 Infrastructure as code", "Operational excellence: automation",
       ["NIST 800-53 CM-2", "SOX ITGC change mgmt"]),
    _c("OPS-002", "operational_excellence", "medium", "Runbooks linked to workloads",
       "Mean-time-to-recover is dominated by how fast on-call can find the right procedure.",
       "workload", [("runbook_linked", "eq", True)],
       "Link a tested runbook to each service in the CMDB / service catalog.",
       "OPS07 Know readiness", "OE:08 Operational tasks", "Operational excellence: operations", []),
    _c("OPS-003", "operational_excellence", "high", "Alerting configured for production workloads",
       "If nobody is paged, the first alert is the customer.",
       "workload", [("monitoring_alerts", "eq", True)],
       "Alert on SLO burn and saturation; route to on-call with escalation.",
       "OPS08 Workload observability", "OE:07 Monitoring", "Operational excellence: observability", []),
    _c("OPS-004", "operational_excellence", "medium", "Every workload has an accountable owner",
       "Unowned systems are where unpatched, unfunded and forgotten risk accumulates.",
       "workload", [("has_owner_tag", "eq", True)],
       "Enforce an owner tag/label at deploy time; reconcile against the CMDB.",
       "OPS03 Organizational culture", "OE:02 Operating model", "Operational excellence: ownership", []),
    # ------------------------------------------------------- COST OPTIMIZATION
    _c("COST-001", "cost_optimization", "medium", "Budgets with alerting exist for every account",
       "Cost anomalies discovered at month-end have already been paid for.",
       "budget", [("has_alerts", "eq", True)],
       "Create budgets with forecast and actual alerts routed to the owning team.",
       "COST03 Monitor usage and cost", "CO:04 Cost monitoring", "Cost optimization: visibility", []),
    _c("COST-002", "cost_optimization", "low", "Cost-allocation tags present",
       "Showback/chargeback fails when spend cannot be attributed.",
       "workload", [("has_cost_center_tag", "eq", True)],
       "Enforce cost-center tags/labels with policy and tag-on-create.",
       "COST01 Financial management", "CO:03 Cost data", "Cost optimization: allocation", []),
    _c("COST-003", "cost_optimization", "medium", "No idle compute",
       "Idle capacity is pure waste that rarely appears on an incident dashboard.",
       "compute_group", [("idle", "eq", False)],
       "Schedule, downsize or decommission; automate with lifecycle tags.",
       "COST04 Decommission resources", "CO:07 Component costs", "Cost optimization: waste", []),
    _c("COST-004", "cost_optimization", "low", "Steady-state workloads covered by commitments",
       "On-demand pricing on predictable load is the largest avoidable line item.",
       "workload", [("commitment_coverage_pct", "gte", 60)],
       "Cover >= 60% of steady-state usage with savings plans / reservations / CUDs.",
       "COST07 Pricing models", "CO:05 Rate optimization", "Cost optimization: committed use",
       [], where=[("steady_state", "eq", True)]),
    # ------------------------------------------------- PERFORMANCE EFFICIENCY
    _c("PERF-001", "performance_efficiency", "low", "Compute right-sized (20-85% average CPU)",
       "Both over- and under-provisioning cost money; one also costs customers.",
       "compute_group", [("avg_cpu_pct", "gte", 20), ("avg_cpu_pct", "lte", 85)],
       "Right-size from utilization data; re-evaluate every quarter.",
       "PERF02 Compute", "PE:02 Capacity planning", "Performance optimization: compute", []),
    _c("PERF-002", "performance_efficiency", "medium", "Load tested within the last 365 days",
       "Peak events find the capacity limits you did not test.",
       "workload", [("load_tested_days_ago", "lte", 365)],
       "Run production-like load tests before peak seasons and major changes.",
       "PERF05 Process and culture", "PE:06 Performance testing", "Performance optimization: testing", [],
       where=[T01]),
    # ---------------------------------------------------------- SUSTAINABILITY
    _c("SUS-001", "sustainability", "low", "Workloads placed in low-carbon regions",
       "Region choice is the largest single lever on workload carbon intensity and is disclosure-relevant.",
       "workload", [("region_low_carbon", "eq", True)],
       "Prefer low-carbon regions where latency and residency allow.",
       "SUS01 Region selection", "Sustainable workloads guidance", "System design: sustainability", []),
    _c("SUS-002", "sustainability", "low", "Efficient processor architecture used",
       "Efficient silicon reduces both cost and energy per unit of work.",
       "compute_group", [("arch", "in", ["arm64"])],
       "Evaluate Graviton / Cobalt / Axion-class instances for supported workloads.",
       "SUS05 Hardware patterns", "Sustainable workloads guidance", "System design: sustainability", []),
]

BY_ID = {c.id: c for c in CONTROLS}


def validate_catalog(controls=CONTROLS):
    from .models import PILLARS, RESOURCE_TYPES, SEVERITY_WEIGHT
    from .engine import OPS
    seen = set()
    for c in controls:
        assert c.id not in seen, f"duplicate id {c.id}"
        seen.add(c.id)
        assert c.pillar in PILLARS, f"{c.id}: bad pillar"
        assert c.severity in SEVERITY_WEIGHT, f"{c.id}: bad severity"
        assert c.resource in RESOURCE_TYPES, f"{c.id}: bad resource type"
        assert set(c.mappings) == {"aws", "azure", "gcp"}, f"{c.id}: mapping must cover all clouds"
        for _, op, _ in list(c.asserts) + list(c.where):
            assert op in OPS, f"{c.id}: unknown op {op}"
    return True
