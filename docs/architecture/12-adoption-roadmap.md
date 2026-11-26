# 12 - Adoption roadmap

```mermaid
gantt
    title 12-month rollout (illustrative)
    dateFormat  YYYY-MM-DD
    section Foundation
    Catalog tailoring with ARB          :a1, 2027-01-04, 30d
    AWS collector hardening             :a2, after a1, 45d
    section Expansion
    Azure collector                     :b1, after a2, 60d
    GCP collector                       :b2, after a2, 60d
    Attestation integration CMDB        :b3, after b1, 45d
    section Governance
    CI gate on tier-0 pipelines         :c1, after a2, 60d
    GRC export                          :c2, after b3, 45d
    Board scorecard                     :c3, after c2, 30d
```
