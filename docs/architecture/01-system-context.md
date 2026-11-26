# 01 - System context (C4 level 1)

Who uses the platform, what it reads, and what it deliberately never touches.

```mermaid
flowchart LR
    subgraph People
        CISO["CISO / CRO<br/>risk and regulatory posture"]
        CIO["CIO / CTO<br/>resilience and delivery"]
        CFO["CFO / FinOps<br/>spend and waste"]
        ARB["Architecture Review Board<br/>design governance"]
        AUD["Internal Audit / Regulator<br/>evidence requests"]
    end

    WAFR(["cloud-wafr<br/>Well-Architected automation"])

    subgraph Clouds["Read-only evidence sources"]
        AWS[("AWS Organizations")]
        AZ[("Azure Management Groups")]
        GCP[("GCP Organization")]
    end

    subgraph Enterprise["Enterprise systems"]
        CMDB[("CMDB / Service catalog")]
        GRC[("GRC / Archer / ServiceNow")]
        CICD["CI/CD and Change Advisory"]
        SIEM["SIEM / Data lake"]
    end

    AWS -- "read-only APIs" --> WAFR
    AZ -- "Resource Graph" --> WAFR
    GCP -- "Cloud Asset Inventory" --> WAFR
    CMDB -- "owners, tiers, attestations" --> WAFR
    WAFR -- "scored findings" --> GRC
    WAFR -- "pass/fail gate" --> CICD
    WAFR -- "events" --> SIEM
    CISO --> WAFR
    CIO --> WAFR
    CFO --> WAFR
    ARB --> WAFR
    AUD -- "reads evidence trail" --> WAFR
```

**Boundary rule:** the platform has read-only credentials. It never remediates automatically; it produces
findings, owners and gates. Remediation stays inside each team's change process.
