# 08 - Threat model and trust boundaries

```mermaid
flowchart LR
    subgraph TB1["Trust boundary: customer cloud"]
        API1["Cloud read APIs"]
    end
    subgraph TB2["Trust boundary: collector"]
        COL["Collector<br/>read-only, no write permissions"]
    end
    subgraph TB3["Trust boundary: platform"]
        VAL["Schema validation<br/>untrusted input"]
        CORE["Engine"]
        WAIV["Waiver file<br/>reviewed via PR"]
    end
    subgraph TB4["Trust boundary: consumers"]
        UI["Dashboard"]
        GATE["CI gate"]
    end
    API1 -->|"T1 over-privileged role"| COL
    COL -->|"T2 tampered evidence"| VAL
    VAL --> CORE
    WAIV -->|"T3 silent risk acceptance"| CORE
    CORE -->|"T4 inflated score"| UI
    CORE --> GATE
    UI -->|"T5 unauthenticated exposure"| X["Mitigation: OIDC proxy, localhost default"]
```

| Threat | Mitigation in this repo |
|---|---|
| T1 over-privileged collector | Documented read-only roles; no write calls exist in the collector |
| T2 tampered/invalid evidence | Strict schema validation; unknown types rejected |
| T3 silent risk acceptance | Waivers need owner, justification, expiry; expired waivers shown and never honored |
| T4 score inflation | Missing evidence is UNKNOWN and reported as coverage gap; critical findings cap rating |
| T5 exposed dashboard | Binds 127.0.0.1 by default; CSP and nosniff headers; documented as no-auth |
