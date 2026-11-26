# 02 - Container view (C4 level 2)

What is implemented in this repo today vs. the target enterprise deployment.

```mermaid
flowchart TB
    subgraph Collect["Collection plane"]
        C1["collectors.aws<br/>IMPLEMENTED beta"]
        C2["collectors.azure<br/>PLANNED"]
        C3["collectors.gcp<br/>PLANNED"]
        C4["Attestation manifests<br/>owners, DR tests, SLOs"]
    end
    subgraph Normalize["Normalization"]
        N1["wafr.evidence/v1<br/>9 normalized resource types"]
        N2["Schema validation"]
    end
    subgraph Core["Assessment core - IMPLEMENTED"]
        E["Check engine<br/>ok / fail / unknown"]
        K["Control catalog<br/>32 controls x 3 frameworks"]
        W["Waiver register<br/>expiring risk acceptance"]
        S["Scoring<br/>severity weighted, critical cap"]
    end
    subgraph Out["Delivery - IMPLEMENTED"]
        R1["JSON assessment"]
        R2["Markdown exec summary"]
        R3["HTML dashboard"]
        R4["CLI gate<br/>exit code 2"]
        R5["HTTP service<br/>no auth by design"]
    end
    C1 --> N1
    C2 -.-> N1
    C3 -.-> N1
    C4 --> N1
    N1 --> N2 --> E
    K --> E
    E --> W --> S
    S --> R1 & R2 & R3 & R4 & R5
```
