# 10 - Target architecture at 5,000 accounts

```mermaid
flowchart TB
    SCHED["Scheduler"] --> Q1[["Account queue"]]
    Q1 --> W1["Collector worker 1"]
    Q1 --> W2["Collector worker 2"]
    Q1 --> WN["Collector worker N"]
    W1 & W2 & WN --> OBJ[("Evidence object store<br/>partitioned cloud/account/date")]
    OBJ --> EVT[["Object-created events"]]
    EVT --> ENG["Stateless assessment workers"]
    ENG --> DB[("Results store")]
    DB --> API["API / dashboard"]
    DB --> FEED[["Findings stream"]]
    FEED --> GRC["GRC"]
    FEED --> SIEM["SIEM"]
    DLQ[["Dead-letter queue"]] -. "failed accounts" .-> OPS["Platform on-call"]
    Q1 -. retry .-> DLQ
```
The engine is a pure function over a document, so it parallelizes without coordination. This scale-out shape is a
design target; the repo ships the single-process core.
