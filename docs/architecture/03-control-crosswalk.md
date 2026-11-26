# 03 - One control, three frameworks (data model)

```mermaid
erDiagram
    CONTROL ||--o{ FRAMEWORK_REF : "maps to"
    CONTROL ||--o{ COMPLIANCE_TAG : "indicative crosswalk"
    CONTROL }o--|| PILLAR : "belongs to"
    CONTROL }o--|| RESOURCE_TYPE : "evaluates"
    CONTROL ||--o{ ASSERTION : "requires"
    RESOURCE_TYPE ||--o{ RESOURCE : "instances"
    RESOURCE }o--|| CLOUD_ACCOUNT : "lives in"
    RESOURCE ||--o{ FINDING : "may produce"
    FINDING }o--o| WAIVER : "may be accepted by"
    CONTROL {
        string id "SEC-002"
        string severity "critical|high|medium|low"
        string why "executive impact statement"
    }
    FRAMEWORK_REF {
        string cloud "aws|azure|gcp"
        string reference "pillar topic"
    }
    WAIVER {
        string owner
        string justification
        date expires
    }
    FINDING {
        string status "fail|waived|unknown"
        string detail
    }
```

```mermaid
flowchart LR
    SEC002["SEC-002<br/>Storage not public"]
    SEC002 --> A["AWS: S3 bucket"]
    SEC002 --> B["Azure: Storage account container"]
    SEC002 --> G["GCP: Cloud Storage bucket"]
    A --> NORM["object_storage<br/>public_access = false"]
    B --> NORM
    G --> NORM
```
