# Writing a collector

A collector returns one `wafr.evidence/v1` document per account/subscription/project:

```json
{"schema": "wafr.evidence/v1", "cloud": "azure", "account": "<subscription id>", "alias": "optional",
 "collected_at": "2026-11-26T06:00:00Z", "resources": [{"type": "object_storage", "id": "...", "props": {}}]}
```

Resource types and properties (omit a property when you cannot determine it; it becomes *unknown*, never *pass*):

| type | properties |
|---|---|
| object_storage | encrypted, cmk, public_access, versioning, data_class |
| relational_db | encrypted, multi_az, backup_retention_days, public, deletion_protection, criticality |
| network_rule | exposes_admin_to_internet |
| identity_account | kind (root/human/service), mfa_enabled, privileged, key_age_days |
| audit_log | multi_region, log_integrity, retention_days |
| compute_group | zones, autoscaling, criticality, idle, avg_cpu_pct, arch |
| kms_key | rotation_enabled |
| budget | has_alerts |
| workload | criticality, iac_managed, runbook_linked, monitoring_alerts, has_owner_tag, has_cost_center_tag, slo_defined, dr_tested_days_ago, load_tested_days_ago, region_low_carbon, steady_state, commitment_coverage_pct |

`workload` attributes mostly come from CMDB or attestation manifests, not cloud APIs.

**Suggested sources.** Azure: Resource Graph + Defender for Cloud. GCP: Cloud Asset Inventory + Security Command Center.
Use read-only roles and workload identity federation. Contributions welcome.
