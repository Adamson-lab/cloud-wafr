# 09 - Evidence lineage for audit

```mermaid
flowchart LR
    A["Cloud API response"] --> B["Collector run id + timestamp"]
    B --> C["Normalized evidence JSON"]
    C --> D["Catalog version + git SHA"]
    D --> E["Assessment JSON"]
    F["Waiver file git history"] --> E
    E --> G["Executive summary"]
    E --> H["Dashboard"]
    E --> I["GRC export"]
    subgraph Reperformance["Auditor re-performance"]
        C --> J["wafr assess same inputs"]
        D --> J
        F --> J
        J --> K{"Same findings?"}
    end
```
Deterministic engine plus versioned inputs means an auditor can re-run the same evidence and catalog commit and
obtain the same findings (the `generated_at` field is the only non-deterministic output).
