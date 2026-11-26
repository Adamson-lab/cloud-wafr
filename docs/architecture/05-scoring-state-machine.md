# 05 - Finding and rating logic

```mermaid
stateDiagram-v2
    [*] --> Evaluate
    Evaluate --> Unknown: property missing
    Evaluate --> Fail: assertion false
    Evaluate --> Pass: all assertions true
    Fail --> Waived: active waiver matches
    Fail --> Fail: waiver expired or absent
    Unknown --> Fail: evidence supplied and wrong
    Unknown --> Pass: evidence supplied and right
    Waived --> Fail: waiver expires
    Pass --> [*]
    Waived --> [*]
```

```mermaid
flowchart TD
    A["Weighted score 0-100<br/>critical 10, high 6, medium 3, low 1"] --> B{"Open critical findings?"}
    B -- "no" --> C{"Score band"}
    B -- "yes" --> D["Cap at Needs Improvement"]
    C -- ">= 90" --> E["Strong"]
    C -- ">= 75" --> F["Adequate"]
    C -- ">= 60" --> G["Needs Improvement"]
    C -- "< 60" --> H["At Risk"]
    D --> G
```
Unknown evidence is excluded from the denominator and reported as **evidence coverage** so a missing
data source can never inflate a score.
