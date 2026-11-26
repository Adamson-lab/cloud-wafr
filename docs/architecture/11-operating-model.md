# 11 - Operating model

```mermaid
flowchart TD
    CCOE["Cloud Center of Excellence<br/>owns catalog"] -->|"proposes controls"| ARB["Architecture Review Board"]
    ARB -->|"approves catalog PR"| REPO[("Catalog in git")]
    REPO --> RUN["Automated assessments"]
    RUN --> OWN["Workload owners<br/>fix findings"]
    OWN -->|"cannot fix in time"| RISK["Risk committee"]
    RISK -->|"time-boxed waiver"| REPO
    RUN --> EXEC["Executive scorecard monthly"]
    EXEC --> BOARD["Board risk committee quarterly"]
    EXEC -->|"funding decisions"| CCOE
```
