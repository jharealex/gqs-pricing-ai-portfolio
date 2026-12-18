"""
100% Synthetic Commercial GQS & Grinding Services Dataset, Hub Adoption Telemetry
& Multi-Hub Sample Supplier Quote PDF Generator.

All figures, client names, supplier names, quote IDs, and prices are deterministically
generated in-memory for public portfolio demonstration. Zero proprietary or confidential
employer data is used anywhere in this repository.
"""
from __future__ import annotations

import datetime as dt
import io
from typing import Any

import numpy as np
import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import HRFlowable, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle


REGIONS = ["EMEA", "Americas", "APAC", "Africa & ME"]
GQS_HUBS = ["Espoo, FI", "York, PA", "Sorocaba, BR", "Vadodara, IN"]

EQUIPMENT_LINES = {
    "SAG Mill Liners": {"base_cost": 48500, "target_margin": 31.0, "base_lead_wk": 8, "code": "SAG"},
    "Ball Mill Pinion Kits": {"base_cost": 34200, "target_margin": 29.0, "base_lead_wk": 7, "code": "BML"},
    "HPGR Roll Assemblies": {"base_cost": 92000, "target_margin": 33.0, "base_lead_wk": 12, "code": "HPG"},
    "Crusher Wear Parts": {"base_cost": 18400, "target_margin": 27.0, "base_lead_wk": 5, "code": "CRW"},
    "Slurry Pump Spares": {"base_cost": 12600, "target_margin": 28.0, "base_lead_wk": 4, "code": "SLP"},
    "Regrind Mill Seals": {"base_cost": 22800, "target_margin": 30.0, "base_lead_wk": 6, "code": "RGM"},
}

HUB_CONFIG = {
    "Espoo, FI": {
        "regions": ["EMEA", "Africa & ME"],
        "region_weights": [0.72, 0.28],
        "clients": {
            "EMEA": ["Nordic Minerals Oy", "Baltic Aggregates AB", "Boreal Metals Group", "Alpine Ore GmbH"],
            "Africa & ME": ["Kalahari Mining Ltd", "Atlas Quarrying SA", "Rift Valley Metals", "Sahara Phosphate Co"],
        },
        "specialists": ["A. Lindholm", "M. Korhonen", "S. Bergstrom"],
        "tat_adj": -0.4,
    },
    "York, PA": {
        "regions": ["Americas"],
        "region_weights": [1.0],
        "clients": {
            "Americas": ["Pacific Ore Corp", "Laurentian Iron Inc", "Appalachian Aggregates", "Canyon Copper LLC"],
        },
        "specialists": ["J. Carter", "E. Vance"],
        "tat_adj": -0.1,
    },
    "Sorocaba, BR": {
        "regions": ["Americas"],
        "region_weights": [1.0],
        "clients": {
            "Americas": ["Andes Copper Holdings", "Sierra Mining SA", "Minas Gerais Iron SA", "Atacama Minerals"],
        },
        "specialists": ["R. Silva", "C. Mendes"],
        "tat_adj": 0.4,
    },
    "Vadodara, IN": {
        "regions": ["APAC"],
        "region_weights": [1.0],
        "clients": {
            "APAC": ["Southern Cross Mining", "Deccan Minerals Ltd", "Tasman Resources", "Indus Aggregates"],
        },
        "specialists": ["P. Patel", "A. Nair"],
        "tat_adj": 0.1,
    },
}

SUPPLIERS = [
    "NordCast Foundry",
    "Scandia Steel Forging",
    "Valkyrie Alloys",
    "Apex Wear Tech",
    "Polarmet Castings",
    "Boreal Elastomers",
    "Krono Machining",
    "Titan Bearing Co",
    "Sovereign Hydraulics",
    "Meridian Seals",
]


def generate_gqs_quotations(n_rows: int = 380, seed: int = 2026) -> pd.DataFrame:
    """Generate a realistic 12-month synthetic GQS quotation & pricing dataset across all 4 global hubs."""
    rng = np.random.default_rng(seed)
    start_date = dt.date(2026, 1, 5)
    end_date = dt.date(2026, 12, 15)
    span_days = (end_date - start_date).days

    hub_weights = [0.36, 0.24, 0.18, 0.22]
    equip_names = list(EQUIPMENT_LINES.keys())
    equip_weights = [0.24, 0.18, 0.12, 0.20, 0.15, 0.11]

    records: list[dict[str, Any]] = []
    for idx in range(1, n_rows + 1):
        hub = str(rng.choice(GQS_HUBS, p=hub_weights))
        hcfg = HUB_CONFIG[hub]
        reg = str(rng.choice(hcfg["regions"], p=hcfg["region_weights"]))
        equip = str(rng.choice(equip_names, p=equip_weights))
        meta = EQUIPMENT_LINES[equip]
        client = str(rng.choice(hcfg["clients"][reg]))
        supplier = str(rng.choice(SUPPLIERS))
        specialist = str(rng.choice(hcfg["specialists"]))

        q_type = "ETO Custom" if rng.random() < 0.36 else "Repeat Equipment"
        offset_d = int(rng.integers(0, span_days + 1))
        rfq_date = start_date + dt.timedelta(days=offset_d)
        q_num = (rfq_date.month - 1) // 3 + 1
        quarter = f"Q{q_num} 2026"
        month_lbl = rfq_date.strftime("%b")
        cw_num = rfq_date.isocalendar().week

        qty = int(rng.choice([1, 2, 3, 4, 6, 8], p=[0.28, 0.25, 0.18, 0.14, 0.09, 0.06]))
        sap_unit_cost = round(meta["base_cost"] * float(rng.uniform(0.88, 1.14)), 2)

        # Introduce realistic supplier cost variance (certain alloy/casting suppliers run hotter)
        supp_bias = 0.068 if supplier in ("Valkyrie Alloys", "Sovereign Hydraulics", "Polarmet Castings") else 0.014
        cost_var_pct = float(rng.normal(supp_bias, 0.045))
        supplier_unit_cost = round(sap_unit_cost * (1.0 + cost_var_pct), 2)

        # Pricing & Margin
        target_m = meta["target_margin"]
        margin_noise = float(rng.normal(-1.1 if q_type == "ETO Custom" else 0.9, 3.4))
        gross_margin_pct = round(
            float(np.clip(target_m + margin_noise - max(0.0, cost_var_pct * 45.0), 12.0, 44.0)), 1
        )
        quoted_unit_price = round(supplier_unit_cost / (1.0 - gross_margin_pct / 100.0), 2)
        total_quote_eur = round(quoted_unit_price * qty, 2)
        total_cost_eur = round(supplier_unit_cost * qty, 2)
        gross_profit_eur = round(total_quote_eur - total_cost_eur, 2)

        # Turnaround Days (SLA target = 5.0 business days) — gradually improves Q1 -> Q4 as adoption rises
        q_improvement = (q_num - 1) * 0.22
        base_tat = (6.3 if q_type == "ETO Custom" else 3.4) + hcfg["tat_adj"] - q_improvement
        if reg == "Africa & ME":
            base_tat += 0.8
        turnaround_days = round(float(np.clip(rng.gamma(shape=3.2, scale=max(1.2, base_tat) / 3.2), 1.0, 14.2)), 1)
        sla_met = turnaround_days <= 5.0

        # Outcome Status
        days_since = (end_date - rfq_date).days
        if days_since < 18:
            status = str(rng.choice(["In Review", "Quoted - Open", "Won"], p=[0.40, 0.44, 0.16]))
        else:
            win_prob = 0.49 if (sla_met and gross_margin_pct <= 33.5) else 0.31
            # Slight Q1 -> Q4 win-rate uplift from faster turnaround & cleaner pricing data
            win_prob = min(0.62, win_prob + (q_num - 1) * 0.025)
            status = str(
                rng.choice(
                    ["Won", "Lost - Price", "Lost - Lead Time", "Quoted - Open"],
                    p=[win_prob, 0.35 * (1 - win_prob), 0.27 * (1 - win_prob), 0.38 * (1 - win_prob)],
                )
            )

        # Data Governance & Naming Compliance (improves over quarters as ETO SharePoint standard rolls out)
        naming_err_prob = max(0.03, 0.14 - (q_num - 1) * 0.035)
        has_naming_issue = bool(rng.random() < naming_err_prob)
        has_cost_mismatch = bool(abs(cost_var_pct) >= 0.08)
        data_complete = (not has_naming_issue) and (rng.random() > 0.05)

        rfq_id = f"RFQ-2026-{idx:04d}"
        rev = f"R0{int(rng.choice([1, 1, 1, 2, 3]))}"
        st_code = {
            "Won": "WON",
            "In Review": "REV",
            "Quoted - Open": "QTD",
            "Lost - Price": "LST",
            "Lost - Lead Time": "LST",
        }[status]
        sp_filename = (
            f"Quote_{idx}_{equip.replace(' ', '')}_final_v2.xlsx"
            if has_naming_issue
            else f"{reg.split()[0].upper()}_{meta['code']}_{rfq_id}_{rev}_{st_code}.xlsx"
        )

        records.append({
            "RFQ_ID": rfq_id,
            "RFQ_Date": pd.Timestamp(rfq_date),
            "Quarter": quarter,
            "Month": month_lbl,
            "Month_Num": rfq_date.month,
            "CW": int(cw_num),
            "Region": reg,
            "GQS_Hub": hub,
            "Client": client,
            "Equipment_Line": equip,
            "Equip_Code": meta["code"],
            "Quote_Type": q_type,
            "Supplier": supplier,
            "GQS_Specialist": specialist,
            "Qty": qty,
            "SAP_Ref_Unit_Cost_EUR": sap_unit_cost,
            "Supplier_Unit_Cost_EUR": supplier_unit_cost,
            "Cost_Variance_Pct": round(cost_var_pct * 100.0, 1),
            "Quoted_Unit_Price_EUR": quoted_unit_price,
            "Total_Quote_EUR": total_quote_eur,
            "Total_Cost_EUR": total_cost_eur,
            "Gross_Profit_EUR": gross_profit_eur,
            "Gross_Margin_Pct": gross_margin_pct,
            "Target_Margin_Pct": target_m,
            "Margin_Gap_Pct": round(gross_margin_pct - target_m, 1),
            "Turnaround_Days": turnaround_days,
            "SLA_Met": sla_met,
            "Status": status,
            "Data_Complete": data_complete,
            "Naming_Compliant": not has_naming_issue,
            "Cost_Exception": has_cost_mismatch,
            "SharePoint_File": sp_filename,
            "Lead_Time_Weeks": max(2, meta["base_lead_wk"] + int(rng.integers(-1, 4))),
        })

    return pd.DataFrame(records).sort_values("RFQ_Date").reset_index(drop=True)


def generate_master_pricing_reference(df: pd.DataFrame) -> pd.DataFrame:
    """Build a trusted Historical Pricing & SAP Costing Reference Table for repeat equipment."""
    ref = (
        df.groupby(["Equipment_Line", "Equip_Code", "Supplier"], as_index=False)
        .agg(
            Historical_Quotes=("RFQ_ID", "count"),
            SAP_Baseline_Cost_EUR=("SAP_Ref_Unit_Cost_EUR", "median"),
            Median_Quoted_Price_EUR=("Quoted_Unit_Price_EUR", "median"),
            Avg_Margin_Pct=("Gross_Margin_Pct", "mean"),
            Avg_Lead_Weeks=("Lead_Time_Weeks", "mean"),
            Win_Rate_Pct=("Status", lambda s: (s == "Won").mean() * 100.0),
        )
    )
    for c in ("SAP_Baseline_Cost_EUR", "Median_Quoted_Price_EUR"):
        ref[c] = ref[c].round(0)
    for c in ("Avg_Margin_Pct", "Avg_Lead_Weeks", "Win_Rate_Pct"):
        ref[c] = ref[c].round(1)
    return ref.sort_values(["Equipment_Line", "Historical_Quotes"], ascending=[True, False]).reset_index(drop=True)


def generate_adoption_telemetry() -> tuple[pd.DataFrame, pd.DataFrame]:
    """
    Generate synthetic GQS Enablement & User Adoption telemetry across all 4 global hubs
    to demonstrate stakeholder engagement, training impact, and continuous improvement.
    """
    quarterly = pd.DataFrame([
        {
            "Quarter": "Q1 2026",
            "SharePoint_Compliance_Pct": 64.0,
            "Hours_Saved_Monthly": 85,
            "Active_BI_Users_Pct": 58.0,
            "PDF_Auto_Parsed_Pct": 22.0,
            "Milestone": "Standards & Taxonomy Kickoff",
        },
        {
            "Quarter": "Q2 2026",
            "SharePoint_Compliance_Pct": 78.5,
            "Hours_Saved_Monthly": 190,
            "Active_BI_Users_Pct": 74.0,
            "PDF_Auto_Parsed_Pct": 48.0,
            "Milestone": "Pilot PDF Gate (Espoo & York)",
        },
        {
            "Quarter": "Q3 2026",
            "SharePoint_Compliance_Pct": 89.0,
            "Hours_Saved_Monthly": 310,
            "Active_BI_Users_Pct": 86.0,
            "PDF_Auto_Parsed_Pct": 72.0,
            "Milestone": "Global Rollout (Sorocaba & Vadodara)",
        },
        {
            "Quarter": "Q4 2026",
            "SharePoint_Compliance_Pct": 95.2,
            "Hours_Saved_Monthly": 420,
            "Active_BI_Users_Pct": 93.5,
            "PDF_Auto_Parsed_Pct": 86.0,
            "Milestone": "AI Triage Copilot & Champions Network",
        },
    ])

    hubs = pd.DataFrame([
        {
            "GQS_Hub": "Espoo, FI",
            "Region_Scope": "EMEA & Africa/ME",
            "Specialists_Trained": "18 / 18",
            "BI_Adoption_Pct": 96.0,
            "SharePoint_Score_Pct": 97.2,
            "Hours_Saved_Mo": 148,
            "Champion_Status": "Lead Pilot Hub",
        },
        {
            "GQS_Hub": "York, PA",
            "Region_Scope": "North America",
            "Specialists_Trained": "14 / 15",
            "BI_Adoption_Pct": 93.0,
            "SharePoint_Score_Pct": 95.1,
            "Hours_Saved_Mo": 112,
            "Champion_Status": "Active Champions",
        },
        {
            "GQS_Hub": "Sorocaba, BR",
            "Region_Scope": "South America (LATAM)",
            "Specialists_Trained": "11 / 12",
            "BI_Adoption_Pct": 90.5,
            "SharePoint_Score_Pct": 92.8,
            "Hours_Saved_Mo": 76,
            "Champion_Status": "Scaling AI Gate",
        },
        {
            "GQS_Hub": "Vadodara, IN",
            "Region_Scope": "APAC & Global Support",
            "Specialists_Trained": "16 / 16",
            "BI_Adoption_Pct": 94.5,
            "SharePoint_Score_Pct": 95.8,
            "Hours_Saved_Mo": 84,
            "Champion_Status": "Automation Center",
        },
    ])
    return quarterly, hubs


def generate_sample_supplier_quote_pdfs() -> list[tuple[str, bytes]]:
    """
    Generate 4 realistic, 100% synthetic supplier quote PDFs in memory using ReportLab
    covering all 4 global GQS hubs (Espoo, York PA, Sorocaba BR, Vadodara IN).
    """
    samples = [
        {
            "filename": "EMEA_SAG_SQ-2026-8841_NordCast.pdf",
            "quote_no": "SQ-2026-8841",
            "rfq_ref": "RFQ-2026-0341",
            "date": "16/12/2026",
            "valid_until": "30/01/2027",
            "supplier": "NordCast Foundry",
            "region": "EMEA",
            "hub": "Espoo, FI",
            "client": "Nordic Minerals Oy",
            "equipment": "SAG Mill Liners",
            "part_code": "SAG-LIN-440-CR",
            "qty": 4,
            "unit_cost": 54950.00,  # +13% vs SAP baseline -> triggers Cost Alert!
            "lead_weeks": 11,       # +3 weeks slip -> triggers Lead Time Alert!
            "incoterms": "DAP Espoo Hub, Finland",
            "notes": "Alloy chrome surcharge applied due to Q4 foundry energy tariff.",
        },
        {
            "filename": "AMERICAS_HPG_SQ-2026-8842_Valkyrie.pdf",
            "quote_no": "SQ-2026-8842",
            "rfq_ref": "RFQ-2026-0348",
            "date": "17/12/2026",
            "valid_until": "15/02/2027",
            "supplier": "Valkyrie Alloys",
            "region": "Americas",
            "hub": "York, PA",
            "client": "Pacific Ore Corp",
            "equipment": "HPGR Roll Assemblies",
            "part_code": "HPG-ROLL-900-HD",
            "qty": 2,
            "unit_cost": 103400.00,  # +12.4% vs SAP baseline -> triggers Margin Breach!
            "lead_weeks": 14,
            "incoterms": "FCA York PA Service Center",
            "notes": "Includes tungsten carbide studding and ultrasonic NDT certificate.",
        },
        {
            "filename": "AMERICAS_BML_SQ-2026-8843_Polarmet.pdf",
            "quote_no": "SQ-2026-8843",
            "rfq_ref": "RFQ-2026-0351",
            "date": "17/12/2026",
            "valid_until": "20/02/2027",
            "supplier": "Polarmet Castings",
            "region": "Americas",
            "hub": "Sorocaba, BR",
            "client": "Andes Copper Holdings",
            "equipment": "Ball Mill Pinion Kits",
            "part_code": "BML-PIN-620-HD",
            "qty": 3,
            "unit_cost": 37450.00,  # +9.5% vs SAP baseline -> triggers Cost Review!
            "lead_weeks": 8,
            "incoterms": "CIF Sorocaba Hub, Brazil",
            "notes": "Forged pinion shaft with revised Q4 maritime freight allocation.",
        },
        {
            "filename": "APAC_CRW_SQ-2026-8844_ApexWear.pdf",
            "quote_no": "SQ-2026-8844",
            "rfq_ref": "RFQ-2026-0354",
            "date": "18/12/2026",
            "valid_until": "28/02/2027",
            "supplier": "Apex Wear Tech",
            "region": "APAC",
            "hub": "Vadodara, IN",
            "client": "Deccan Minerals Ltd",
            "equipment": "Crusher Wear Parts",
            "part_code": "CRW-MANT-210-MN",
            "qty": 6,
            "unit_cost": 18150.00,  # -1.4% vs SAP baseline -> Clean Auto-Approve!
            "lead_weeks": 5,
            "incoterms": "DAP Vadodara Warehouse, India",
            "notes": "Repeat specification under 2026 Global Frame Agreement.",
        },
    ]

    styles = getSampleStyleSheet()
    title_s = ParagraphStyle(
        "QTitle", parent=styles["Normal"], fontName="Helvetica-Bold", fontSize=16,
        textColor=colors.HexColor("#0F172A"), spaceAfter=4,
    )
    sub_s = ParagraphStyle(
        "QSub", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5,
        textColor=colors.HexColor("#475569"), spaceAfter=10,
    )
    body_s = ParagraphStyle(
        "QBody", parent=styles["Normal"], fontName="Helvetica", fontSize=9.5,
        leading=13, textColor=colors.HexColor("#1E293B"),
    )
    bold_s = ParagraphStyle("QBold", parent=body_s, fontName="Helvetica-Bold")

    out: list[tuple[str, bytes]] = []
    for item in samples:
        buf = io.BytesIO()
        doc = SimpleDocTemplate(
            buf, pagesize=A4, leftMargin=18 * mm, rightMargin=18 * mm,
            topMargin=18 * mm, bottomMargin=18 * mm,
        )
        total_val = item["qty"] * item["unit_cost"]

        story = [
            Paragraph(f"{item['supplier'].upper()} — OFFICIAL SUPPLIER QUOTATION", title_s),
            Paragraph("100% Synthetic Commercial Demo Document for GQS Portfolio Evaluation", sub_s),
            HRFlowable(width="100%", thickness=1.5, color=colors.HexColor("#0891B2"), spaceAfter=10),
            Paragraph(f"Quote Number: {item['quote_no']}", bold_s),
            Paragraph(f"RFQ Reference: {item['rfq_ref']}", body_s),
            Paragraph(f"Supplier Name: {item['supplier']}", body_s),
            Paragraph(f"Date Issued: {item['date']}", body_s),
            Paragraph(f"Valid Until: {item['valid_until']}", body_s),
            Paragraph(f"Region: {item['region']}", body_s),
            Paragraph(f"GQS Hub: {item['hub']}", body_s),
            Paragraph(f"End Customer: {item['client']}", body_s),
            Paragraph(f"Delivery Terms: {item['incoterms']}", body_s),
            Spacer(1, 10),
        ]

        tbl_data = [
            ["Part Code", "Equipment Line", "Qty", "Unit Cost (EUR)", "Total Cost (EUR)", "Lead Time"],
            [
                item["part_code"],
                item["equipment"],
                str(item["qty"]),
                f"EUR {item['unit_cost']:,.2f}",
                f"EUR {total_val:,.2f}",
                f"{item['lead_weeks']} Weeks",
            ],
        ]
        tbl = Table(tbl_data, colWidths=[30 * mm, 44 * mm, 14 * mm, 32 * mm, 34 * mm, 20 * mm])
        tbl.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#0F172A")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 8.5),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#CBD5E1")),
            ("BACKGROUND", (0, 1), (-1, 1), colors.HexColor("#F8FAFC")),
            ("PADDING", (0, 0), (-1, -1), 6),
        ]))
        story.append(tbl)
        story.append(Spacer(1, 10))
        story.append(Paragraph(f"Equipment Line: {item['equipment']}", body_s))
        story.append(Paragraph(f"Quantity: {item['qty']}", body_s))
        story.append(Paragraph(f"Unit Cost EUR: {item['unit_cost']:,.2f}", body_s))
        story.append(Paragraph(f"Lead Time Weeks: {item['lead_weeks']}", body_s))
        story.append(Spacer(1, 8))
        story.append(Paragraph(f"<b>Commercial Notes:</b> {item['notes']}", body_s))

        doc.build(story)
        out.append((item["filename"], buf.getvalue()))
        buf.close()

    return out
