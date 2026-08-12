"""PDF exporter (HTML + WeasyPrint)."""
from __future__ import annotations

import base64
import io
from typing import Any

from jinja2 import Template
from weasyprint import HTML

from ._helpers import build_chart_png, sections_in_order


PDF_TEMPLATE = Template("""<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<title>{{ project.name }} — Business Plan</title>
<style>
  @page { size: A4; margin: 2cm 1.8cm; @bottom-center { content: 'ALTIORA — Confidentiel — Page ' counter(page) ' / ' counter(pages); font-size: 9pt; color: #666; } }
  body { font-family: 'Helvetica', 'Arial', sans-serif; color: #1f2937; font-size: 11pt; line-height: 1.5; }
  h1 { color: #1e3a8a; border-bottom: 2px solid #1e3a8a; padding-bottom: 4px; margin-top: 24px; }
  h2 { color: #2563eb; margin-top: 18px; }
  h3 { color: #374151; }
  table { border-collapse: collapse; width: 100%; margin: 12px 0; }
  th, td { border: 1px solid #d1d5db; padding: 6px 10px; text-align: left; font-size: 10pt; }
  th { background: #f3f4f6; }
  .cover { text-align: center; padding: 80px 0; }
  .cover h1 { font-size: 32pt; border: none; color: #1e3a8a; }
  .cover p { color: #555; }
  .meta { margin: 24px auto; width: 70%; }
  .meta td { border: none; }
  img.chart { display: block; margin: 16px auto; max-width: 90%; }
</style>
</head>
<body>
  <div class="cover">
    <h1>{{ project.name }}</h1>
    <p>Business Plan — {{ project.sector or 'Secteur' }}</p>
    <p>Préparé par le cabinet <strong>ALTIORA</strong></p>
  </div>
  <table class="meta">
    <tr><td><strong>Client</strong></td><td>{{ project.client.full_name if project.client else '—' }}</td></tr>
    <tr><td><strong>Consultant</strong></td><td>{{ project.consultant.full_name if project.consultant else '—' }}</td></tr>
    <tr><td><strong>Statut</strong></td><td>{{ project.status }}</td></tr>
  </table>

  {% if years %}
  <h1>Synthèse financière</h1>
  <img class="chart" src="data:image/png;base64,{{ revenue_chart }}" />
  <table>
    <thead><tr><th>Année</th><th>Chiffre d'affaires</th><th>Résultat net</th><th>Trésorerie cumulée</th></tr></thead>
    <tbody>
      {% for y in years %}
        <tr>
          <td>{{ y.year_label }}</td>
          <td>{{ '{:,.0f}'.format(y.revenue) }} €</td>
          <td>{{ '{:,.0f}'.format(y.net_income) }} €</td>
          <td>{{ '{:,.0f}'.format(y.cumulative_cash_flow) }} €</td>
        </tr>
      {% endfor %}
    </tbody>
  </table>
  {% endif %}

  {% for label, html in sections_html %}
    <h1>{{ label }}</h1>
    {{ html | safe }}
  {% endfor %}
</body>
</html>
""")


def _md_to_html(md: str) -> str:
    import re

    lines = md.splitlines()
    out: list[str] = []
    in_list = False

    def close_list():
        nonlocal in_list
        if in_list:
            out.append("</ul>")
            in_list = False

    for raw in lines:
        line = raw.rstrip()
        if not line.strip():
            close_list()
            out.append("")
            continue
        m = re.match(r"^(#{1,6})\s+(.*)$", line)
        if m:
            close_list()
            level = len(m.group(1))
            out.append(f"<h{level + 1}>{_escape(m.group(2).strip())}</h{level + 1}>")
            continue
        if re.match(r"^\s*[-*]\s+", line):
            if not in_list:
                out.append("<ul>")
                in_list = True
            text = re.sub(r"^\s*[-*]\s+", "", line)
            out.append(f"<li>{_inline(text)}</li>")
            continue
        close_list()
        out.append(f"<p>{_inline(line)}</p>")
    close_list()
    return "\n".join(out)


def _inline(text: str) -> str:
    import re

    text = _escape(text)
    text = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", text)
    return text


def _escape(text: str) -> str:
    return text.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def export_pdf(project: dict[str, Any], financials: dict[str, Any]) -> bytes:
    years = financials.get("years") or []
    revenue_chart_b64 = ""
    if years:
        try:
            png = build_chart_png(years, "revenue", "#2563eb")
            revenue_chart_b64 = base64.b64encode(png).decode("ascii")
        except Exception:
            revenue_chart_b64 = ""

    bp = project.get("business_plan") or {}
    sections = bp.get("sections") or {}
    sections_html = [(label, _md_to_html(content or "")) for label, content in sections_in_order(sections)]

    html_str = PDF_TEMPLATE.render(
        project=project,
        years=years,
        revenue_chart=revenue_chart_b64,
        sections_html=sections_html,
    )
    return HTML(string=html_str).write_pdf()
