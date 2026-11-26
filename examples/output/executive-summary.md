# Well-Architected Assessment - Executive Summary

**Rating: Needs Improvement** | Overall score **83.7** | Open critical findings **4** | Evidence coverage **99.4%** | Active waivers 1 | Expired waivers 1

## Pillar x cloud scores

| Pillar | AWS | AZURE | GCP | All |
|---|---|---|---|---|
| Security | 75.9 | 80.9 | 100.0 | 85.0 |
| Reliability | 60.6 | 87.9 | 95.5 | 81.3 |
| Operational Excellence | 90.0 | 90.0 | 100.0 | 93.3 |
| Cost Optimization | 100.0 | 37.5 | 100.0 | 79.2 |
| Performance Efficiency | 87.5 | 45.8 | 100.0 | 77.8 |
| Sustainability | 50.0 | 0.0 | 50.0 | 33.3 |

## Top risks (severity x blast radius)

1. **[CRITICAL] SEC-002 - Object storage not publicly accessible** (2 resources; aws, azure)
   - Why it matters: Public storage is the most common root cause of headline-grade data leaks.
   - Fix: Block public access at the org/management-group/folder level, not per bucket.
   - Indicative mappings: NIST 800-53 AC-3, ISO 27001 A.8.3
2. **[CRITICAL] SEC-005 - Databases not publicly reachable** (1 resources; aws)
   - Why it matters: A database with a public endpoint is one credential-stuffing run from an incident.
   - Fix: Disable public endpoints; use private connectivity (PrivateLink/Private Endpoint/PSC).
   - Indicative mappings: NIST 800-53 SC-7, PCI DSS 4.0 1.4
3. **[CRITICAL] SEC-006 - No administrative ports exposed to the internet** (1 resources; azure)
   - Why it matters: Open SSH/RDP to 0.0.0.0/0 is continuously scanned and exploited within minutes.
   - Fix: Remove the rule; use session manager / bastion / IAP with MFA and logging.
   - Indicative mappings: NIST 800-53 SC-7, PCI DSS 4.0 1.3
4. **[MEDIUM] REL-007 - Object storage versioning / soft-delete enabled** (3 resources; aws, azure, gcp)
   - Why it matters: Versioning is the cheapest defence against overwrite and ransomware events.
   - Fix: Enable versioning or soft-delete with lifecycle rules to control cost.
5. **[HIGH] REL-004 - Tier-0/1 compute spans at least two zones** (1 resources; aws)
   - Why it matters: Single-zone compute makes an availability-zone event a customer-facing outage.
   - Fix: Spread instance groups / scale sets / MIGs across >= 2 zones behind a zonal-aware LB.
   - Indicative mappings: DORA Art. 11
6. **[HIGH] REL-006 - Disaster recovery exercised within 180 days** (1 resources; aws)
   - Why it matters: An untested recovery plan is a hypothesis; regulators now ask for evidence of testing.
   - Fix: Run and record a failover/restore exercise at least twice a year for tier-0/1.
   - Indicative mappings: DORA Art. 11-12, FFIEC BCM, NIST 800-53 CP-4
7. **[HIGH] SEC-004 - Relational databases encrypted at rest** (1 resources; aws)
   - Why it matters: System-of-record databases hold the data a breach notice is written about.
   - Fix: Enable storage encryption; for existing unencrypted DBs, snapshot-copy-restore with encryption.
   - Indicative mappings: NIST 800-53 SC-28, PCI DSS 4.0 3.5
8. **[HIGH] SEC-008 - Privileged human identities protected by MFA** (1 resources; aws)
   - Why it matters: Privileged users are the primary target of phishing and token theft.
   - Fix: Enforce phishing-resistant MFA through the IdP; remove local cloud users.
   - Indicative mappings: NIST 800-53 IA-2(1), PCI DSS 4.0 8.4
9. **[MEDIUM] REL-003 - Database deletion protection enabled** (2 resources; aws, azure)
   - Why it matters: One mistyped command should not be able to delete a system of record.
   - Fix: Enable deletion protection and restrict who can disable it.
   - Indicative mappings: NIST 800-53 CP-9
10. **[MEDIUM] REL-005 - Compute groups scale automatically** (2 resources; aws, azure)
   - Why it matters: Static capacity fails under surge and wastes money off-peak.
   - Fix: Enable autoscaling with tested min/max and health-based replacement.

## Expired risk acceptances (NOT honored)

- SEC-010 on `key-legacy-batch` - owner ciso-office@meridian.example, expired 2026-09-30
