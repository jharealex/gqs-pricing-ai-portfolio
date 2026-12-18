"""
Alexander Cardenas — Commercial Supply Chain, Data & AI Enablement Portfolio.

100% Synthetic Commercial Demo built with Python, Streamlit, Plotly, pdfplumber,
openpyxl, ReportLab, and python-pptx to demonstrate:
  - GQS Commercial Pricing, Margin & Turnaround SLA Control Tower
  - Automated Supplier Quote PDF Extraction & Human-in-the-Loop Control Gate
  - AI Use-Case Prioritization & ETO SharePoint Data Governance
  - 1-Click Executive PowerPoint (.pptx) & Audited Excel (.xlsx) Exports
"""
from __future__ import annotations

import datetime as dt
import io

import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from core.governance_roadmap import build_gqs_architecture_html, validate_eto_filename
from core.gqs_charts import (
    build_ai_priority_matrix,
    build_cost_variance_pareto,
    build_excellence_radar,
    build_margin_sla_cockpit,
    build_turnaround_runway,
)
from core.pptx_exporter import generate_gqs_executive_pptx
from core.rfq_engine import (
    build_reconciliation_excel_bytes,
    parse_supplier_quote_pdfs,
    reconcile_quotes_with_sap,
)
from core.synthetic_data import (
    generate_gqs_quotations,
    generate_master_pricing_reference,
    generate_sample_supplier_quote_pdfs,
)


st.set_page_config(
    page_title="Alexander Cardenas · Data & AI Enablement Portfolio",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------------------
# Executive Light Bento CSS
# ------------------------------------------------------------------------------
st.markdown(
    """
    <style>
    .stApp { background: linear-gradient(180deg, #F1F5F9 0%, #F8FAFC 100%); color: #0F172A; }
    .block-container { padding-top: 1.2rem !important; padding-bottom: 2.2rem !important; }
    .hero-card {
        background: radial-gradient(circle at 90% 15%, rgba(94, 174, 235, 0.30) 0%, transparent 45%),
                    linear-gradient(128deg, #0F172A 0%, #1E293B 45%, #155E75 82%, #0891B2 100%);
        border-radius: 18px;
        padding: 22px 28px;
        color: #FFFFFF;
        margin-bottom: 14px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        box-shadow: 0 14px 30px -12px rgba(15, 23, 42, 0.35);
    }
    .hero-eyebrow { font-size: 10.5px; font-weight: 800; letter-spacing: 1.3px; text-transform: uppercase; color: #67E8F9; margin-bottom: 4px; }
    .hero-title { font-size: 24px; font-weight: 800; letter-spacing: -0.4px; color: #FFFFFF; line-height: 1.15; }
    .hero-sub { font-size: 13px; color: #CBD5E1; margin-top: 5px; max-width: 780px; }
    .hero-pill {
        background: rgba(255,255,255,0.12);
        border: 1px solid rgba(255,255,255,0.22);
        color: #F8FAFC;
        border-radius: 999px;
        padding: 5px 12px;
        font-size: 11.5px;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .hero-pill-mint { background: rgba(16,185,129,0.24); border-color: rgba(110,231,183,0.55); color: #ECFDF5; }
    .kpi-tile {
        border-radius: 15px;
        padding: 16px 18px;
        color: #FFFFFF;
        box-shadow: 0 10px 22px -12px rgba(15, 23, 42, 0.38);
        height: 100%;
    }
    .kpi-lbl { font-size: 10.5px; font-weight: 800; letter-spacing: 0.75px; text-transform: uppercase; opacity: 0.88; }
    .kpi-val { font-size: 30px; font-weight: 800; letter-spacing: -0.7px; margin: 5px 0 3px 0; line-height: 1.08; }
    .kpi-sub { font-size: 11.5px; font-weight: 600; opacity: 0.90; }
    .reg-card {
        background: #FFFFFF;
        border: 1px solid #DCE6F2;
        border-top: 4px solid #2F5CA8;
        border-radius: 14px;
        padding: 13px 15px;
        box-shadow: 0 6px 18px -12px rgba(15, 23, 42, 0.22);
        height: 100%;
    }
    .badge-synth {
        background: #ECFEFF;
        color: #0E7490;
        border: 1px solid #A5F3FC;
        border-radius: 999px;
        padding: 4px 11px;
        font-size: 11px;
        font-weight: 800;
        display: inline-block;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


@st.cache_data(show_spinner=False)
def get_base_data():
    df = generate_gqs_quotations(n_rows=360, seed=2026)
    ref_df = generate_master_pricing_reference(df)
    return df, ref_df


@st.cache_data(show_spinner=False)
def get_sample_pdfs():
    return generate_sample_supplier_quote_pdfs()


base_df, ref_pricing_df = get_base_data()

# ------------------------------------------------------------------------------
# Sidebar: Profile + Commercial Filters + What-If Simulator
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ Alexander Cardenas")
    st.caption("Supply Chain Data, Pricing Analytics & AI Enablement · Finland")
    st.markdown(
        '<span class="badge-synth">🛡️ 100% Synthetic Demo Data</span>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown("#### 🔍 Commercial Scope Filters")
    all_regions = sorted(base_df["Region"].unique().tolist())
    sel_regions = st.multiselect("Regions", all_regions, default=all_regions)

    all_equip = sorted(base_df["Equipment_Line"].unique().tolist())
    sel_equip = st.multiselect("Equipment Lines", all_equip, default=all_equip)

    all_q = sorted(base_df["Quarter"].unique().tolist())
    sel_quarters = st.multiselect("Quarters", all_q, default=all_q)

    quote_type_opt = st.radio("Quote Type", ["All", "Repeat Equipment", "ETO Custom"], horizontal=True)

    st.markdown("---")
    st.markdown("#### 🎛️ Commercial What-If Simulator")
    cost_shock_pct = st.slider("Supplier Alloy / Steel Cost Shock (%)", -10, 20, 0, 1)
    ai_tat_reduction = st.slider("AI Quote-Triage Turnaround Cut (%)", 0, 50, 35, 5)
    target_margin_floor = st.slider("Target Gross Margin Benchmark (%)", 22, 35, 29, 1)

    st.markdown("---")
    st.caption(
        "**Contact & Credentials**\n\n"
        "• 15+ Yrs Industrial SCM & Mega-Projects\n"
        "• Dual MSc (SCM & Commercial Logistics)\n"
        "• EITCA AI · Python · SQL · SAP · Power BI\n"
        "• Based in Finland (Full EU/FI Work Rights)"
    )

# Apply Filters & What-If Scenario
fdf = base_df.copy()
if sel_regions:
    fdf = fdf[fdf["Region"].isin(sel_regions)]
if sel_equip:
    fdf = fdf[fdf["Equipment_Line"].isin(sel_equip)]
if sel_quarters:
    fdf = fdf[fdf["Quarter"].isin(sel_quarters)]
if quote_type_opt != "All":
    fdf = fdf[fdf["Quote_Type"] == quote_type_opt]

if cost_shock_pct != 0 and not fdf.empty:
    fdf = fdf.copy()
    fdf["Supplier_Unit_Cost_EUR"] = (fdf["Supplier_Unit_Cost_EUR"] * (1.0 + cost_shock_pct / 100.0)).round(2)
    fdf["Total_Cost_EUR"] = (fdf["Supplier_Unit_Cost_EUR"] * fdf["Qty"]).round(2)
    fdf["Gross_Profit_EUR"] = (fdf["Total_Quote_EUR"] - fdf["Total_Cost_EUR"]).round(2)
    fdf["Gross_Margin_Pct"] = ((fdf["Gross_Profit_EUR"] / fdf["Total_Quote_EUR"]) * 100.0).clip(lower=1.0).round(1)
    fdf["Cost_Variance_Pct"] = (
        (fdf["Supplier_Unit_Cost_EUR"] - fdf["SAP_Ref_Unit_Cost_EUR"]) / fdf["SAP_Ref_Unit_Cost_EUR"] * 100.0
    ).round(1)

filter_label = f"{len(sel_regions)} Region(s) · {len(sel_equip)} Equipment Line(s) · Cost Shock {cost_shock_pct:+d}%"

# ------------------------------------------------------------------------------
# Global Hero Header
# ------------------------------------------------------------------------------
st.markdown(
    """
    <div class="hero-card">
        <div>
            <div class="hero-eyebrow">Interactive Data &amp; AI Enablement Portfolio · Alexander Cardenas</div>
            <div class="hero-title">Global Quotation Support (GQS) · Pricing, Governance &amp; AI Control Tower</div>
            <div class="hero-sub">
                Demonstrating end-to-end commercial data foundation engineering: unstructured PDF quote parsing,
                SAP cost-variance reconciliation with human-in-the-loop controls, ETO SharePoint standards, and executive BI.
            </div>
        </div>
        <div style="display:flex; gap:8px; flex-wrap:wrap;">
            <span class="hero-pill hero-pill-mint">✓ 100% Synthetic Commercial Data</span>
            <span class="hero-pill">Python · SQL · SAP · Power BI · AI</span>
            <span class="hero-pill">Finland · Hybrid Ready</span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

tab_overview, tab_tower, tab_rfq, tab_gov = st.tabs([
    "🏠 Portfolio Overview & Architecture",
    "📊 GQS Pricing & SLA Control Tower",
    "📄 Automated RFQ PDF Parser & Control Gate",
    "🤖 AI Use-Case Matrix & ETO SharePoint Governance",
])

# ==============================================================================
# TAB 1: PORTFOLIO OVERVIEW & ARCHITECTURE
# ==============================================================================
with tab_overview:
    c1, c2, c3, c4 = st.columns(4, gap="small")
    c1.markdown(
        '<div class="kpi-tile" style="background:linear-gradient(135deg,#244893,#3B79B6);">'
        '<div class="kpi-lbl">Industrial SCM Track Record</div>'
        '<div class="kpi-val">15+ Yrs</div>'
        '<div class="kpi-sub">7+ yrs Tier-1 European energy builds</div></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        '<div class="kpi-tile" style="background:linear-gradient(135deg,#047857,#10B981);">'
        '<div class="kpi-lbl">Verified Procurement Impact</div>'
        '<div class="kpi-val">15% Cut</div>'
        '<div class="kpi-sub">Cost reduction via SAP-MMS &amp; negotiation</div></div>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        '<div class="kpi-tile" style="background:linear-gradient(135deg,#532EA3,#7C3AED);">'
        '<div class="kpi-lbl">Master Data &amp; Governance</div>'
        '<div class="kpi-val">100k+</div>'
        '<div class="kpi-sub">Enterprise records audited &amp; standardized</div></div>',
        unsafe_allow_html=True,
    )
    c4.markdown(
        '<div class="kpi-tile" style="background:linear-gradient(135deg,#0E7490,#06B6D4);">'
        '<div class="kpi-lbl">Automation &amp; AI Stack</div>'
        '<div class="kpi-val">End-to-End</div>'
        '<div class="kpi-sub">Python · SQL · Power BI · SharePoint · AI</div></div>',
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    components.html(build_gqs_architecture_html(), height=455, scrolling=False)

    st.markdown("#### 🎯 How This Portfolio Maps to Global Pricing, Proposals & Quotation Support (GQS)")
    m1, m2, m3 = st.columns(3, gap="medium")
    with m1:
        with st.container(border=True):
            st.markdown("**1. Commercial Pricing & SLA Control Tower**")
            st.write(
                "Tracks quoted pipeline, gross margins, turnaround SLAs, win/loss drivers, and 80/20 supplier "
                "cost-variance Pareto—plus a searchable **Historical Repeat-Equipment Pricing Reference** and "
                "a **1-click 4-slide executive PowerPoint export**."
            )
    with m2:
        with st.container(border=True):
            st.markdown("**2. Controlled PDF Quote Automation**")
            st.write(
                "Replaces manual vendor quote entry with a live `pdfplumber` extraction engine reconciled against "
                "SAP baseline costs. Flags cost spikes (`>+8%`) and margin floor breaches (`<24%`) inside a "
                "**Human-in-the-Loop Approval Gate** before exporting an audited Excel workbook."
            )
    with m3:
        with st.container(border=True):
            st.markdown("**3. ETO SharePoint & AI Governance**")
            st.write(
                "Demonstrates structured **ETO SharePoint naming standards** (with a live regex validator), "
                "metadata ownership rules, and a scored **AI Use-Case Prioritization Matrix** balancing commercial "
                "value, implementation effort, data readiness, and control gates."
            )

# ==============================================================================
# TAB 2: GQS PRICING & SLA CONTROL TOWER
# ==============================================================================
with tab_tower:
    if fdf.empty:
        st.warning("No quotations match the selected sidebar filters.")
    else:
        tot_q = len(fdf)
        pipe_m = fdf["Total_Quote_EUR"].sum() / 1e6
        avg_margin = fdf["Gross_Margin_Pct"].mean()
        sla_pct = fdf["SLA_Met"].mean() * 100.0
        avg_tat = fdf["Turnaround_Days"].mean()
        decided = fdf[fdf["Status"].isin(["Won", "Lost - Price", "Lost - Lead Time"])]
        win_rate = (decided["Status"] == "Won").mean() * 100.0 if not decided.empty else 0.0
        data_comp_pct = fdf["Data_Complete"].mean() * 100.0
        cost_acc_pct = (1.0 - fdf["Cost_Exception"].mean()) * 100.0

        # Top Action Bar + 1-Click PPTX Export
        b_l, b_r = st.columns([3.8, 1.3], gap="small")
        with b_l:
            st.caption(
                f"Active Scope: **{filter_label}** · Showing **{tot_q:,}** synthetic quotations "
                f"(Use the sidebar sliders to simulate Supplier Alloy Cost Shocks & AI Turnaround Gains)."
            )
        with b_r:
            pptx_bytes = generate_gqs_executive_pptx(fdf, filter_label=filter_label)
            st.download_button(
                label="📊 Export 4-Slide Executive PPTX",
                data=pptx_bytes,
                file_name=f"GQS_Commercial_Executive_Deck_{dt.date.today().strftime('%Y%m%d')}.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                type="primary",
                use_container_width=True,
            )

        # 4 Executive KPI Cards
        k1, k2, k3, k4 = st.columns(4, gap="small")
        k1.markdown(
            f'<div class="kpi-tile" style="background:linear-gradient(135deg,#244893,#3B79B6);">'
            f'<div class="kpi-lbl">Quoted Commercial Pipeline</div>'
            f'<div class="kpi-val">€{pipe_m:.1f}M</div>'
            f'<div class="kpi-sub">{tot_q:,} RFQs · €{fdf["Gross_Profit_EUR"].sum()/1e6:.1f}M Gross Profit</div></div>',
            unsafe_allow_html=True,
        )
        m_grad = "linear-gradient(135deg,#047857,#10B981)" if avg_margin >= target_margin_floor else "linear-gradient(135deg,#BE123C,#E11D48)"
        k2.markdown(
            f'<div class="kpi-tile" style="background:{m_grad};">'
            f'<div class="kpi-lbl">Avg Gross Margin %</div>'
            f'<div class="kpi-val">{avg_margin:.1f}%</div>'
            f'<div class="kpi-sub">Target: {target_margin_floor}% · Shock: {cost_shock_pct:+d}%</div></div>',
            unsafe_allow_html=True,
        )
        k3.markdown(
            f'<div class="kpi-tile" style="background:linear-gradient(135deg,#0E7490,#06B6D4);">'
            f'<div class="kpi-lbl">On-Time Quote SLA (≤5d)</div>'
            f'<div class="kpi-val">{sla_pct:.1f}%</div>'
            f'<div class="kpi-sub">Avg {avg_tat:.1f}d → AI Sim {avg_tat*(1-ai_tat_reduction/100):.1f}d</div></div>',
            unsafe_allow_html=True,
        )
        k4.markdown(
            f'<div class="kpi-tile" style="background:linear-gradient(135deg,#532EA3,#7C3AED);">'
            f'<div class="kpi-lbl">Win Rate &amp; Data Health</div>'
            f'<div class="kpi-val">{win_rate:.1f}%</div>'
            f'<div class="kpi-sub">Data Completeness: {data_comp_pct:.1f}%</div></div>',
            unsafe_allow_html=True,
        )

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        # Unified Regional Command Cards
        reg_agg = (
            fdf.groupby("Region", as_index=False)
            .agg(
                Quotes=("RFQ_ID", "count"),
                Pipe_M=("Total_Quote_EUR", lambda s: s.sum() / 1e6),
                Margin=("Gross_Margin_Pct", "mean"),
                TAT=("Turnaround_Days", "mean"),
                SLA=("SLA_Met", lambda s: s.mean() * 100.0),
            )
            .sort_values("Pipe_M", ascending=False)
        )
        rc_cols = st.columns(len(reg_agg), gap="small")
        for col, (_, rr) in zip(rc_cols, reg_agg.iterrows()):
            m_ok = rr["Margin"] >= target_margin_floor
            t_col = "#10B981" if m_ok else "#E11D48"
            action_note = (
                "Margin on target — accelerate ETO turnaround"
                if m_ok and rr["TAT"] > 5.0
                else ("Healthy margin & SLA compliance" if m_ok else "Audit supplier cost overruns & reprice")
            )
            col.markdown(
                f'<div class="reg-card" style="border-top-color:{t_col};">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;">'
                f'<b style="font-size:12.5px;color:#0F172A;">{rr["Region"]}</b>'
                f'<span style="font-size:10.5px;font-weight:700;color:#475569;background:#F1F5F9;padding:2px 8px;border-radius:999px;">{int(rr["Quotes"])} RFQs</span></div>'
                f'<div style="font-size:24px;font-weight:800;color:{t_col};margin:4px 0 2px 0;">{rr["Margin"]:.1f}% <span style="font-size:12px;color:#64748B;">Margin</span></div>'
                f'<div style="font-size:11.5px;color:#334155;">Pipeline: <b>€{rr["Pipe_M"]:.1f}M</b> · TAT: <b>{rr["TAT"]:.1f}d</b> ({rr["SLA"]:.0f}% SLA)</div>'
                f'<div style="margin-top:8px;padding-top:6px;border-top:1px dashed #E2E8F0;font-size:10.8px;color:#475569;">⚡ {action_note}</div>'
                f'</div>',
                unsafe_allow_html=True,
            )

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        # Interactive Analytics View Switcher
        view_mode = st.radio(
            "Select Commercial View",
            [
                "📈 Margin & Volume Cockpit",
                "⏱️ AI Turnaround Runway",
                "🔥 80/20 Supplier Cost Overrun Pareto",
                "🔎 Historical Repeat-Equipment Pricing Lookup",
            ],
            horizontal=True,
            label_visibility="collapsed",
        )

        with st.container(border=True):
            if "Cockpit" in view_mode:
                st.plotly_chart(build_margin_sla_cockpit(fdf, target_margin=float(target_margin_floor)), use_container_width=True)
            elif "Runway" in view_mode:
                st.plotly_chart(build_turnaround_runway(fdf, ai_reduction_pct=float(ai_tat_reduction)), use_container_width=True)
            elif "Pareto" in view_mode:
                st.plotly_chart(build_cost_variance_pareto(fdf), use_container_width=True)
            else:
                st.markdown("**Historical Pricing & SAP Cost Reference (Repeat Equipment & Spares)**")
                q_search = st.text_input("Filter by Equipment Line or Supplier", placeholder="e.g. SAG Mill, NordCast, HPGR...")
                view_ref = ref_pricing_df.copy()
                if q_search.strip():
                    mask_s = (
                        view_ref["Equipment_Line"].str.contains(q_search, case=False, na=False)
                        | view_ref["Supplier"].str.contains(q_search, case=False, na=False)
                    )
                    view_ref = view_ref[mask_s]
                st.dataframe(view_ref, use_container_width=True, hide_index=True)

        # Bottom Split: 4-Pillar Commercial Excellence Radar + Action Summary
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        e_l, e_r = st.columns([5.2, 6.8], gap="medium")
        with e_l:
            with st.container(border=True):
                st.markdown("**🎯 4-Pillar GQS Commercial Excellence Radar**")
                pillars = {
                    "Cost Accuracy": round(cost_acc_pct, 1),
                    "On-Time SLA": round(sla_pct, 1),
                    "Win Rate": round(min(100.0, win_rate * 1.8), 1),  # indexed to 100% of 55% win target
                    "Data Completeness": round(data_comp_pct, 1),
                }
                targets = {"Cost Accuracy": 90.0, "On-Time SLA": 85.0, "Win Rate": 80.0, "Data Completeness": 95.0}
                st.plotly_chart(build_excellence_radar(pillars, targets), use_container_width=True)
        with e_r:
            with st.container(border=True):
                st.markdown("**📋 Commercial Data Quality & Exception Ledger (Latest 15 RFQs)**")
                show_cols = [
                    "RFQ_ID", "Region", "Equipment_Line", "Quote_Type", "Supplier",
                    "SAP_Ref_Unit_Cost_EUR", "Supplier_Unit_Cost_EUR", "Cost_Variance_Pct",
                    "Gross_Margin_Pct", "Turnaround_Days", "Status", "SharePoint_File",
                ]
                st.dataframe(fdf[show_cols].tail(15).iloc[::-1], use_container_width=True, hide_index=True, height=340)

# ==============================================================================
# TAB 3: AUTOMATED RFQ PDF PARSER & HUMAN-IN-THE-LOOP CONTROL GATE
# ==============================================================================
with tab_rfq:
    st.markdown("### 📄 Automated Supplier Quote PDF Parser & SAP Cost Control Gate")
    st.caption(
        "Demonstrates how unstructured vendor PDFs are parsed automatically with Python (`pdfplumber`), "
        "reconciled against SAP Costing baselines, and routed through a **Human-in-the-Loop Approval Gate** "
        "before updating ERP/CRM pricing."
    )

    sample_pdfs = get_sample_pdfs()

    with st.container(border=True):
        p_c1, p_c2 = st.columns([2.2, 1.8], gap="medium")
        with p_c1:
            st.markdown("**Option A — 1-Click Live Synthetic Demo (Recommended for Reviewers)**")
            st.write("Runs real `pdfplumber` parsing on 3 generated Grinding Services supplier quote PDFs (2 with cost/margin exceptions, 1 clean auto-approved).")
            if st.button("⚡ Run Live Extraction & SAP Reconciliation on 3 Sample PDFs", type="primary", use_container_width=True):
                parsed = parse_supplier_quote_pdfs(sample_pdfs)
                gate = reconcile_quotes_with_sap(parsed, base_df, cost_alert_pct=8.0, margin_floor_pct=24.0)
                st.session_state["demo_parsed_df"] = parsed
                st.session_state["demo_gate_df"] = gate

            dl_cols = st.columns(3, gap="small")
            for col_d, (fn, fbytes) in zip(dl_cols, sample_pdfs):
                col_d.download_button(
                    label=f"⬇ {fn.split('_')[2]}",
                    data=fbytes,
                    file_name=fn,
                    mime="application/pdf",
                    use_container_width=True,
                )

        with p_c2:
            st.markdown("**Option B — Upload Your Own Sample PDF(s)**")
            up_pdfs = st.file_uploader("Upload Quote PDF(s)", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed")
            if up_pdfs and st.button("🔍 Parse Uploaded PDF(s)", use_container_width=True):
                items = [(f.name, f.getvalue()) for f in up_pdfs]
                parsed = parse_supplier_quote_pdfs(items)
                gate = reconcile_quotes_with_sap(parsed, base_df, cost_alert_pct=8.0, margin_floor_pct=24.0)
                st.session_state["demo_parsed_df"] = parsed
                st.session_state["demo_gate_df"] = gate

    # Auto-load the 3 synthetic sample quotes on first visit so visitors see live output immediately
    if "demo_parsed_df" not in st.session_state:
        st.session_state["demo_parsed_df"] = parse_supplier_quote_pdfs(sample_pdfs)
        st.session_state["demo_gate_df"] = reconcile_quotes_with_sap(
            st.session_state["demo_parsed_df"], base_df, cost_alert_pct=8.0, margin_floor_pct=24.0
        )

    parsed_df = st.session_state["demo_parsed_df"]
    gate_df = st.session_state["demo_gate_df"]

    if not gate_df.empty:
        with st.container(border=True):
            st.markdown("#### 🛡️ Step 1 — Human-in-the-Loop Control Gate (Interactive Approval Table)")
            st.caption(
                "Quotes with **Cost Variance ≥ +8%** or **Projected Margin < 24%** are automatically blocked from SAP sync "
                "until a GQS Pricing Specialist reviews and ticks **Approve?**."
            )
            edited_gate = st.data_editor(
                gate_df,
                column_config={
                    "Approve?": st.column_config.CheckboxColumn("Approve?", default=False),
                    "SAP Baseline (EUR)": st.column_config.NumberColumn(format="€%.0f", disabled=True),
                    "PDF Cost (EUR)": st.column_config.NumberColumn(format="€%.0f", disabled=True),
                    "Target Price (EUR)": st.column_config.NumberColumn(format="€%.0f", disabled=True),
                    "Cost Variance %": st.column_config.NumberColumn(format="%.1f%%", disabled=True),
                    "Proj. Margin %": st.column_config.NumberColumn(format="%.1f%%", disabled=True),
                },
                use_container_width=True,
                hide_index=True,
                key="gqs_gate_editor",
            )
            st.session_state["demo_gate_df"] = edited_gate

            approved_n = int(edited_gate["Approve?"].sum())
            c_m1, c_m2 = st.columns([2.5, 1.5])
            with c_m1:
                st.info(f"✅ **{approved_n} of {len(edited_gate)}** supplier quotes approved for SAP / Salesforce sync. Unchecked exceptions remain held for commercial repricing.")
            with c_m2:
                xl_bytes = build_reconciliation_excel_bytes(parsed_df, edited_gate)
                st.download_button(
                    label="📥 Export Audited Excel (.xlsx)",
                    data=xl_bytes,
                    file_name=f"GQS_Quote_Reconciliation_Audit_{dt.date.today().strftime('%Y%m%d')}.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    type="primary",
                    use_container_width=True,
                )

        with st.expander("🔍 Step 2 — Inspect Raw Extracted PDF Fields (pdfplumber Output)", expanded=False):
            st.dataframe(parsed_df, use_container_width=True, hide_index=True)

# ==============================================================================
# TAB 4: AI USE-CASE PRIORITIZATION & ETO SHAREPOINT GOVERNANCE
# ==============================================================================
with tab_gov:
    st.markdown("### 🤖 AI Use-Case Prioritization & ETO SharePoint Governance Blueprint")

    use_cases = pd.DataFrame([
        {
            "Short_Name": "PDF Quote Parser",
            "Use_Case": "Supplier Quote PDF Extraction & SAP Cost Check",
            "Value_Score": 9.2,
            "Effort_Score": 2.8,
            "Data_Readiness": 9.0,
            "Risk_Level": "Low",
            "Target_Phase": "Phase 1 (Weeks 1–6)",
            "Control_Gate": "Human approval required when cost delta >= +8% or margin < 24%",
        },
        {
            "Short_Name": "Repeat Price Lookup",
            "Use_Case": "Historical Repeat-Equipment Pricing Recommender",
            "Value_Score": 8.8,
            "Effort_Score": 3.5,
            "Data_Readiness": 8.5,
            "Risk_Level": "Low",
            "Target_Phase": "Phase 1 (Weeks 1–8)",
            "Control_Gate": "Displays historical min/median/max bands; specialist sets final offer",
        },
        {
            "Short_Name": "SharePoint Tagger",
            "Use_Case": "ETO SharePoint Naming & Metadata Auto-Validator",
            "Value_Score": 7.8,
            "Effort_Score": 2.2,
            "Data_Readiness": 9.5,
            "Risk_Level": "Low",
            "Target_Phase": "Phase 1 (Weeks 1–4)",
            "Control_Gate": "Automated quarantine folder for non-compliant filenames + digest alert",
        },
        {
            "Short_Name": "Proposal Draft Agent",
            "Use_Case": "LLM Proposal Scope & Technical Terms Drafter",
            "Value_Score": 9.0,
            "Effort_Score": 6.8,
            "Data_Readiness": 6.5,
            "Risk_Level": "Medium",
            "Target_Phase": "Phase 2 (Q2–Q3)",
            "Control_Gate": "Approved clause library RAG only; mandatory Commercial Manager sign-off",
        },
        {
            "Short_Name": "Win-Prob Pricing AI",
            "Use_Case": "Dynamic Margin & Win-Probability Optimizer",
            "Value_Score": 8.4,
            "Effort_Score": 8.2,
            "Data_Readiness": 5.5,
            "Risk_Level": "High",
            "Target_Phase": "Phase 3 (Q4+)",
            "Control_Gate": "Advisory score only after 12+ months of clean Salesforce win/loss history",
        },
    ])

    g1, g2 = st.columns([5.8, 6.2], gap="medium")
    with g1:
        with st.container(border=True):
            st.markdown("**📊 AI Use-Case Prioritization Matrix (Value vs. Effort)**")
            st.caption("Bubble size = Data Readiness (1–10) · Color = Governance Risk (Green = Low, Amber = Med, Red = High)")
            st.plotly_chart(build_ai_priority_matrix(use_cases), use_container_width=True)
    with g2:
        with st.container(border=True):
            st.markdown("**🗂️ Controlled AI Backlog & Governance Controls**")
            st.dataframe(
                use_cases[["Use_Case", "Target_Phase", "Value_Score", "Effort_Score", "Data_Readiness", "Risk_Level", "Control_Gate"]],
                use_container_width=True,
                hide_index=True,
                height=390,
            )

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    # ETO SharePoint Naming Convention Live Validator
    with st.container(border=True):
        st.markdown("#### 📁 ETO SharePoint Data Standards & Live Naming Convention Validator")
        st.caption(
            "Standard format: `[REGION]_[EQUIP_CODE]_[RFQ-YYYY-NNNN]_[R##]_[STATUS].[ext]` — "
            "enables zero-touch Power Query / Power BI ingestion across global GQS hubs."
        )
        v_c1, v_c2 = st.columns([2.5, 2.5], gap="medium")
        with v_c1:
            test_name = st.text_input(
                "Test any ETO SharePoint filename:",
                value="EMEA_SAG_RFQ-2026-0412_R02_APPR.xlsx",
                help="Try breaking it (e.g. 'Quote 412 final v2.xlsx') to see live governance validation.",
            )
            is_valid, msgs, parsed_meta = validate_eto_filename(test_name)
            if is_valid:
                st.success("✅ " + msgs[0])
                st.json(parsed_meta)
            else:
                st.error("❌ Non-Compliant Filename — Blocked from Master BI Ingestion")
                for m in msgs:
                    st.write(f"• {m}")
        with v_c2:
            st.markdown("**Recommended ETO SharePoint Folder & Ownership Taxonomy**")
            st.code(
                "Grinding_Services_GQS_Hub/\n"
                "├── 01_Incoming_RFQs/          # Owner: Regional Sales Ops\n"
                "├── 02_Supplier_Quotes_PDF/    # Owner: Sourcing & Category\n"
                "├── 03_Costing_&_Pricing/      # Owner: GQS Pricing Specialist\n"
                "├── 04_Approved_Proposals/     # Owner: Proposal Manager (Locked)\n"
                "└── 99_Quarantine_Invalid/     # Automated naming/schema rejects",
                language="text",
            )
            st.caption(
                "🔒 **Security & Privacy Pattern:** In production environments, sensitive identifiers are protected "
                "using reversible boundary alias masking (HMAC-SHA256), role-based access control, and local-first execution."
            )
