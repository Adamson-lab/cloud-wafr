"""Core data model. Pure stdlib, no I/O."""
from __future__ import annotations

from dataclasses import dataclass, field

CLOUDS = ("aws", "azure", "gcp")

PILLARS = {
    "security": "Security",
    "reliability": "Reliability",
    "operational_excellence": "Operational Excellence",
    "cost_optimization": "Cost Optimization",
    "performance_efficiency": "Performance Efficiency",
    "sustainability": "Sustainability",
}

SEVERITY_WEIGHT = {"critical": 10, "high": 6, "medium": 3, "low": 1}
SEVERITY_ORDER = ["critical", "high", "medium", "low"]

# Normalized resource vocabulary shared by every collector.
RESOURCE_TYPES = (
    "object_storage", "relational_db", "network_rule", "identity_account",
    "audit_log", "compute_group", "kms_key", "budget", "workload",
)


@dataclass(frozen=True)
class Resource:
    cloud: str
    account: str
    type: str
    id: str
    props: dict


@dataclass
class Control:
    id: str
    pillar: str
    severity: str
    title: str
    why: str                      # business impact, written for executives
    resource: str                 # normalized resource type this control evaluates
    asserts: list                 # [(prop, op, value), ...] all must hold
    remediation: str
    mappings: dict                # {"aws": "...", "azure": "...", "gcp": "..."}
    compliance: list = field(default_factory=list)
    where: list = field(default_factory=list)   # scope filter [(prop, op, value)]


@dataclass
class ControlResult:
    control_id: str
    cloud: str
    status: str                   # pass | fail | waived | unknown | na
    evaluated: int = 0
    failing: int = 0
    waived: int = 0
    unknown: int = 0


@dataclass
class Finding:
    control_id: str
    cloud: str
    account: str
    resource_id: str
    status: str                   # fail | waived | unknown
    severity: str
    pillar: str
    detail: str
    waiver: dict | None = None
