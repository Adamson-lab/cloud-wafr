"""Report renderers: JSON, Markdown, and a self-contained HTML executive dashboard."""
from __future__ import annotations

import json
from html import escape

from .models import CLOUDS, PILLARS

SEV_COLOR = {"critical": "#b42318", "high": "#c4320a", "medium": "#b54708", "low": "#475467"}


def to_json(a: dict) -> str:
    return json.dumps(a, indent=2, default=list)


def _fmt(v):
    return "n/a" if v is None else f"{v:.1f}"


def to_markdown(a: dict, delta: dict | None = None) -> str:
    s = a["scores"]
    clouds = list(s["by_cloud"])
    out = ["# Well-Architected Assessment - Executive Summary", ""]
    out.append(f"**Rating: {a['rating']}** | Overall score **{_fmt(s['overall'])}** | "
               f"Open critical findings **{a['critical_open']}** | "
               f"Evidence coverage **{_fmt(a['evidence_coverage'])}%** | "
               f"Active waivers {a['active_waivers']} | Expired waivers {len(a['expired_waivers'])}")
    if delta:
        out.append(f"\nSince baseline: score delta **{delta['score_delta']}**, "
                   f"{len(delta['new'])} new failing, {len(delta['resolved'])} resolved.")
    out += ["", "## Pillar x cloud scores", "",
            "| Pillar | " + " | ".join(c.upper() for c in clouds) + " | All |",
            "|---|" + "---|" * (len(clouds) + 1)]
    for p, label in PILLARS.items():
        row = [_fmt(s["by_pillar_cloud"][p][c]) for c in clouds]
        out.append(f"| {label} | " + " | ".join(row) + f" | {_fmt(s['by_pillar'][p])} |")
    out += ["", "## Top risks (severity x blast radius)", ""]
    for i, t in enumerate(a["top_risks"][:10], 1):
        out.append(f"{i}. **[{t['severity'].upper()}] {t['control_id']} - {t['title']}** "
                   f"({t['failing_resources']} resources; {', '.join(t['clouds'])})")
        out.append(f"   - Why it matters: {t['why']}")
        out.append(f"   - Fix: {t['remediation']}")
        if t["compliance"]:
            out.append(f"   - Indicative mappings: {', '.join(t['compliance'])}")
    if a["expired_waivers"]:
        out += ["", "## Expired risk acceptances (NOT honored)", ""]
        for w in a["expired_waivers"]:
            out.append(f"- {w['control_id']} on `{w['resource']}` - owner {w['owner']}, expired {w['expires']}")
    return "\n".join(out) + "\n"


def _color(v):
    if v is None:
        return "#d0d5dd"
    return f"hsl({max(0, min(120, (v - 40) * 2))},62%,72%)"


def to_html(a: dict, delta: dict | None = None) -> str:
    s = a["scores"]
    clouds = list(s["by_cloud"])
    e = escape
    kpis = [("Overall score", _fmt(s["overall"])), ("Rating", a["rating"]),
            ("Open critical", str(a["critical_open"])),
            ("Evidence coverage", _fmt(a["evidence_coverage"]) + "%"),
            ("Expired waivers", str(len(a["expired_waivers"])))]
    if delta and delta["score_delta"] is not None:
        kpis.append(("Delta vs baseline", f"{delta['score_delta']:+}"))
    kpi_html = "".join(f"<div class=kpi><span>{e(k)}</span><b>{e(v)}</b></div>" for k, v in kpis)
    head = "".join(f"<th>{c.upper()}</th>" for c in clouds)
    rows = ""
    for p, label in PILLARS.items():
        cells = "".join(
            f"<td style='background:{_color(s['by_pillar_cloud'][p][c])}'>{_fmt(s['by_pillar_cloud'][p][c])}</td>"
            for c in clouds)
        rows += (f"<tr><th>{e(label)}</th>{cells}"
                 f"<td style='background:{_color(s['by_pillar'][p])}'><b>{_fmt(s['by_pillar'][p])}</b></td></tr>")
    risks = ""
    for t in a["top_risks"][:12]:
        risks += (f"<tr><td><span class=sev style='background:{SEV_COLOR[t['severity']]}'>"
                  f"{e(t['severity'])}</span></td><td>{e(t['control_id'])}</td>"
                  f"<td><b>{e(t['title'])}</b><br><small>{e(t['why'])}</small></td>"
                  f"<td>{t['failing_resources']}</td><td>{e(', '.join(t['clouds']))}</td>"
                  f"<td><small>{e(t['remediation'])}</small></td></tr>")
    accts = "".join(f"<li>{c['cloud'].upper()} - {e(c['alias'] or c['account'])} "
                    f"<small>(collected {e(c['collected_at'])})</small></li>" for c in a["meta"]["accounts"])
    exp = ""
    if a["expired_waivers"]:
        exp = "<h2>Expired risk acceptances (not honored)</h2><ul>" + "".join(
            f"<li>{e(w['control_id'])} on <code>{e(w['resource'])}</code> - {e(w['owner'])}, expired {e(w['expires'])}</li>"
            for w in a["expired_waivers"]) + "</ul>"
    return f"""<!doctype html><html lang=en><head><meta charset=utf-8>
<meta name=viewport content="width=device-width,initial-scale=1"><title>Well-Architected Executive Dashboard</title>
<style>
:root{{--bg:#fff;--fg:#101828;--mut:#667085;--card:#f2f4f7;--line:#d0d5dd}}
@media (prefers-color-scheme:dark){{:root{{--bg:#0c111d;--fg:#f2f4f7;--mut:#98a2b3;--card:#161b26;--line:#333741}}}}
body{{font:15px/1.5 system-ui,sans-serif;background:var(--bg);color:var(--fg);margin:0;padding:24px;max-width:1150px;margin:auto}}
h1{{margin:0 0 4px}}h2{{margin-top:32px}}.kpis{{display:flex;gap:12px;flex-wrap:wrap}}
.kpi{{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:12px 16px;min-width:140px}}
.kpi span{{display:block;color:var(--mut);font-size:12px}}.kpi b{{font-size:24px}}
table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid var(--line);padding:8px;text-align:left;vertical-align:top}}
.heat td{{text-align:center;color:#101828;font-size:18px}}.sev{{color:#fff;padding:2px 8px;border-radius:10px;font-size:12px}}
small{{color:var(--mut)}}.scroll{{overflow-x:auto}}
</style></head><body>
<h1>Well-Architected Executive Dashboard</h1>
<small>AWS Well-Architected | Azure Well-Architected | Google Cloud Architecture Framework - one control catalog.
As of {e(a['meta']['as_of'])} | {a['meta']['controls']} controls</small>
<h2>Posture</h2><div class=kpis>{kpi_html}</div>
<h2>Pillar by cloud (0-100, severity-weighted)</h2>
<div class=scroll><table class=heat><tr><th></th>{head}<th>ALL</th></tr>{rows}</table></div>
<h2>Top risks</h2><div class=scroll><table><tr><th>Severity</th><th>Control</th><th>Risk</th><th>Resources</th><th>Clouds</th><th>Remediation</th></tr>{risks}</table></div>
{exp}<h2>Scope</h2><ul>{accts}</ul></body></html>"""
