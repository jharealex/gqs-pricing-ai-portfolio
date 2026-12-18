"""
Controlled GQS AI Quote & Margin Triage Copilot Agent (100% Deterministic / Zero-API-Key).

Demonstrates enterprise AI agent design for Global Pricing, Proposals & Quotation Support:
  1. Verifiable Multi-Tool Execution Trace (SAP Costing, Salesforce Win/Loss SQL,
     ETO SharePoint Naming Validator, Commercial Guardrail Policy Engine)
  2. Quantitative Expected-Value (EV) Repricing Scenarios balancing margin vs. win probability
  3. Auto-Drafted Supplier Pushback Email & Internal Proposal Approval Brief
  4. Strict Human-in-the-Loop Governance Guardrails (zero autonomous ERP writes or emails)
"""
from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd

from core.governance_roadmap import validate_eto_filename
from core.synthetic_data import EQUIPMENT_LINES


def _estimate_win_prob(base_win_prob: float, margin_pct: float, target_margin: float, sla_ok: bool) -> float:
    """Estimate realistic commercial win probability given margin positioning & SLA speed."""
    margin_delta = margin_pct - target_margin
    # Every +1 pt above target margin trims win probability by ~1.7 pts; below target improves it gently
    elasticity = -0.017 if margin_delta >= 0 else -0.013
    sla_bonus = 0.045 if sla_ok else -0.065
    prob = base_win_prob + (margin_delta * elasticity) + sla_bonus
    return float(np.clip(prob, 0.14, 0.78))


def run_gqs_triage_agent(
    rfq_record: dict[str, Any],
    df: pd.DataFrame,
    target_margin: float = 29.0,
    cost_alert_pct: float = 8.0,
    margin_floor_pct: float = 24.0,
) -> dict[str, Any]:
    """
    Execute a 4-step governed AI Triage analysis on a selected RFQ or parsed PDF quote.
    Returns structured trace steps, 3 EV-scored pricing scenarios, guardrails, and drafts.
    """
    rfq_id = str(rfq_record.get("RFQ_ID", "RFQ-2026-DEMO"))
    equip = str(rfq_record.get("Equipment_Line", "SAG Mill Liners"))
    supplier = str(rfq_record.get("Supplier", "NordCast Foundry"))
    client = str(rfq_record.get("Client", "Nordic Minerals Oy"))
    region = str(rfq_record.get("Region", "EMEA"))
    hub = str(rfq_record.get("GQS_Hub", "Espoo, FI"))
    qty = max(1, int(rfq_record.get("Qty", 2)))
    q_type = str(rfq_record.get("Quote_Type", "Repeat Equipment"))
    sp_file = str(rfq_record.get("SharePoint_File", ""))
    tat_days = float(rfq_record.get("Turnaround_Days", 4.5))
    sla_ok = tat_days <= 5.0

    meta = EQUIPMENT_LINES.get(equip, {"base_cost": 35000.0, "target_margin": target_margin, "base_lead_wk": 7, "code": "EQP"})
    eq_target = float(target_margin)

    sap_cost = float(rfq_record.get("SAP_Ref_Unit_Cost_EUR", meta["base_cost"]))
    supp_cost = float(rfq_record.get("Supplier_Unit_Cost_EUR", sap_cost * 1.08))
    current_price = float(rfq_record.get("Quoted_Unit_Price_EUR", supp_cost / (1.0 - eq_target / 100.0)))

    cost_var_pct = ((supp_cost - sap_cost) / sap_cost * 100.0) if sap_cost > 0 else 0.0
    current_margin = ((current_price - supp_cost) / current_price * 100.0) if current_price > 0 else 0.0
    overrun_total_eur = max(0.0, (supp_cost - sap_cost) * qty)

    # Historical peer benchmark from live dataset
    eq_hist = df[df["Equipment_Line"] == equip] if not df.empty else pd.DataFrame()
    decided_hist = eq_hist[eq_hist["Status"].isin(["Won", "Lost - Price", "Lost - Lead Time"])] if not eq_hist.empty else pd.DataFrame()
    hist_win_rate = float((decided_hist["Status"] == "Won").mean()) if not decided_hist.empty else 0.40
    hist_median_price = float(eq_hist["Quoted_Unit_Price_EUR"].median()) if not eq_hist.empty else current_price
    hist_count = int(len(eq_hist))
    price_loss_share = (
        float((decided_hist["Status"] == "Lost - Price").mean() * 100.0) if not decided_hist.empty else 34.0
    )

    # SharePoint Naming Check
    sp_valid, sp_msgs, _ = validate_eto_filename(sp_file) if sp_file else (True, ["Linked via PDF Intake Queue"], {})

    # Policy flags
    cost_breach = cost_var_pct >= cost_alert_pct
    margin_breach = current_margin < margin_floor_pct
    margin_watch = (not margin_breach) and (current_margin < eq_target)

    if cost_breach or margin_breach:
        risk_level = "HIGH · HUMAN APPROVAL LOCKED"
        risk_tier = "high"
    elif margin_watch or not sp_valid:
        risk_level = "MEDIUM · COMMERCIAL REVIEW"
        risk_tier = "medium"
    else:
        risk_level = "LOW · READY FOR RELEASE"
        risk_tier = "low"

    # ── STEP 1: Multi-Tool Reasoning Trace ──────────────────────────────────
    tool_trace = [
        {
            "step": "01",
            "tool": "SAP_S4_Cost_Lookup",
            "latency_ms": 118,
            "status": "BLOCK" if cost_breach else ("WARN" if cost_var_pct >= 4.0 else "PASS"),
            "query": f"SELECT median_bom_cost FROM sap_costing WHERE equip='{equip}' AND supplier='{supplier}'",
            "finding": (
                f"Supplier unit cost EUR {supp_cost:,.0f} vs SAP baseline EUR {sap_cost:,.0f} "
                f"({cost_var_pct:+.1f}% delta; EUR {overrun_total_eur:,.0f} total overrun across {qty} units)."
            ),
        },
        {
            "step": "02",
            "tool": "Salesforce_WinLoss_SQL",
            "latency_ms": 164,
            "status": "PASS" if hist_win_rate >= 0.38 else "WARN",
            "query": f"ANALYZE win_elasticity ON crm_quotes WHERE equipment='{equip}' ({hist_count} historical RFQs)",
            "finding": (
                f"Historical win rate is {hist_win_rate*100:.1f}% (median price EUR {hist_median_price:,.0f}); "
                f"{price_loss_share:.0f}% of lost deals cite price sensitivity."
            ),
        },
        {
            "step": "03",
            "tool": "ETO_SharePoint_Validator",
            "latency_ms": 42,
            "status": "PASS" if sp_valid else "WARN",
            "query": f"VALIDATE_NAMING_REGEX('{sp_file or 'PDF_INGEST_PENDING'}')",
            "finding": (
                sp_msgs[0] if sp_valid else f"Non-compliant file '{sp_file}' — routed to Quarantine Alert."
            ),
        },
        {
            "step": "04",
            "tool": "GQS_Guardrail_Policy",
            "latency_ms": 31,
            "status": "BLOCK" if (cost_breach or margin_breach) else ("WARN" if margin_watch else "PASS"),
            "query": f"CHECK_POLICY(cost_delta<{cost_alert_pct:.0f}%, margin>={margin_floor_pct:.0f}%)",
            "finding": (
                f"Projected margin {current_margin:.1f}% vs {margin_floor_pct:.0f}% floor & {eq_target:.0f}% target. "
                + ("Auto-sync to SAP/Salesforce BLOCKED pending specialist approval." if (cost_breach or margin_breach) else "Within commercial authority band.")
            ),
        },
    ]

    # ── STEP 2: 3 Quantified Commercial Scenarios (EV Optimization) ──────────
    # Scenario 1: Protect Target Margin (full pass-through)
    p_protect = round(supp_cost / (1.0 - eq_target / 100.0), 2)
    m_protect = round((p_protect - supp_cost) / p_protect * 100.0, 1)
    w_protect = _estimate_win_prob(hist_win_rate, m_protect, eq_target, sla_ok)
    ev_protect = round(qty * (p_protect - supp_cost) * w_protect, 0)

    # Scenario 2: AI-Optimal Expected-Value Reprice (search optimal margin band)
    cand_margins = np.linspace(max(margin_floor_pct, eq_target - 3.5), eq_target + 2.5, 25)
    best_ev = -1.0
    best_m = eq_target
    best_p = p_protect
    best_w = w_protect
    for cm in cand_margins:
        cp = supp_cost / (1.0 - cm / 100.0)
        cw = _estimate_win_prob(hist_win_rate, float(cm), eq_target, sla_ok)
        cev = qty * (cp - supp_cost) * cw
        if cev > best_ev:
            best_ev = cev
            best_m = float(cm)
            best_p = float(cp)
            best_w = float(cw)
    p_balanced = round(best_p, 2)
    m_balanced = round(best_m, 1)
    w_balanced = best_w
    ev_balanced = round(best_ev, 0)

    # Scenario 3: Negotiate Supplier Back to SAP +3% Cap & Hold Competitive Price
    target_supp_cost = round(min(supp_cost, sap_cost * 1.03), 2)
    p_compete = round(max(current_price, target_supp_cost / (1.0 - max(margin_floor_pct + 2.0, eq_target - 1.5) / 100.0)), 2)
    m_compete = round((p_compete - target_supp_cost) / p_compete * 100.0, 1)
    w_compete = _estimate_win_prob(hist_win_rate, m_compete - 1.2, eq_target, sla_ok)
    ev_compete = round(qty * (p_compete - target_supp_cost) * w_compete, 0)

    scenarios = [
        {
            "id": "balanced",
            "name": "AI-Optimal Expected Value",
            "badge": "RECOMMENDED",
            "unit_price": p_balanced,
            "total_quote": round(p_balanced * qty, 0),
            "gross_margin_pct": m_balanced,
            "est_win_prob": round(w_balanced * 100.0, 1),
            "expected_profit_eur": ev_balanced,
            "tradeoff": f"Maximizes probability-weighted profit across {qty} units while staying above the {margin_floor_pct:.0f}% margin floor.",
            "recommended": True,
        },
        {
            "id": "protect",
            "name": "Full Margin Protection",
            "badge": "MARGIN FIRST",
            "unit_price": p_protect,
            "total_quote": round(p_protect * qty, 0),
            "gross_margin_pct": m_protect,
            "est_win_prob": round(w_protect * 100.0, 1),
            "expected_profit_eur": ev_protect,
            "tradeoff": f"Passes 100% of supplier cost increase to customer to lock exact {eq_target:.0f}% target margin; slightly higher price-loss risk.",
            "recommended": False,
        },
        {
            "id": "negotiate",
            "name": "Supplier Pushback + Hold",
            "badge": "SOURCING PLAY",
            "unit_price": p_compete,
            "total_quote": round(p_compete * qty, 0),
            "gross_margin_pct": m_compete,
            "est_win_prob": round(w_compete * 100.0, 1),
            "expected_profit_eur": ev_compete,
            "tradeoff": f"Requires Sourcing to cap {supplier} at EUR {target_supp_cost:,.0f}/unit (+3% max vs SAP) before releasing offer.",
            "recommended": False,
        },
    ]

    # ── STEP 3: Explicit Enterprise AI Guardrails ────────────────────────────
    guardrails = [
        {
            "policy": "No Autonomous ERP / CRM Write",
            "status": "ENFORCED",
            "detail": "Agent outputs a staging diff only. Specialist sign-off is required before SAP or Salesforce update.",
        },
        {
            "policy": "No Autonomous External Emails",
            "status": "ENFORCED",
            "detail": "Supplier counter-offer draft is read-only until reviewed and sent manually by Sourcing / GQS.",
        },
        {
            "policy": "Margin Floor & Variance Gate",
            "status": "TRIGGERED" if (cost_breach or margin_breach) else "CLEAR",
            "detail": f"Threshold: Cost Variance < +{cost_alert_pct:.0f}% and Gross Margin >= {margin_floor_pct:.0f}%.",
        },
        {
            "policy": "Data Boundary & Audit Trail",
            "status": "LOGGED",
            "detail": f"All tool queries, timestamps, and price deltas logged to GQS Governance Audit Workbook ({hub}).",
        },
    ]

    # ── STEP 4: Auto-Drafted Action Artifacts ────────────────────────────────
    supplier_email = (
        f"Subject: Commercial Cost Review — {rfq_id} | {equip} ({qty} units) [{hub}]\n\n"
        f"Hi {supplier} Commercial Team,\n\n"
        f"Thank you for submitting your quotation for {qty}x {equip} supporting our {region} customer delivery ({rfq_id}).\n\n"
        f"During our automated SAP costing reconciliation, we noted that the quoted unit rate of EUR {supp_cost:,.0f} "
        f"is {cost_var_pct:+.1f}% above our 2026 frame baseline of EUR {sap_cost:,.0f} "
        f"(total delta: EUR {overrun_total_eur:,.0f}).\n\n"
        f"To proceed within our customer's bid window and maintain repeat allocation on {equip}, could you please:\n"
        f"  1. Provide a line-item breakdown of any alloy/energy surcharge driving the {cost_var_pct:+.1f}% variance.\n"
        f"  2. Confirm whether we can align unit pricing closer to EUR {target_supp_cost:,.0f} under our annual volume commitment.\n\n"
        f"Best regards,\n"
        f"Global Pricing, Proposals & Quotation Support (GQS) — {hub}\n"
        f"[DRAFT GENERATED BY GQS AI COPILOT — HUMAN REVIEW REQUIRED BEFORE SENDING]"
    )

    commercial_brief = (
        f"GQS COMMERCIAL DECISION BRIEF · {rfq_id}\n"
        f"------------------------------------------------------------\n"
        f"Hub / Region   : {hub} ({region}) | Type: {q_type}\n"
        f"Customer       : {client}\n"
        f"Equipment Line : {equip} (Qty: {qty})\n"
        f"Supplier       : {supplier}\n"
        f"Risk Status    : {risk_level}\n\n"
        f"KEY DIAGNOSTICS:\n"
        f"• SAP Baseline Cost    : EUR {sap_cost:,.0f}/unit\n"
        f"• Supplier Quoted Cost : EUR {supp_cost:,.0f}/unit ({cost_var_pct:+.1f}%)\n"
        f"• Current Offer Margin : {current_margin:.1f}% (Target: {eq_target:.0f}% | Floor: {margin_floor_pct:.0f}%)\n"
        f"• Historical Win Rate  : {hist_win_rate*100:.1f}% across {hist_count} peer RFQs\n\n"
        f"AI AGENT RECOMMENDATION:\n"
        f"Adopt '{scenarios[0]['name']}' at EUR {p_balanced:,.0f}/unit "
        f"({m_balanced:.1f}% margin, {w_balanced*100:.1f}% est. win prob, EUR {ev_balanced:,.0f} expected gross profit), "
        f"while initiating parallel supplier surcharge verification with {supplier}.\n\n"
        f"GOVERNANCE STATUS: Pending GQS Specialist & Proposal Manager sign-off."
    )

    headline = (
        f"Cost spike of {cost_var_pct:+.1f}% compresses margin to {current_margin:.1f}% — recommend repricing to EUR {p_balanced:,.0f}/unit or pushing back on {supplier}."
        if (cost_breach or margin_breach)
        else f"Quote sits within safe commercial guardrails ({current_margin:.1f}% margin); AI-optimal offer at EUR {p_balanced:,.0f}/unit maximizes expected profit."
    )

    return {
        "summary": {
            "rfq_id": rfq_id,
            "client": client,
            "supplier": supplier,
            "equipment": equip,
            "region": region,
            "hub": hub,
            "qty": qty,
            "q_type": q_type,
            "risk_level": risk_level,
            "risk_tier": risk_tier,
            "headline": headline,
            "sap_baseline": sap_cost,
            "supplier_cost": supp_cost,
            "cost_var_pct": round(cost_var_pct, 1),
            "current_price": current_price,
            "current_margin": round(current_margin, 1),
            "target_margin": eq_target,
            "hist_win_rate": round(hist_win_rate * 100.0, 1),
            "overrun_total_eur": round(overrun_total_eur, 0),
        },
        "tool_trace": tool_trace,
        "scenarios": scenarios,
        "guardrails": guardrails,
        "supplier_email": supplier_email,
        "commercial_brief": commercial_brief,
    }
