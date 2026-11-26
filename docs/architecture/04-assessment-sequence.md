# 04 - Assessment run (sequence)

```mermaid
sequenceDiagram
    autonumber
    actor Ops as Scheduler / CI
    participant Col as Collector
    participant Cloud as Cloud APIs read-only
    participant Val as Validator
    participant Eng as Check engine
    participant Reg as Waiver register
    participant Sco as Scoring
    participant Out as Reports and gate

    Ops->>Col: start run
    Col->>Cloud: list resources
    Cloud-->>Col: native objects
    Col->>Val: wafr.evidence/v1 document
    Val-->>Col: reject if schema invalid
    Val->>Eng: normalized resources
    loop each control
        Eng->>Eng: scope filter then assertions
        Eng-->>Eng: ok / fail / unknown per resource
    end
    Eng->>Reg: failing findings
    Reg-->>Eng: waived if active, expired ignored
    Eng->>Sco: per control per cloud results
    Sco-->>Out: scores, rating, critical cap
    Out-->>Ops: reports plus exit code 0 or 2
```
