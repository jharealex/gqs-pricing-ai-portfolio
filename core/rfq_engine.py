"""
Automated Supplier Quote PDF Extraction, Multi-Source Reconciliation & Audit Excel Engine.

Demonstrates production-grade GQS automation:
  1. Multi-engine PDF extraction (pdfplumber primary + pypdf fallback)
  2. Cross-check against SAP Baseline Costing & Historical Pricing Reference
  3. Automated Control Gates (Cost Variance >= +8%, Margin Floor < 24%, Lead-Time Slip)
  4. Human-in-the-Loop Approval Table + Color-Coded Reconciliation Audit Excel (.xlsx)
"""
from __future__ import annotations

import datetime as dt
import io
import re
from typing import Any

import openpyxl
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
import pandas as pd
import pdfplumber
from pypdf import PdfReader

from core.synthetic_data import EQUIPMENT_LINES


def _extract_pdf_text(raw_bytes: bytes) -> tuple[str, str]:
    text = ""
    method = "pdfplumber"
    try:
        with pdfplumber.open(io.BytesIO(raw_bytes)) as pdf:
            parts = [(p.extract_text() or "") for p in pdf.pages]
            text = "\n".join(parts).strip()
    except Exception:
        text = ""

    if len(text) < 40:
        try:
            reader = PdfReader(io.BytesIO(raw_bytes))
            text = "\n".join((p.extract_text() or "") for p in reader.pages).strip()
            method = "pypdf"
        except Exception:
            method = "failed"
    return text, method


def _rx_val(text: str, pattern: str, default: str = "") -> str:
    m = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
    return m.group(1).strip() if m else default


def _parse_money(val: str) -> float:
    cleaned = re.sub(r"[^0-9.]", "", val or "")
    try:
        return float(cleaned)
    except ValueError:
        return 0.0


def parse_supplier_quote_pdfs(pdf_items: list[tuple[str, bytes]]) -> pd.DataFrame:
    """Parse a list of (filename, raw_bytes) supplier quote PDFs into a structured table."""
    rows: list[dict[str, Any]] = []
    for fname, raw in pdf_items:
        text, method = _extract_pdf_text(raw)
        quote_no = _rx_val(text, r"Quote\s*Number\s*:\s*([A-Z0-9\-]+)")
        rfq_ref = _rx_val(text, r"RFQ\s*Reference\s*:\s*([A-Z0-9\-]+)")
        supplier = _rx_val(text, r"Supplier\s*Name\s*:\s*([^\n]+)")
        date_iss = _rx_val(text, r"Date\s*Issued\s*:\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})")
        valid_to = _rx_val(text, r"Valid\s*Until\s*:\s*([0-9]{1,2}/[0-9]{1,2}/[0-9]{2,4})")
        region = _rx_val(text, r"Region\s*:\s*([^\n]+)")
        hub = _rx_val(text, r"GQS\s*Hub\s*:\s*([^\n]+)")
        client = _rx_val(text, r"End\s*Customer\s*:\s*([^\n]+)")
        equipment = _rx_val(text, r"Equipment\s*Line\s*:\s*([^\n]+)")
        incoterms = _rx_val(text, r"Delivery\s*Terms\s*:\s*([^\n]+)")
        qty_s = _rx_val(text, r"Quantity\s*:\s*(\d+)", "1")
        unit_cost_s = _rx_val(text, r"Unit\s*Cost\s*EUR\s*:\s*([0-9,\.]+)")
        lead_s = _rx_val(text, r"Lead\s*Time\s*Weeks\s*:\s*(\d+)", "0")

        qty = int(qty_s) if qty_s.isdigit() else 1
        unit_cost = _parse_money(unit_cost_s)
        lead_wk = int(lead_s) if lead_s.isdigit() else 0

        warns = []
        if not quote_no:
            warns.append("Missing Quote No")
        if not supplier:
            warns.append("Missing Supplier")
        if unit_cost <= 0:
            warns.append("Unparsed Unit Cost")

        rows.append({
            "File Name": fname,
            "Quote No": quote_no or "UNKNOWN",
            "RFQ Reference": rfq_ref or "UNMATCHED",
            "Supplier": supplier or "Unknown Supplier",
            "Region": region or "EMEA",
            "GQS Hub": hub or "Espoo, FI",
            "End Customer": client or "Unassigned",
            "Equipment Line": equipment or "Unclassified",
            "Qty": qty,
            "Quoted Unit Cost (EUR)": round(unit_cost, 2),
            "Total Supplier Cost (EUR)": round(unit_cost * qty, 2),
            "Lead Time (Weeks)": lead_wk,
            "Date Issued": date_iss,
            "Valid Until": valid_to,
            "Delivery Terms": incoterms,
            "Engine": method,
            "Parser Warnings": "; ".join(warns) if warns else "Clean",
        })

    return pd.DataFrame(rows)


def reconcile_quotes_with_sap(
    parsed_df: pd.DataFrame,
    gqs_df: pd.DataFrame,
    cost_alert_pct: float = 8.0,
    margin_floor_pct: float = 24.0,
) -> pd.DataFrame:
    """
    Reconcile extracted PDF quotes against SAP Costing baselines & historical margins.
    Generates an interactive Human-in-the-Loop Control Gate diff table.
    """
    if parsed_df.empty:
        return pd.DataFrame()

    sap_lookup = (
        gqs_df.groupby("Equipment_Line")["SAP_Ref_Unit_Cost_EUR"].median().to_dict()
        if not gqs_df.empty
        else {}
    )
    rfq_lookup = gqs_df.set_index("RFQ_ID").to_dict(orient="index") if not gqs_df.empty else {}

    diff_rows: list[dict[str, Any]] = []
    for _, r in parsed_df.iterrows():
        equip = str(r["Equipment Line"])
        rfq_id = str(r["RFQ Reference"])
        meta = EQUIPMENT_LINES.get(equip, {"base_cost": 25000.0, "target_margin": 28.0, "base_lead_wk": 6})
        sap_base = float(sap_lookup.get(equip, meta["base_cost"]))
        target_m = float(meta["target_margin"])
        base_lead = int(meta["base_lead_wk"])

        new_cost = float(r["Quoted Unit Cost (EUR)"])
        cost_delta_pct = ((new_cost - sap_base) / sap_base * 100.0) if sap_base > 0 else 0.0

        existing_rfq = rfq_lookup.get(rfq_id, {})
        if existing_rfq.get("Equipment_Line") == equip and existing_rfq.get("Quoted_Unit_Price_EUR"):
            existing_price = float(existing_rfq["Quoted_Unit_Price_EUR"])
        else:
            eq_prices = (
                gqs_df.loc[gqs_df["Equipment_Line"] == equip, "Quoted_Unit_Price_EUR"]
                if not gqs_df.empty
                else pd.Series(dtype=float)
            )
            existing_price = (
                float(eq_prices.median())
                if not eq_prices.empty
                else float(sap_base / (1.0 - target_m / 100.0))
            )
        proj_margin_pct = ((existing_price - new_cost) / existing_price * 100.0) if existing_price > 0 else 0.0

        rec_price = round(new_cost / (1.0 - target_m / 100.0), 2)
        lead_slip = int(r["Lead Time (Weeks)"]) - base_lead

        flags = []
        if cost_delta_pct >= cost_alert_pct:
            flags.append(f"Cost +{cost_delta_pct:.1f}% vs SAP")
        if proj_margin_pct < margin_floor_pct:
            flags.append(f"Margin {proj_margin_pct:.1f}% < {margin_floor_pct:.0f}% Floor")
        if lead_slip >= 2:
            flags.append(f"Lead +{lead_slip}w Slip")

        if flags:
            gate_status = "HUMAN REVIEW REQUIRED"
            recommended_action = f"Reprice to EUR {rec_price:,.0f} or Negotiate Supplier"
            auto_approve = False
        else:
            gate_status = "AUTO-VALIDATED"
            recommended_action = "Sync to SAP & Release Proposal"
            auto_approve = True

        diff_rows.append({
            "Approve?": auto_approve,
            "Control Gate": gate_status,
            "GQS Hub": r.get("GQS Hub", "Espoo, FI"),
            "Quote No": r["Quote No"],
            "RFQ Reference": rfq_id,
            "Supplier": r["Supplier"],
            "Equipment Line": equip,
            "SAP Baseline (EUR)": round(sap_base, 2),
            "PDF Cost (EUR)": round(new_cost, 2),
            "Cost Variance %": round(cost_delta_pct, 1),
            "Proj. Margin %": round(proj_margin_pct, 1),
            "Target Price (EUR)": rec_price,
            "Lead Slip (Wks)": lead_slip,
            "Governance Flags": " | ".join(flags) if flags else "Within Thresholds",
            "Recommended Action": recommended_action,
        })

    return pd.DataFrame(diff_rows)


def build_reconciliation_excel_bytes(
    parsed_df: pd.DataFrame,
    gate_df: pd.DataFrame,
) -> bytes:
    """Export a styled multi-tab Excel workbook with an embedded Governance Audit Log."""
    wb = openpyxl.Workbook()
    ws_gate = wb.active
    ws_gate.title = "Control_Gate_Decisions"
    ws_raw = wb.create_sheet("Extracted_PDF_Quotes")
    ws_log = wb.create_sheet("Governance_Audit_Log")

    hdr_fill = PatternFill("solid", fgColor="0F172A")
    hdr_font = Font(name="Calibri", size=10.5, bold=True, color="FFFFFF")
    ok_fill = PatternFill("solid", fgColor="ECFDF5")
    ok_font = Font(name="Calibri", size=10, bold=True, color="047857")
    warn_fill = PatternFill("solid", fgColor="FFF1F2")
    warn_font = Font(name="Calibri", size=10, bold=True, color="BE123C")
    thin = Side(style="thin", color="CBD5E1")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)

    def _write_df(ws, df: pd.DataFrame, status_col: str | None = None):
        cols = list(df.columns)
        ws.append(cols)
        ws.row_dimensions[1].height = 24
        for ci in range(1, len(cols) + 1):
            c = ws.cell(1, ci)
            c.fill = hdr_fill
            c.font = hdr_font
            c.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            c.border = border

        for r_idx, row_vals in enumerate(df.itertuples(index=False, name=None), start=2):
            ws.append(list(row_vals))
            ws.row_dimensions[r_idx].height = 20
            for ci, val in enumerate(row_vals, start=1):
                cell = ws.cell(r_idx, ci)
                cell.border = border
                if status_col and cols[ci - 1] == status_col:
                    if "REVIEW" in str(val).upper():
                        cell.fill = warn_fill
                        cell.font = warn_font
                    else:
                        cell.fill = ok_fill
                        cell.font = ok_font

        for ci, col_name in enumerate(cols, start=1):
            max_len = (
                max([len(str(col_name))] + [len(str(v)) for v in df[col_name].head(100)])
                if not df.empty
                else len(str(col_name))
            )
            ws.column_dimensions[get_column_letter(ci)].width = min(38, max(13, max_len + 4))
        ws.freeze_panes = "A2"
        if cols:
            ws.auto_filter.ref = f"A1:{get_column_letter(len(cols))}{max(1, len(df) + 1)}"

    _write_df(ws_gate, gate_df, status_col="Control Gate")
    _write_df(ws_raw, parsed_df)

    approved_cnt = int(gate_df["Approve?"].sum()) if (not gate_df.empty and "Approve?" in gate_df.columns) else 0
    flagged_cnt = int(gate_df["Control Gate"].str.contains("REVIEW", na=False).sum()) if not gate_df.empty else 0
    audit_df = pd.DataFrame([
        {
            "Audit Parameter": "Export Timestamp (UTC)",
            "Value": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M UTC"),
        },
        {"Audit Parameter": "Data Classification", "Value": "100% Synthetic Demo Data (Public Portfolio)"},
        {"Audit Parameter": "Total Supplier Quote PDFs Parsed", "Value": len(parsed_df)},
        {"Audit Parameter": "Control Gate Flagged (Human Review)", "Value": flagged_cnt},
        {"Audit Parameter": "Approved for SAP / CRM Sync", "Value": approved_cnt},
        {
            "Audit Parameter": "Governance Rule",
            "Value": "Cost Variance >= +8.0% or Projected Margin < 24.0% blocks auto-sync",
        },
    ])
    _write_df(ws_log, audit_df)

    buf = io.BytesIO()
    wb.save(buf)
    wb.close()
    return buf.getvalue()
