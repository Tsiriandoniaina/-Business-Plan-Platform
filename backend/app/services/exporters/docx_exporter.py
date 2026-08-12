"""DOCX exporter."""
from __future__ import annotations

import io
from typing import Any

from docx import Document
from docx.shared import Cm, Pt, RGBColor

from ._helpers import build_chart_png, sections_in_order


def export_docx(project: dict[str, Any], financials: dict[str, Any]) -> bytes:
    doc = Document()

    # Title
    title = doc.add_heading(project.get("name") or "Business Plan", level=0)
    title.alignment = 1
    sub = doc.add_paragraph()
    sub.alignment = 1
    run = sub.add_run("Cabinet ALTIORA — Document confidentiel")
    run.italic = True
    run.font.size = Pt(10)
    run.font.color.rgb = RGBColor(0x55, 0x55, 0x55)

    # Cover details
    doc.add_paragraph()
    info = doc.add_table(rows=4, cols=2)
    info.style = "Light List"
    info.cell(0, 0).text = "Secteur"
    info.cell(0, 1).text = project.get("sector") or "—"
    info.cell(1, 0).text = "Client"
    info.cell(1, 1).text = (project.get("client") or {}).get("full_name", "—")
    info.cell(2, 0).text = "Consultant"
    info.cell(2, 1).text = (project.get("consultant") or {}).get("full_name", "—")
    info.cell(3, 0).text = "Statut"
    info.cell(3, 1).text = project.get("status", "—")

    # Financial summary chart
    years = financials.get("years") or []
    if years:
        doc.add_heading("Synthèse financière", level=1)
        try:
            png = build_chart_png(years, "revenue", "#2563eb")
            doc.add_picture(io.BytesIO(png), width=Cm(14))
        except Exception:
            pass
        table = doc.add_table(rows=1, cols=4)
        table.style = "Light Grid Accent 1"
        hdr = table.rows[0].cells
        hdr[0].text = "Année"
        hdr[1].text = "Chiffre d'affaires"
        hdr[2].text = "Résultat net"
        hdr[3].text = "Trésorerie cumulée"
        for y in years:
            row = table.add_row().cells
            row[0].text = y["year_label"]
            row[1].text = f"{y['revenue']:,.0f} €"
            row[2].text = f"{y['net_income']:,.0f} €"
            row[3].text = f"{y['cumulative_cash_flow']:,.0f} €"

    # Sections
    bp = project.get("business_plan") or {}
    sections = bp.get("sections") or {}
    for label, content in sections_in_order(sections):
        doc.add_heading(label, level=1)
        for paragraph in (content or "").split("\n\n"):
            if paragraph.strip():
                doc.add_paragraph(paragraph.strip())

    buf = io.BytesIO()
    doc.save(buf)
    return buf.getvalue()
