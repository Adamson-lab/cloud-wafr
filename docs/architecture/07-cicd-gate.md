# 07 - Governance gate in delivery

```mermaid
flowchart LR
    DEV["Developer PR"] --> IAC["IaC plan"]
    IAC --> PAC["Policy as code"]
    PAC --> WAFR{"wafr assess<br/>--fail-on critical<br/>--min-score 80"}
    WAFR -- "exit 0" --> CAB["Change record auto-approved"]
    WAFR -- "exit 2" --> BLOCK["Blocked with findings"]
    BLOCK --> FIX["Fix or request waiver"]
    FIX --> WV["Waiver with owner and expiry"]
    WV --> WAFR
    CAB --> DEPLOY["Deploy"]
    DEPLOY --> DRIFT["Scheduled re-assessment"]
    DRIFT --> TREND[("Score trend / baseline diff")]
```
