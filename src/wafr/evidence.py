"""Evidence loading and validation (schema: wafr.evidence/v1)."""
from __future__ import annotations

import json
from pathlib import Path

from .models import CLOUDS, RESOURCE_TYPES, Resource

SCHEMA = "wafr.evidence/v1"


def validate_evidence(doc: dict) -> list[str]:
    errs = []
    if doc.get("schema") != SCHEMA:
        errs.append(f"schema must be {SCHEMA!r}")
    if doc.get("cloud") not in CLOUDS:
        errs.append(f"cloud must be one of {CLOUDS}")
    for key in ("account", "collected_at"):
        if not doc.get(key):
            errs.append(f"missing {key}")
    resources = doc.get("resources")
    if not isinstance(resources, list):
        errs.append("resources must be a list")
        return errs
    for i, r in enumerate(resources):
        if r.get("type") not in RESOURCE_TYPES:
            errs.append(f"resources[{i}]: unknown type {r.get('type')!r}")
        if not r.get("id"):
            errs.append(f"resources[{i}]: missing id")
        if not isinstance(r.get("props", {}), dict):
            errs.append(f"resources[{i}]: props must be an object")
    return errs


def to_resources(doc: dict) -> list[Resource]:
    errs = validate_evidence(doc)
    if errs:
        raise ValueError("invalid evidence: " + "; ".join(errs))
    return [Resource(doc["cloud"], doc["account"], r["type"], r["id"], r.get("props", {}))
            for r in doc["resources"]]


def load_paths(paths) -> list[dict]:
    docs = []
    for p in map(Path, paths):
        files = sorted(p.glob("*.json")) if p.is_dir() else [p]
        for f in files:
            doc = json.loads(f.read_text())
            if isinstance(doc, dict) and doc.get("schema") == SCHEMA:
                docs.append(doc)
    if not docs:
        raise ValueError("no evidence documents found")
    return docs
