"""XLSX exporter."""
from __future__ import annotations

import io
from typing import Any

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill


HEADER_FILL = PatternFill("solid", fgColor="1E3A8A")
HEADER_FONT = Font(bold=True, color="FFFFFF")


def _write_table(ws, rows, headers):
    for col_idx, h in enumerate(headers, start=1):
        c = ws.cell(row=1, column=col_idx, value=h)
        c.fill = HEADER_FILL
        c.font = HEADER_FONT
        c.alignment = Alignment(horizontal="center")
    for r_idx, row in enumerate(rows, start=2):
        for c_idx, value in enumerate(row, start=1):
            ws.cell(row=r_idx, column=c_idx, value=value)
    for col in ws.columns:
        max_len = 10
        letter = col[0].column_letter
        for cell in col:
            v = cell.value
            if v is not None:
                max_len = max(max_len, min(50, len(str(v)) + 2))
        ws.column_dimensions[letter].width = max_len


def export_xlsx(project: dict[str, Any], financials: dict[str, Any]) -> bytes:
    wb = Workbook()

    # Hypothèses
    ws = wb.active
    ws.title = "Hypothèses"
    h = project.get("hypothesis") or {}
    rows = [
        ("Horizon (années)", h.get("horizon_years")),
        ("Devise", h.get("currency")),
        ("CA initial", h.get("initial_revenue")),
        ("Taux de croissance", h.get("growth_rate")),
        ("Charges fixes annuelles", h.get("fixed_costs_yearly")),
        ("Ratio charges variables", h.get("variable_cost_ratio")),
        ("Investissement initial", h.get("initial_investment")),
        ("Fonds propres", h.get("equity")),
        ("Emprunt", h.get("loan_amount")),
        ("Taux d'intérêt", h.get("loan_rate")),
        ("Durée emprunt (années)", h.get("loan_duration_years")),
        ("DSO (jours)", h.get("dso_days")),
        ("DPO (jours)", h.get("dpo_days")),
        ("Stock (jours)", h.get("inventory_days")),
        ("Taux d'IS", h.get("tax_rate")),
    ]
    _write_table(ws, rows, ["Hypothèse", "Valeur"])

    # Compte de résultat
    ws2 = wb.create_sheet("Compte de résultat")
    years = financials.get("years") or []
    headers = [
        "Année",
        "CA",
        "Charges variables",
        "Charges fixes",
        "Amortissements",
        "EBE",
        "EBIT",
        "Intérêts",
        "Résultat net",
    ]
    rows2 = [
        (
            y["year_label"],
            y["revenue"],
            y["variable_costs"],
            y["fixed_costs"],
            y["depreciation"],
            y["ebitda"],
            y["ebit"],
            y["interest"],
            y["net_income"],
        )
        for y in years
    ]
    _write_table(ws2, rows2, headers)

    # Cash-flow & BFR
    ws3 = wb.create_sheet("Cash-flow & BFR")
    headers3 = [
        "Année",
        "Cash flow",
        "Trésorerie cumulée",
        "BFR",
        "Stocks",
        "Clients",
        "Fournisseurs",
        "Seuil de rentabilité",
    ]
    rows3 = [
        (
            y["year_label"],
            y["cash_flow"],
            y["cumulative_cash_flow"],
            y["bfr"],
            y["inventory_value"],
            y["receivables"],
            y["payables"],
            y["break_even_revenue"],
        )
        for y in years
    ]
    _write_table(ws3, rows3, headers3)

    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
