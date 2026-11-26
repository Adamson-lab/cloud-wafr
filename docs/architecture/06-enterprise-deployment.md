# 06 - Target multi-cloud, multi-account deployment

```mermaid
flowchart TB
    subgraph SecOU["Security OU / Management group / Folder"]
        direction TB
        subgraph Plat["wafr platform account"]
            SCH["Scheduler"] --> COLL["Collector runners<br/>private subnets"]
            COLL --> STORE[("Evidence store<br/>WORM, KMS CMK")]
            STORE --> CORE["Assessment core"]
            CORE --> API["Dashboard / API<br/>behind OIDC proxy"]
        end
    end
    subgraph AWSOrg["AWS Organization"]
        AR["Read-only audit role<br/>in every account"]
    end
    subgraph AzMG["Azure Tenant"]
        AM["Reader + Security Reader<br/>managed identity"]
    end
    subgraph GOrg["GCP Organization"]
        GM["Viewer + Asset Viewer<br/>service account, WIF"]
    end
    COLL -- "STS AssumeRole" --> AR
    COLL -- "workload identity" --> AM
    COLL -- "workload identity federation" --> GM
    API --> SSO["Enterprise IdP"]
    CORE --> GRC[("GRC platform")]
```
No static cloud credentials: each hop uses federation. The evidence store is write-once so an assessment
can be re-performed for an auditor.
