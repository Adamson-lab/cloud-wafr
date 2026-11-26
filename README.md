# cloud-wafr

**One control catalog. Three cloud Well-Architected frameworks. Evidence-based, auditable, gate-able.**

Large enterprises run AWS Well-Architected, Azure Well-Architected and Google Cloud Architecture Framework
reviews as workshops: slow, subjective, different scales per cloud, stale a month later. `cloud-wafr` turns them
into a repeatable pipeline: collect read-only evidence, normalize it, evaluate 32 cross-cloud controls, apply
expiring risk acceptances, and produce one comparable score and an executive risk list.

## Try it in 30 seconds (zero dependencies, Python 3.10+)

```bash
PYTHONPATH=src python -m wafr assess examples/evidence --waivers examples/waivers.json --out out
open out/dashboard.html          # heatmap: pillar x cloud, top risks, expired waivers
PYTHONPATH=src python -m wafr serve --evidence examples/evidence   # http://127.0.0.1:8080
PYTHONPATH=src python -m unittest discover -s tests -v             # 20 tests
```

The example evidence is **synthetic** data for a fictional bank, "Meridian Global Bank".
A pre-generated report is in [`examples/output/`](examples/output/).

## What it does

```mermaid
flowchart LR
    A["Cloud evidence<br/>AWS / Azure / GCP"] --> B["Normalize<br/>wafr.evidence/v1"]
    B --> C["32 controls<br/>AWS + Azure + GCP refs"]
    C --> D["Waivers<br/>owner + expiry"]
    D --> E["Score<br/>severity weighted"]
    E --> F["Exec dashboard"]
    E --> G["CI gate exit 2"]
    E --> H["JSON for GRC"]
```

Design decisions that matter to a regulated buyer:

* **Unknown is not pass.** Missing evidence is reported as a coverage gap, never silently scored.
* **Risk acceptance expires.** Waivers need an owner and a date; expired waivers are shown and not honored.
* **Open critical findings cap the rating**, whatever the average says.
* **Deterministic.** Same evidence + same catalog commit = same findings, so an auditor can re-perform it.
* **Read-only.** No remediation code exists in the repo.

## CLI

| Command | Purpose |
|---|---|
| `wafr assess EVIDENCE... [--waivers f] [--baseline prev.json]` | run, write JSON / Markdown / HTML |
| `--min-score N`, `--fail-on critical`, `--fail-on-expired-waivers` | CI / change-advisory gate (exit code 2) |
| `wafr catalog` / `wafr coverage` | list controls / print AWS-Azure-GCP crosswalk |
| `wafr serve` | dashboard + `POST /api/assess` (no auth: localhost only) |
| `wafr collect aws` | live read-only AWS evidence (beta, needs boto3) |

## Architecture

Twelve diagrams in [`docs/architecture/`](docs/architecture/README.md): context, containers, crosswalk data model,
sequence, rating logic, multi-cloud deployment, CI gate, threat model, evidence lineage, scale-out, operating model,
roadmap. Executive framing: [`docs/EXECUTIVE_BRIEF.md`](docs/EXECUTIVE_BRIEF.md).

## Honest status

| Area | State |
|---|---|
| Engine, scoring, waivers, reports, CLI, HTTP service | Implemented and tested (20 tests) |
| Sample evidence for 3 clouds | Synthetic |
| AWS live collector | Written to the boto3 API, **not yet run against a real account**; treat as beta |
| Azure and GCP live collectors | **Not implemented**; interface in [`docs/COLLECTORS.md`](docs/COLLECTORS.md) |
| Framework references | Indicative; validate against current frameworks ([`docs/FRAMEWORK_MAPPING.md`](docs/FRAMEWORK_MAPPING.md)) |
| Compliance mappings (NIST, PCI, DORA...) | Indicative crosswalk, **not a compliance attestation** |
| Scale-out, GRC export, operational attestations ingestion | Design only (diagrams 06, 10) |

## Layout

```
src/wafr/        engine, catalog, scoring, waivers, reports, cli, serve, collectors/
tests/           unittest suite
examples/        synthetic evidence, waivers, generated output
docs/            architecture diagrams, ADRs, executive brief
```

MIT licensed.
