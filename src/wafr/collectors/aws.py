"""Live AWS collector (read-only). Requires boto3 and read-only IAM (SecurityAudit + budgets:Describe*).

STATUS: written against the documented boto3 API but NOT exercised against a real account in this
repository's CI. Treat as beta: run it first in a sandbox account. Operational attributes that are not
discoverable from APIs (DR test dates, SLOs, runbooks) come from attested workload manifests.
"""
from __future__ import annotations

from datetime import datetime, timezone

ADMIN_PORTS = (22, 3389)


def _tags(raw):
    return {t["Key"]: t["Value"] for t in raw or []}


def collect(profile=None, region=None) -> dict:
    import boto3
    from botocore.exceptions import ClientError

    s = boto3.Session(profile_name=profile, region_name=region)
    account = s.client("sts").get_caller_identity()["Account"]
    res: list[dict] = []

    # --- S3
    s3 = s.client("s3")
    for b in s3.list_buckets()["Buckets"]:
        n = b["Name"]
        p = {"encrypted": False, "cmk": False, "public_access": True, "versioning": False}
        try:
            rules = s3.get_bucket_encryption(Bucket=n)["ServerSideEncryptionConfiguration"]["Rules"]
            p["encrypted"] = True
            p["cmk"] = any(r["ApplyServerSideEncryptionByDefault"]["SSEAlgorithm"] == "aws:kms" for r in rules)
        except ClientError:
            pass
        try:
            pab = s3.get_public_access_block(Bucket=n)["PublicAccessBlockConfiguration"]
            p["public_access"] = not all(pab.values())
        except ClientError:
            pass
        p["versioning"] = s3.get_bucket_versioning(Bucket=n).get("Status") == "Enabled"
        try:
            p["data_class"] = _tags(s3.get_bucket_tagging(Bucket=n)["TagSet"]).get("data_class")
        except ClientError:
            pass
        res.append({"type": "object_storage", "id": n, "props": p})

    # --- RDS
    rds = s.client("rds")
    for page in rds.get_paginator("describe_db_instances").paginate():
        for d in page["DBInstances"]:
            tags = _tags(rds.list_tags_for_resource(ResourceName=d["DBInstanceArn"])["TagList"])
            res.append({"type": "relational_db", "id": d["DBInstanceIdentifier"], "props": {
                "encrypted": d["StorageEncrypted"], "multi_az": d["MultiAZ"],
                "backup_retention_days": d["BackupRetentionPeriod"], "public": d["PubliclyAccessible"],
                "deletion_protection": d["DeletionProtection"], "criticality": tags.get("criticality")}})

    # --- Security groups
    ec2 = s.client("ec2")
    for page in ec2.get_paginator("describe_security_groups").paginate():
        for g in page["SecurityGroups"]:
            exposed = False
            for perm in g["IpPermissions"]:
                open_world = any(r.get("CidrIp") == "0.0.0.0/0" for r in perm.get("IpRanges", [])) or \
                    any(r.get("CidrIpv6") == "::/0" for r in perm.get("Ipv6Ranges", []))
                if not open_world:
                    continue
                if perm.get("IpProtocol") == "-1":
                    exposed = True
                else:
                    lo, hi = perm.get("FromPort", 0), perm.get("ToPort", 65535)
                    exposed = exposed or any(lo <= port <= hi for port in ADMIN_PORTS)
            res.append({"type": "network_rule", "id": g["GroupId"],
                        "props": {"exposes_admin_to_internet": exposed}})

    # --- IAM
    iam = s.client("iam")
    summary = iam.get_account_summary()["SummaryMap"]
    res.append({"type": "identity_account", "id": "root",
                "props": {"kind": "root", "mfa_enabled": bool(summary.get("AccountMFAEnabled"))}})
    now = datetime.now(timezone.utc)
    for page in iam.get_paginator("list_users").paginate():
        for u in page["Users"]:
            name = u["UserName"]
            keys = iam.list_access_keys(UserName=name)["AccessKeyMetadata"]
            age = max(((now - k["CreateDate"]).days for k in keys), default=0)
            pols = iam.list_attached_user_policies(UserName=name)["AttachedPolicies"]
            res.append({"type": "identity_account", "id": name, "props": {
                "kind": "human", "privileged": any(x["PolicyName"] == "AdministratorAccess" for x in pols),
                "mfa_enabled": bool(iam.list_mfa_devices(UserName=name)["MFADevices"]),
                "key_age_days": age}})

    # --- CloudTrail
    trails = s.client("cloudtrail").describe_trails()["trailList"]
    res.append({"type": "audit_log", "id": "cloudtrail", "props": {
        "multi_region": any(t.get("IsMultiRegionTrail") for t in trails),
        "log_integrity": any(t.get("LogFileValidationEnabled") for t in trails)}})
    # retention_days is intentionally omitted: it is not derivable from the trail alone -> UNKNOWN, not guessed.

    # --- KMS (customer-managed, symmetric)
    kms = s.client("kms")
    for page in kms.get_paginator("list_keys").paginate():
        for k in page["Keys"]:
            try:
                md = kms.describe_key(KeyId=k["KeyId"])["KeyMetadata"]
                if md["KeyManager"] != "CUSTOMER" or md.get("KeySpec") != "SYMMETRIC_DEFAULT":
                    continue
                rot = kms.get_key_rotation_status(KeyId=k["KeyId"])["KeyRotationEnabled"]
                res.append({"type": "kms_key", "id": k["KeyId"], "props": {"rotation_enabled": rot}})
            except ClientError:
                continue

    # --- Budgets
    bud = s.client("budgets", region_name="us-east-1")
    budgets = bud.describe_budgets(AccountId=account).get("Budgets", [])
    for b in budgets:
        notes = bud.describe_notifications_for_budget(AccountId=account, BudgetName=b["BudgetName"])
        res.append({"type": "budget", "id": b["BudgetName"], "props": {"has_alerts": bool(notes.get("Notifications"))}})
    if not budgets:
        res.append({"type": "budget", "id": "none-configured", "props": {"has_alerts": False}})

    # --- Auto Scaling groups
    asg = s.client("autoscaling")
    for page in asg.get_paginator("describe_auto_scaling_groups").paginate():
        for g in page["AutoScalingGroups"]:
            tags = {t["Key"]: t["Value"] for t in g.get("Tags", [])}
            res.append({"type": "compute_group", "id": g["AutoScalingGroupName"], "props": {
                "zones": len(g["AvailabilityZones"]), "autoscaling": g["MaxSize"] > g["MinSize"],
                "criticality": tags.get("criticality")}})

    return {"schema": "wafr.evidence/v1", "cloud": "aws", "account": account,
            "collected_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "source": "wafr.collectors.aws", "resources": res}
