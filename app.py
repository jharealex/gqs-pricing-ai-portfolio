"""
Alexander Cardenas — Commercial Supply Chain, Data & AI Enablement Portfolio.

100% Synthetic Commercial Demo built with Python, Streamlit, Plotly, pdfplumber,
openpyxl, ReportLab, and python-pptx to demonstrate:
  - End-to-End GQS Architecture & Global Hub Data Foundation (Espoo, York, Sorocaba, Vadodara)
  - GQS Commercial Pricing, Margin, Win/Loss & Turnaround SLA Control Tower
  - Automated Supplier Quote PDF Extraction & Human-in-the-Loop Control Gate
  - Controlled GQS AI Quote & Margin Triage Copilot Agent (Live Tool Trace + EV Repricing)
  - AI Use-Case Prioritization, ETO SharePoint Standards & Global Hub Adoption Telemetry
"""
from __future__ import annotations

import datetime as dt

import numpy as np
import pandas as pd
import streamlit as st
import streamlit.components.v1 as components

from core.ai_agent import run_gqs_triage_agent
from core.ui_components import (
    build_command_header_html,
    build_pipeline_status_badge_html,
    style_adoption_heatmap,
    style_ai_backlog_heatmap,
    style_exception_heatmap,
    style_pricing_heatmap,
)
from core.governance_roadmap import build_gqs_architecture_html, validate_eto_filename
from core.gqs_charts import (
    build_adoption_progress_chart,
    build_ai_priority_matrix,
    build_cost_variance_pareto,
    build_excellence_radar,
    build_margin_sla_cockpit,
    build_sparkline_svg,
    build_turnaround_runway,
    build_win_loss_trend,
)
from core.pptx_exporter import generate_gqs_executive_pptx
from core.rfq_engine import (
    build_reconciliation_excel_bytes,
    parse_supplier_quote_pdfs,
    reconcile_quotes_with_sap,
)
from core.synthetic_data import (
    generate_adoption_telemetry,
    generate_gqs_quotations,
    generate_master_pricing_reference,
    generate_sample_supplier_quote_pdfs,
)


st.set_page_config(
    page_title="Alexander Cardenas · GQS Data & AI Enablement Hub",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ------------------------------------------------------------------------------
# Nordic Industrial Precision · Bento 2.0 Design System CSS
# ------------------------------------------------------------------------------
st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@500;700&family=Plus+Jakarta+Sans:wght@400;500;600;700;800&display=swap');

    html, body, [class*="css"], .stApp {
        font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
        color: #0F172A;
    }
    .stApp {
        background: radial-gradient(circle at 12% 0%, rgba(8, 145, 178, 0.045) 0%, transparent 40%),
                    radial-gradient(circle at 88% 4%, rgba(217, 119, 6, 0.035) 0%, transparent 36%),
                    #F8FAFC;
    }
    .block-container {
        padding-top: 2.5rem !important;
        padding-bottom: 2.6rem !important;
        max-width: 1460px;
    }

    /* Cohesive Indigo-Cerulean Sidebar Polish */
    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #F5F7FF 0%, #FFFFFF 34%, #F8FAFC 100%) !important;
        border-right: 1px solid #DCE5F2 !important;
    }
    section[data-testid="stSidebar"] .block-container,
    section[data-testid="stSidebar"] [data-testid="stSidebarUserContent"] {
        padding-top: 1.4rem !important;
        padding-left: 1.15rem !important;
        padding-right: 1.15rem !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div {
        background-color: #FFFFFF !important;
        border: 1px solid #E2E8F0 !important;
        border-radius: 10px !important;
    }
    [data-testid="stSidebar"] [data-baseweb="select"] > div:focus-within {
        border-color: #E11D48 !important;
        box-shadow: 0 0 0 2px rgba(225, 29, 72, 0.14) !important;
    }
    /* Executive Rose-Red Filter Chips (Harmonized with Dashboard #E11D48 Rose Palette) */
    section[data-testid="stSidebar"] span[data-baseweb="tag"],
    [data-testid="stMultiSelect"] span[data-baseweb="tag"] {
        background: #FFE4E6 !important;
        border: 1px solid #FDA4AF !important;
        color: #9F1239 !important;
        border-radius: 8px !important;
        font-weight: 700 !important;
        transition: all 0.15s ease;
    }
    section[data-testid="stSidebar"] span[data-baseweb="tag"] span,
    [data-testid="stMultiSelect"] span[data-baseweb="tag"] span {
        color: #9F1239 !important;
    }
    section[data-testid="stSidebar"] span[data-baseweb="tag"] svg,
    [data-testid="stMultiSelect"] span[data-baseweb="tag"] svg {
        fill: #E11D48 !important;
        color: #E11D48 !important;
    }
    section[data-testid="stSidebar"] span[data-baseweb="tag"]:hover,
    [data-testid="stMultiSelect"] span[data-baseweb="tag"]:hover {
        background: #E11D48 !important;
        border-color: #BE123C !important;
        color: #FFFFFF !important;
    }
    section[data-testid="stSidebar"] span[data-baseweb="tag"]:hover span,
    section[data-testid="stSidebar"] span[data-baseweb="tag"]:hover svg,
    [data-testid="stMultiSelect"] span[data-baseweb="tag"]:hover span,
    [data-testid="stMultiSelect"] span[data-baseweb="tag"]:hover svg {
        color: #FFFFFF !important;
        fill: #FFFFFF !important;
    }
    /* Match Slider Thumb & Radio Accent to Command Header */
    [data-testid="stSlider"] [role="slider"] {
        background-color: #314CA8 !important;
        border: 2px solid #FFFFFF !important;
        box-shadow: 0 2px 8px rgba(49, 76, 168, 0.35) !important;
    }
    [data-testid="stThumbValue"] {
        color: #314CA8 !important;
        font-weight: 700 !important;
    }

    /* Modern Luminous Segmented Pill Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px !important;
        background: #FFFFFF !important;
        padding: 7px 9px !important;
        border-radius: 15px !important;
        border: 1px solid #DCE5F2 !important;
        box-shadow: 0 4px 14px -8px rgba(49, 76, 168, 0.14) !important;
        margin-bottom: 14px !important;
        flex-wrap: wrap !important;
    }
    .stTabs button[data-baseweb="tab"] {
        height: 40px !important;
        padding: 0 22px !important;
        border-radius: 11px !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        color: #475569 !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        white-space: nowrap !important;
        transition: all 0.18s ease !important;
    }
    .stTabs button[data-baseweb="tab"] p {
        font-weight: 700 !important;
        font-size: 13px !important;
        margin: 0 !important;
    }
    .stTabs button[data-baseweb="tab"]:hover {
        background: #EEF2FF !important;
        color: #314CA8 !important;
        border-color: #C7D2FE !important;
    }
    /* Primary Navigation Active Tab (Indigo -> Royal Blue -> Cerulean Glow) */
    .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(125deg, #4B2A9B 0%, #314CA8 52%, #0891B2 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        border-radius: 11px !important;
        box-shadow: 0 8px 18px -8px rgba(49, 76, 168, 0.58) !important;
    }
    .stTabs button[data-baseweb="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }
    /* Inner Card Tabs (Principal Executive Dashboard -> Luminous Cobalt-Cyan Pill) */
    [data-testid="stVerticalBlockBorderWrapper"] .stTabs [data-baseweb="tab-list"] {
        background: linear-gradient(180deg, #F4F8FF 0%, #F8FAFC 100%) !important;
        border: 1px solid #DBEAFE !important;
        box-shadow: none !important;
        padding: 6px 8px !important;
        margin-bottom: 12px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] .stTabs button[data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 8px 18px -8px rgba(37, 99, 235, 0.55) !important;
    }
    .stTabs [data-baseweb="tab-highlight"],
    .stTabs [data-baseweb="tab-border"] {
        display: none !important;
        height: 0 !important;
        background: transparent !important;
    }

    /* Crisp Bordered Containers */
    [data-testid="stVerticalBlockBorderWrapper"] {
        background: #FFFFFF;
        border: 1px solid #E2E8F0 !important;
        border-radius: 16px !important;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03), 0 8px 24px -16px rgba(15, 23, 42, 0.12);
    }

    /* Primary Action Buttons (Locked to Indigo-Cyan Header Gradient) */
    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"],
    button[data-testid="stBaseButton-primary"] {
        background: linear-gradient(135deg, #314CA8 0%, #0891B2 100%) !important;
        border: 1px solid #314CA8 !important;
        color: #FFFFFF !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        box-shadow: 0 6px 14px -6px rgba(49, 76, 168, 0.42);
        transition: transform 0.15s ease, box-shadow 0.15s ease;
    }
    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover,
    button[data-testid="stBaseButton-primary"]:hover {
        transform: translateY(-1px);
        box-shadow: 0 10px 20px -8px rgba(8, 145, 178, 0.52);
    }
    .stButton > button, .stDownloadButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
    }

    /* Executive Hero Banner */
    .hero-card {
        background:
            radial-gradient(circle at 86% 12%, rgba(6, 182, 212, 0.24) 0%, transparent 42%),
            radial-gradient(circle at 96% 88%, rgba(217, 119, 6, 0.20) 0%, transparent 38%),
            linear-gradient(125deg, #0B1220 0%, #162235 58%, #103244 100%);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 18px;
        padding: 22px 26px;
        color: #FFFFFF;
        margin-bottom: 12px;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 16px;
        box-shadow: 0 14px 32px -16px rgba(15, 23, 42, 0.45);
    }
    .hero-eyebrow {
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 1.35px;
        text-transform: uppercase;
        color: #67E8F9;
        margin-bottom: 5px;
        display: flex;
        align-items: center;
        gap: 8px;
    }
    .hero-dot {
        width: 7px; height: 7px; border-radius: 50%; background: #34D399;
        display: inline-block; box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.25);
    }
    .hero-title {
        font-size: 23px;
        font-weight: 800;
        letter-spacing: -0.45px;
        color: #FFFFFF;
        line-height: 1.18;
    }
    .hero-sub {
        font-size: 13px;
        color: #CBD5E1;
        margin-top: 6px;
        max-width: 790px;
        line-height: 1.45;
    }
    .hero-pill {
        background: rgba(255, 255, 255, 0.09);
        border: 1px solid rgba(255, 255, 255, 0.16);
        color: #F1F5F9;
        border-radius: 999px;
        padding: 5px 12px;
        font-size: 11px;
        font-weight: 700;
        display: inline-flex;
        align-items: center;
        gap: 6px;
    }
    .hero-pill-mint {
        background: rgba(16, 185, 129, 0.18);
        border-color: rgba(110, 231, 183, 0.45);
        color: #ECFDF5;
    }
    .hero-pill-amber {
        background: rgba(245, 158, 11, 0.18);
        border-color: rgba(252, 211, 77, 0.45);
        color: #FEF3C7;
    }

    /* Bento 2.0 Elevated KPI Cards */
    .bento-kpi {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3px solid #0891B2;
        border-radius: 15px;
        padding: 15px 17px 14px 17px;
        box-shadow: 0 1px 2px rgba(15, 23, 42, 0.03), 0 8px 20px -14px rgba(15, 23, 42, 0.14);
        transition: transform 0.18s ease, box-shadow 0.18s ease;
        height: 100%;
    }
    .bento-kpi:hover {
        transform: translateY(-2px);
        box-shadow: 0 12px 26px -14px rgba(15, 23, 42, 0.18);
    }
    .bento-top {
        display: flex;
        justify-content: space-between;
        align-items: center;
        gap: 8px;
        margin-bottom: 8px;
    }
    .bento-lbl {
        font-size: 10.5px;
        font-weight: 800;
        letter-spacing: 0.7px;
        text-transform: uppercase;
        color: #64748B;
    }
    .bento-pill {
        font-size: 10px;
        font-weight: 800;
        padding: 2.5px 8px;
        border-radius: 999px;
        white-space: nowrap;
    }
    .bento-mid {
        display: flex;
        justify-content: space-between;
        align-items: flex-end;
        gap: 10px;
    }
    .bento-val {
        font-family: 'JetBrains Mono', monospace;
        font-variant-numeric: tabular-nums;
        font-size: 27px;
        font-weight: 700;
        letter-spacing: -0.9px;
        color: #0F172A;
        line-height: 1.05;
    }
    .bento-sub {
        font-size: 11.2px;
        font-weight: 500;
        color: #475569;
        margin-top: 7px;
    }

    /* Hub Command & Adoption Cards */
    .hub-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-left: 4px solid #0891B2;
        border-radius: 14px;
        padding: 13px 15px;
        box-shadow: 0 4px 16px -12px rgba(15, 23, 42, 0.16);
        height: 100%;
    }
    .hub-val {
        font-family: 'JetBrains Mono', monospace;
        font-variant-numeric: tabular-nums;
        font-size: 22px;
        font-weight: 700;
        line-height: 1.15;
    }

    /* Data Health Micro Strip */
    .health-chip {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 10px 13px;
        display: flex;
        justify-content: space-between;
        align-items: center;
    }

    /* AI Agent Trace & Scenario Cards */
    .trace-row {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 11px 14px;
        margin-bottom: 8px;
        display: flex;
        gap: 12px;
        align-items: flex-start;
    }
    .trace-step {
        font-family: 'JetBrains Mono', monospace;
        font-size: 11px;
        font-weight: 700;
        color: #475569;
        background: #F1F5F9;
        border-radius: 8px;
        padding: 4px 8px;
        min-width: 34px;
        text-align: center;
    }
    .trace-code {
        font-family: 'JetBrains Mono', monospace;
        font-size: 10.5px;
        color: #0E7490;
        background: #F0F9FF;
        border: 1px solid #BAE6FD;
        border-radius: 6px;
        padding: 2px 7px;
        display: inline-block;
        margin: 4px 0;
    }
    .scenario-card {
        background: #FFFFFF;
        border: 1.5px solid #E2E8F0;
        border-radius: 15px;
        padding: 15px 16px;
        height: 100%;
    }
    .scenario-rec {
        border-color: #0891B2 !important;
        background: linear-gradient(180deg, #F0FDFA 0%, #FFFFFF 45%) !important;
        box-shadow: 0 10px 26px -14px rgba(8, 145, 178, 0.35);
    }
    .guard-banner {
        background: #FFFBEB;
        border: 1px solid #FCD34D;
        border-left: 4px solid #D97706;
        border-radius: 12px;
        padding: 11px 15px;
        font-size: 12px;
        color: #78350F;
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
    .roadmap-card {
        background: #FFFFFF;
        border: 1px solid #E2E8F0;
        border-top: 3.5px solid #0891B2;
        border-radius: 14px;
        padding: 15px 16px;
        height: 100%;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def _render_bento_kpi(
    container,
    label: str,
    value: str,
    sub: str,
    accent: str,
    pill_text: str,
    pill_bg: str,
    pill_fg: str,
    spark_values: list[float] | None = None,
    spark_fill: str = "rgba(8, 145, 178, 0.14)",
):
    spark_html = (
        build_sparkline_svg(spark_values, stroke=accent, fill=spark_fill)
        if spark_values is not None
        else ""
    )
    container.markdown(
        f'<div class="bento-kpi" style="border-top-color:{accent};">'
        f'  <div class="bento-top">'
        f'    <span class="bento-lbl">{label}</span>'
        f'    <span class="bento-pill" style="background:{pill_bg};color:{pill_fg};">{pill_text}</span>'
        f'  </div>'
        f'  <div class="bento-mid">'
        f'    <div class="bento-val">{value}</div>'
        f'    <div>{spark_html}</div>'
        f'  </div>'
        f'  <div class="bento-sub">{sub}</div>'
        f'</div>',
        unsafe_allow_html=True,
    )


def _monthly_trend(df: pd.DataFrame, col: str, agg: str = "mean") -> list[float]:
    if df.empty or "Month_Num" not in df.columns:
        return [1.0, 1.0]
    grp = df.groupby("Month_Num")[col]
    ser = grp.sum() if agg == "sum" else grp.mean()
    vals = ser.sort_index().tolist()
    return vals if len(vals) >= 2 else [vals[0], vals[0]] if vals else [1.0, 1.0]


@st.cache_data(show_spinner=False)
def get_base_data():
    df = generate_gqs_quotations(n_rows=380, seed=2026)
    ref_df = generate_master_pricing_reference(df)
    q_adopt, hub_adopt = generate_adoption_telemetry()
    return df, ref_df, q_adopt, hub_adopt


@st.cache_data(show_spinner=False)
def get_sample_pdfs():
    return generate_sample_supplier_quote_pdfs()


base_df, ref_pricing_df, q_adopt_df, hub_adopt_df = get_base_data()

# ------------------------------------------------------------------------------
# Power BI-Style Filter State & 1-Click Reset Callback
# ------------------------------------------------------------------------------
all_hubs = sorted(base_df["GQS_Hub"].unique().tolist())
all_regions = sorted(base_df["Region"].unique().tolist())
all_equip = sorted(base_df["Equipment_Line"].unique().tolist())
all_q = sorted(base_df["Quarter"].unique().tolist())

_FILTER_DEFAULTS = {
    "flt_hubs": all_hubs,
    "flt_regions": all_regions,
    "flt_equip": all_equip,
    "flt_quarters": all_q,
    "flt_qtype": "All",
    "sim_shock": 0,
    "sim_ai_tat": 35,
    "sim_margin": 29,
}
for _fk, _fv in _FILTER_DEFAULTS.items():
    if _fk not in st.session_state:
        st.session_state[_fk] = list(_fv) if isinstance(_fv, list) else _fv


if "xflt_bucket" not in st.session_state:
    st.session_state["xflt_bucket"] = "All"
if "chart_reset_v" not in st.session_state:
    st.session_state["chart_reset_v"] = 0


def _reset_all_filters():
    for _fk, _fv in _FILTER_DEFAULTS.items():
        st.session_state[_fk] = list(_fv) if isinstance(_fv, list) else _fv
    st.session_state["xflt_bucket"] = "All"
    st.session_state["chart_reset_v"] += 1


def _toggle_bucket(bucket_name: str):
    st.session_state["xflt_bucket"] = (
        "All" if st.session_state.get("xflt_bucket") == bucket_name else bucket_name
    )


def _apply_bucket_filter(df_in: pd.DataFrame, bucket: str) -> pd.DataFrame:
    if df_in.empty or bucket == "All":
        return df_in
    return df_in[df_in["Status"] == bucket]


# ------------------------------------------------------------------------------
# Sidebar: Profile + Multi-Hub Filters + Live Commercial What-If Simulator
# ------------------------------------------------------------------------------
with st.sidebar:
    st.markdown("### ⚡ Alexander Cardenas")
    st.caption("Data, Pricing Analytics & AI Enablement · Finland")
    st.markdown(
        '<span class="badge-synth">🛡️ 100% Synthetic Commercial Data</span>',
        unsafe_allow_html=True,
    )
    st.markdown("---")

    st.markdown("#### 🌍 Global GQS Scope Filters")
    sel_hubs = st.multiselect("Global GQS Hubs", all_hubs, key="flt_hubs")
    sel_regions = st.multiselect("Commercial Regions", all_regions, key="flt_regions")
    sel_equip = st.multiselect("Grinding Equipment Lines", all_equip, key="flt_equip")
    sel_quarters = st.multiselect("Quarters", all_q, key="flt_quarters")
    quote_type_opt = st.radio("Quote Type", ["All", "Repeat Equipment", "ETO Custom"], horizontal=True, key="flt_qtype")

    st.markdown("---")
    st.markdown("#### 🎛️ Live What-If Stress Simulator")
    cost_shock_pct = st.slider("Supplier Alloy / Steel Cost Shock (%)", -10, 20, step=1, key="sim_shock")
    ai_tat_reduction = st.slider("AI Quote-Triage Turnaround Cut (%)", 0, 50, step=5, key="sim_ai_tat")
    target_margin_floor = st.slider("Target Gross Margin Benchmark (%)", 22, 35, step=1, key="sim_margin")

    st.markdown("---")
    st.caption(
        "**Candidate Profile**\n\n"
        "• 15+ Yrs Industrial SCM & Mega-Projects\n"
        "• Dual MSc (SCM & Commercial Logistics)\n"
        "• EITCA AI · Python · SQL · SAP · Power BI\n"
        "• Based in Finland · Hybrid Ready (Espoo)"
    )

# Read Live Power BI Visual Cross-Filter Selections
_cv = st.session_state["chart_reset_v"]
xflt_bucket = st.session_state.get("xflt_bucket", "All")

xflt_equip = None
_ck_state = st.session_state.get(f"cockpit_chart_{_cv}")
if isinstance(_ck_state, dict):
    _pts = _ck_state.get("selection", {}).get("points", [])
    if _pts:
        _cd = _pts[0].get("customdata")
        if isinstance(_cd, list) and _cd:
            xflt_equip = str(_cd[0])

xflt_supplier = None
_pr_state = st.session_state.get(f"pareto_chart_{_cv}")
if isinstance(_pr_state, dict):
    _ppts = _pr_state.get("selection", {}).get("points", [])
    if _ppts and _ppts[0].get("x"):
        xflt_supplier = str(_ppts[0]["x"])

active_filter_cnt = sum([
    set(sel_hubs) != set(all_hubs),
    set(sel_regions) != set(all_regions),
    set(sel_equip) != set(all_equip),
    set(sel_quarters) != set(all_q),
    quote_type_opt != "All",
    cost_shock_pct != 0,
    ai_tat_reduction != 35,
    target_margin_floor != 29,
    xflt_bucket != "All",
    xflt_equip is not None,
    xflt_supplier is not None,
])

# Apply Sidebar Filters & Live What-If Recalculation
scope_df = base_df.copy()
if sel_hubs:
    scope_df = scope_df[scope_df["GQS_Hub"].isin(sel_hubs)]
if sel_regions:
    scope_df = scope_df[scope_df["Region"].isin(sel_regions)]
if sel_equip:
    scope_df = scope_df[scope_df["Equipment_Line"].isin(sel_equip)]
if sel_quarters:
    scope_df = scope_df[scope_df["Quarter"].isin(sel_quarters)]
if quote_type_opt != "All":
    scope_df = scope_df[scope_df["Quote_Type"] == quote_type_opt]

if cost_shock_pct != 0 and not scope_df.empty:
    scope_df = scope_df.copy()
    scope_df["Supplier_Unit_Cost_EUR"] = (scope_df["Supplier_Unit_Cost_EUR"] * (1.0 + cost_shock_pct / 100.0)).round(2)
    scope_df["Total_Cost_EUR"] = (scope_df["Supplier_Unit_Cost_EUR"] * scope_df["Qty"]).round(2)
    scope_df["Gross_Profit_EUR"] = (scope_df["Total_Quote_EUR"] - scope_df["Total_Cost_EUR"]).round(2)
    scope_df["Gross_Margin_Pct"] = ((scope_df["Gross_Profit_EUR"] / scope_df["Total_Quote_EUR"]) * 100.0).clip(lower=1.0).round(1)
    scope_df["Margin_Gap_Pct"] = (scope_df["Gross_Margin_Pct"] - float(target_margin_floor)).round(1)
    scope_df["Cost_Variance_Pct"] = (
        (scope_df["Supplier_Unit_Cost_EUR"] - scope_df["SAP_Ref_Unit_Cost_EUR"]) / scope_df["SAP_Ref_Unit_Cost_EUR"] * 100.0
    ).round(1)
    scope_df["Cost_Exception"] = scope_df["Cost_Variance_Pct"].abs() >= 8.0

# Build Power BI-Style Cross-Filtered Views (source visual keeps all items clickable while cross-filtering others!)
badge_df = scope_df.copy()
if xflt_equip:
    badge_df = badge_df[badge_df["Equipment_Line"] == xflt_equip]
if xflt_supplier:
    badge_df = badge_df[badge_df["Supplier"] == xflt_supplier]

cockpit_df = _apply_bucket_filter(scope_df, xflt_bucket)
if xflt_supplier:
    cockpit_df = cockpit_df[cockpit_df["Supplier"] == xflt_supplier]

pareto_df = _apply_bucket_filter(scope_df, xflt_bucket)
if xflt_equip:
    pareto_df = pareto_df[pareto_df["Equipment_Line"] == xflt_equip]

# Primary Cross-Filtered Dataset (Header, KPIs, Heatmap Tables, Win/Loss, Turnaround, PPTX)
fdf = _apply_bucket_filter(badge_df, xflt_bucket)

x_tags = []
if xflt_bucket != "All":
    x_tags.append(f"Status: {xflt_bucket}")
if xflt_equip:
    x_tags.append(f"Equipment: {xflt_equip}")
if xflt_supplier:
    x_tags.append(f"Supplier: {xflt_supplier}")
x_suffix = (" · 🎯 " + " | ".join(x_tags)) if x_tags else ""

filter_label = (
    f"{len(sel_hubs)} Hub(s) · {len(sel_equip)} Equipment Line(s) · "
    f"Shock {cost_shock_pct:+d}% · Target {target_margin_floor}%{x_suffix}"
)

# ------------------------------------------------------------------------------
# Live Dynamic Command Header (Screenshot 4 Style) + Guided Reviewer Tour
# ------------------------------------------------------------------------------
components.html(
    build_command_header_html(
        fdf if not fdf.empty else base_df,
        target_margin=float(target_margin_floor),
        ai_tat_reduction=float(ai_tat_reduction),
        cost_shock_pct=int(cost_shock_pct),
    ),
    height=148,
    scrolling=False,
)

guide_col, reset_col = st.columns([5.6, 1.4], gap="small")
with guide_col:
    with st.expander("🧭 90-Second Executive Tour — How Each Tab Maps to the Data & AI Enablement Role", expanded=False):
        st.markdown(
            """
<style>
.tour-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(175px, 1fr)); gap:10px; padding:4px 0 2px 0; }
.tour-step {
  background:linear-gradient(180deg, var(--tint) 0%, #FFFFFF 45%);
  border:1px solid var(--bd); border-top:3px solid var(--ac);
  border-radius:12px; padding:11px 12px; display:flex; flex-direction:column; gap:6px;
  transition:transform 0.16s ease, box-shadow 0.16s ease;
}
.tour-step:hover { transform:translateY(-2px); box-shadow:0 10px 20px -14px rgba(15,23,42,0.22); }
.tour-top { display:flex; justify-content:space-between; align-items:center; }
.tour-num {
  font-family:'JetBrains Mono', monospace; font-size:10px; font-weight:800;
  color:#FFFFFF; background:var(--ac); padding:2px 7px; border-radius:6px;
}
.tour-tab { font-size:9.5px; font-weight:800; color:var(--ac); letter-spacing:0.4px; }
.tour-title { font-size:12.8px; font-weight:800; color:#0F172A; line-height:1.2; }
.tour-desc { font-size:11.3px; color:#475569; line-height:1.4; }
.tour-desc b { color:#0F172A; }
</style>

<div class="tour-grid">
  <div class="tour-step" style="--ac:#314CA8; --tint:#F5F7FF; --bd:#C7D2FE;">
    <div class="tour-top"><span class="tour-num">01</span><span class="tour-tab">TAB 1 · LINEAGE</span></div>
    <div class="tour-title">Architecture</div>
    <div class="tour-desc">Hover the live <b>SVG pipeline</b> tracing SAP, CRM &amp; PDFs into SharePoint &amp; BI.</div>
  </div>
  <div class="tour-step" style="--ac:#0891B2; --tint:#F0FDFA; --bd:#A5F3FC;">
    <div class="tour-top"><span class="tour-num">02</span><span class="tour-tab">TAB 2 · LIVE BI</span></div>
    <div class="tour-title">Control Tower</div>
    <div class="tour-desc">Click any <b>Bar or Status pill</b> to Power BI cross-filter, test sliders &amp; export <b>PPTX</b>.</div>
  </div>
  <div class="tour-step" style="--ac:#059669; --tint:#ECFDF5; --bd:#A7F3D0;">
    <div class="tour-top"><span class="tour-num">03</span><span class="tour-tab">TAB 3 · PARSER</span></div>
    <div class="tour-title">PDF Control Gate</div>
    <div class="tour-desc">Extract 4 multi-hub PDFs live via <b>pdfplumber</b>, approve exceptions &amp; export <b>Excel</b>.</div>
  </div>
  <div class="tour-step" style="--ac:#D97706; --tint:#FFFBEB; --bd:#FDE68A;">
    <div class="tour-top"><span class="tour-num">04</span><span class="tour-tab">TAB 4 · COPILOT</span></div>
    <div class="tour-title">AI Triage Agent</div>
    <div class="tour-desc">Inspect 4-step <b>tool traces</b>, compare EV pricing &amp; toggle <b>Human Sign-Off</b>.</div>
  </div>
  <div class="tour-step" style="--ac:#6D54CE; --tint:#F5F3FF; --bd:#DDD6FE;">
    <div class="tour-top"><span class="tour-num">05</span><span class="tour-tab">TAB 5 · SCALE</span></div>
    <div class="tour-title">Governance &amp; Adoption</div>
    <div class="tour-desc">Test the <b>SharePoint regex</b> tagger &amp; view 4-Hub adoption + <b>90-Day plan</b>.</div>
  </div>
</div>
""",
            unsafe_allow_html=True,
        )
with reset_col:
    clear_lbl = f"↺ Clear Filters ({active_filter_cnt})" if active_filter_cnt > 0 else "↺ Clear All Filters"
    st.button(
        clear_lbl,
        on_click=_reset_all_filters,
        type="primary" if active_filter_cnt > 0 else "secondary",
        use_container_width=True,
        help="Reset all Global Hubs, Regions, Equipment Lines, Quarters & What-If sliders to default.",
    )

st.markdown(
    """
    <style>
    div[data-baseweb="tab-list"] {
        gap: 8px !important;
        background: #FFFFFF !important;
        padding: 6px 8px !important;
        border-radius: 14px !important;
        border: 1px solid #DCE5F2 !important;
        box-shadow: 0 4px 14px -8px rgba(49, 76, 168, 0.14) !important;
        margin-bottom: 14px !important;
        flex-wrap: wrap !important;
    }
    [data-baseweb="tab"] {
        height: 40px !important;
        padding: 0 22px !important;
        border-radius: 10px !important;
        font-weight: 700 !important;
        font-size: 13px !important;
        color: #475569 !important;
        background: transparent !important;
        border: 1px solid transparent !important;
        white-space: nowrap !important;
        transition: all 0.18s ease !important;
    }
    [data-baseweb="tab"] p {
        font-weight: 700 !important;
        font-size: 13px !important;
        margin: 0 !important;
    }
    [data-baseweb="tab"]:hover {
        background: #EEF2FF !important;
        color: #314CA8 !important;
        border-color: #C7D2FE !important;
    }
    [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(125deg, #4B2A9B 0%, #314CA8 52%, #0891B2 100%) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(255, 255, 255, 0.25) !important;
        border-radius: 10px !important;
        box-shadow: 0 8px 18px -8px rgba(49, 76, 168, 0.58) !important;
    }
    [data-baseweb="tab"][aria-selected="true"] p {
        color: #FFFFFF !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] div[data-baseweb="tab-list"] {
        background: linear-gradient(180deg, #F4F8FF 0%, #F8FAFC 100%) !important;
        border: 1px solid #DBEAFE !important;
        box-shadow: none !important;
        margin-bottom: 12px !important;
    }
    [data-testid="stVerticalBlockBorderWrapper"] [data-baseweb="tab"][aria-selected="true"] {
        background: linear-gradient(135deg, #2563EB 0%, #0891B2 100%) !important;
        color: #FFFFFF !important;
        box-shadow: 0 8px 18px -8px rgba(37, 99, 235, 0.55) !important;
    }
    [data-baseweb="tab-highlight"],
    [data-baseweb="tab-border"] {
        display: none !important;
        height: 0 !important;
        background: transparent !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

tab_overview, tab_tower, tab_rfq, tab_agent, tab_gov = st.tabs([
    "🏠 Overview & Architecture",
    "📊 Pricing, Margin & Win/Loss Tower",
    "📄 PDF Parser & Control Gate",
    "✨ AI Quote Triage Agent",
    "🛡️ Governance, AI Matrix & Adoption",
])

# ==============================================================================
# TAB 1: PORTFOLIO OVERVIEW & ARCHITECTURE
# ==============================================================================
with tab_overview:
    o1, o2, o3, o4 = st.columns(4, gap="small")
    _render_bento_kpi(
        o1, "Industrial SCM Track Record", "15+ Yrs",
        "7+ yrs Tier-1 European industrial & energy builds",
        accent="#2F5CA8", pill_text="MEGA-PROJECTS", pill_bg="#EFF6FF", pill_fg="#1D4ED8",
        spark_values=[4, 6, 8, 11, 13, 15], spark_fill="rgba(47, 92, 168, 0.12)",
    )
    _render_bento_kpi(
        o2, "Verified Procurement Impact", "15% Cut",
        "Cost reduction via SAP-MMS data & vendor negotiation",
        accent="#059669", pill_text="COMMERCIAL ROI", pill_bg="#ECFDF5", pill_fg="#047857",
        spark_values=[100, 96, 92, 89, 86, 85], spark_fill="rgba(5, 150, 105, 0.12)",
    )
    _render_bento_kpi(
        o3, "Master Data Standardized", "100k+",
        "Enterprise ERP/BOM records audited & governed",
        accent="#6D54CE", pill_text="DATA FOUNDATION", pill_bg="#F5F3FF", pill_fg="#5B21B6",
        spark_values=[18, 34, 52, 74, 88, 100], spark_fill="rgba(109, 84, 206, 0.12)",
    )
    _render_bento_kpi(
        o4, "Global Hub Enablement", "4 Hubs",
        "Espoo · York PA · Sorocaba · Vadodara ready",
        accent="#D97706", pill_text="HYBRID · ESPOO", pill_bg="#FFFBEB", pill_fg="#B45309",
        spark_values=[58, 74, 86, 94], spark_fill="rgba(217, 119, 6, 0.12)",
    )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
    components.html(build_gqs_architecture_html(), height=495, scrolling=False)

    st.markdown(
        """
<style>
.cap-head { display:flex; justify-content:space-between; align-items:center; flex-wrap:wrap; gap:8px; margin: 14px 0 12px 0; }
.cap-title { font-size:17px; font-weight:800; color:#0F172A; letter-spacing:-0.3px; }
.cap-sub-pill { font-size:11px; font-weight:700; color:#314CA8; background:#EEF2FF; border:1px solid #C7D2FE; padding:4px 11px; border-radius:999px; }
.cap-grid { display:grid; grid-template-columns:repeat(auto-fit, minmax(250px, 1fr)); gap:14px; align-items:stretch; }
.cap-card {
  background:#FFFFFF; border:1px solid #E2E8F0; border-top:3.5px solid var(--accent);
  border-radius:16px; padding:16px 17px 15px 17px; display:flex; flex-direction:column;
  box-shadow:0 2px 6px rgba(15,23,42,0.03), 0 10px 24px -16px rgba(15,23,42,0.14);
  transition:transform 0.18s ease, box-shadow 0.18s ease, border-color 0.18s ease;
}
.cap-card:hover { transform:translateY(-3px); box-shadow:0 16px 30px -16px rgba(15,23,42,0.22); border-color:var(--accent); }
.cap-top { display:flex; justify-content:space-between; align-items:center; margin-bottom:11px; }
.cap-icon {
  width:38px; height:38px; border-radius:11px; background:var(--tint); border:1px solid var(--bd);
  display:flex; align-items:center; justify-content:center; font-size:18px;
}
.cap-tab {
  font-family:'JetBrains Mono', monospace; font-size:10px; font-weight:700; letter-spacing:0.4px;
  color:var(--accent); background:var(--tint); border:1px solid var(--bd);
  padding:3px 9px; border-radius:999px;
}
.cap-name { font-size:15px; font-weight:800; color:#0F172A; letter-spacing:-0.25px; margin-bottom:3px; }
.cap-kicker { font-size:11.3px; font-weight:600; color:#64748B; margin-bottom:11px; }
.cap-list { list-style:none; padding:0; margin:0 0 14px 0; display:flex; flex-direction:column; gap:7px; }
.cap-list li { font-size:12.2px; color:#334155; line-height:1.42; display:flex; align-items:flex-start; gap:7px; }
.cap-chk { color:var(--accent); font-weight:800; font-size:12px; margin-top:1px; flex-shrink:0; }
.cap-tags { margin-top:auto; padding-top:10px; border-top:1px dashed #E2E8F0; display:flex; flex-wrap:wrap; gap:5px; }
.cap-tag { font-size:10.3px; font-weight:700; color:#475569; background:#F8FAFC; border:1px solid #E2E8F0; padding:2.5px 8px; border-radius:7px; }
</style>

<div class="cap-head">
  <div class="cap-title">🎯 Role-to-Capability Proof Map — Global Pricing, Proposals &amp; Quotation Support</div>
  <span class="cap-sub-pill">Aligned 1:1 with GQS Grinding Services JD</span>
</div>

<div class="cap-grid">
  <div class="cap-card" style="--accent:#314CA8; --tint:#EEF2FF; --bd:#C7D2FE;">
    <div class="cap-top">
      <div class="cap-icon">📊</div>
      <span class="cap-tab">TAB 2 · LIVE BI</span>
    </div>
    <div class="cap-name">Trusted Commercial BI</div>
    <div class="cap-kicker">Pricing · Margins · Turnaround SLA · Win/Loss</div>
    <ul class="cap-list">
      <li><span class="cap-chk">✓</span><span>Synchronized <b>Pipeline &amp; Margin Variance Cockpit</b> reacting live to cost shocks.</span></li>
      <li><span class="cap-chk">✓</span><span>Quarterly <b>Win/Loss &amp; 80/20 Supplier Pareto</b> plus color-coded Heatmap Lookups.</span></li>
      <li><span class="cap-chk">✓</span><span>Dynamic <b>1-click 4-slide Executive PPTX</b> exported straight from live filters.</span></li>
    </ul>
    <div class="cap-tags">
      <span class="cap-tag">Margin Cockpit</span>
      <span class="cap-tag">Heatmap Tables</span>
      <span class="cap-tag">4-Slide PPTX</span>
    </div>
  </div>

  <div class="cap-card" style="--accent:#059669; --tint:#ECFDF5; --bd:#A7F3D0;">
    <div class="cap-top">
      <div class="cap-icon">📄</div>
      <span class="cap-tab">TAB 3 · AUTOMATION</span>
    </div>
    <div class="cap-name">Automated PDF Control Gate</div>
    <div class="cap-kicker">Zero Manual Re-Keying · SAP Baseline Audit</div>
    <ul class="cap-list">
      <li><span class="cap-chk">✓</span><span>Live <b>pdfplumber</b> extraction across multi-hub Grinding Services vendor PDFs.</span></li>
      <li><span class="cap-chk">✓</span><span>Blocks <b>≥+8% cost spikes</b> &amp; <b>&lt;24% margin breaches</b> before ERP/CRM sync.</span></li>
      <li><span class="cap-chk">✓</span><span>Interactive approval table exporting a styled <b>Audited Excel (.xlsx)</b> log.</span></li>
    </ul>
    <div class="cap-tags">
      <span class="cap-tag">pdfplumber</span>
      <span class="cap-tag">SAP Gate</span>
      <span class="cap-tag">Audit Excel</span>
    </div>
  </div>

  <div class="cap-card" style="--accent:#D97706; --tint:#FFFBEB; --bd:#FDE68A;">
    <div class="cap-top">
      <div class="cap-icon">✨</div>
      <span class="cap-tab">TAB 4 · AI AGENT</span>
    </div>
    <div class="cap-name">Governed AI Triage Agent</div>
    <div class="cap-kicker">Auditable Tool Calls · Human-in-the-Loop</div>
    <ul class="cap-list">
      <li><span class="cap-chk">✓</span><span>Executes transparent <b>SAP, Win/Loss &amp; SharePoint</b> diagnostic tool traces.</span></li>
      <li><span class="cap-chk">✓</span><span>Computes 3 <b>Expected-Value repricing scenarios</b> balancing margin vs. win rate.</span></li>
      <li><span class="cap-chk">✓</span><span>Drafts supplier counter-offer emails with <b>zero autonomous ERP writes</b>.</span></li>
    </ul>
    <div class="cap-tags">
      <span class="cap-tag">Tool Trace</span>
      <span class="cap-tag">EV Pricing</span>
      <span class="cap-tag">Guardrails</span>
    </div>
  </div>

  <div class="cap-card" style="--accent:#0891B2; --tint:#ECFEFF; --bd:#A5F3FC;">
    <div class="cap-top">
      <div class="cap-icon">🛡️</div>
      <span class="cap-tab">TAB 5 · ADOPTION</span>
    </div>
    <div class="cap-name">ETO Standards &amp; Hub Adoption</div>
    <div class="cap-kicker">SharePoint Governance · 4-Hub Enablement</div>
    <ul class="cap-list">
      <li><span class="cap-chk">✓</span><span>Live <b>ETO SharePoint naming validator</b> with auto-tagged metadata cards.</span></li>
      <li><span class="cap-chk">✓</span><span>Scored <b>AI Priority Matrix</b> ranking value, effort, risk &amp; data readiness.</span></li>
      <li><span class="cap-chk">✓</span><span>Tracks adoption &amp; <b>420 hrs/mo saved</b> across Espoo, York, Sorocaba &amp; Vadodara.</span></li>
    </ul>
    <div class="cap-tags">
      <span class="cap-tag">SharePoint Std</span>
      <span class="cap-tag">4 Global Hubs</span>
      <span class="cap-tag">90-Day Plan</span>
    </div>
  </div>
</div>
""",
        unsafe_allow_html=True,
    )

# ==============================================================================
# TAB 2: GQS PRICING, MARGIN & WIN/LOSS CONTROL TOWER
# ==============================================================================
with tab_tower:
    if fdf.empty:
        st.info("No quotations match the selected sidebar filters. Widen your Hub, Region, or Quarter selections.")
    else:
        tot_q = len(fdf)
        pipe_m = fdf["Total_Quote_EUR"].sum() / 1e6
        gp_m = fdf["Gross_Profit_EUR"].sum() / 1e6
        avg_margin = fdf["Gross_Margin_Pct"].mean()
        sla_pct = fdf["SLA_Met"].mean() * 100.0
        avg_tat = fdf["Turnaround_Days"].mean()
        ai_tat = max(1.0, avg_tat * (1.0 - ai_tat_reduction / 100.0))
        decided = fdf[fdf["Status"].isin(["Won", "Lost - Price", "Lost - Lead Time"])]
        win_rate = (decided["Status"] == "Won").mean() * 100.0 if not decided.empty else 0.0
        data_comp_pct = fdf["Data_Complete"].mean() * 100.0
        naming_ok_pct = fdf["Naming_Compliant"].mean() * 100.0
        cost_acc_pct = (1.0 - fdf["Cost_Exception"].mean()) * 100.0

        # Sparkline series
        sp_pipe = _monthly_trend(fdf, "Total_Quote_EUR", agg="sum")
        sp_margin = _monthly_trend(fdf, "Gross_Margin_Pct", agg="mean")
        sp_tat = _monthly_trend(fdf, "Turnaround_Days", agg="mean")
        win_q = (
            fdf.assign(_w=(fdf["Status"] == "Won").astype(float))
            .groupby("Month_Num")["_w"].mean().sort_index().tolist()
        )

        # Action Bar + Live Dynamic PPTX Export
        b_l, b_r = st.columns([3.7, 1.35], gap="small")
        with b_l:
            st.caption(
                f"Active Scope: **{filter_label}** · Showing **{tot_q:,}** quotations "
                f"(Adjust sidebar sliders to stress-test Alloy Cost Shocks & AI Turnaround Gains)."
            )
        with b_r:
            pptx_bytes = generate_gqs_executive_pptx(
                fdf,
                filter_label=filter_label,
                target_margin=float(target_margin_floor),
                ai_tat_reduction=float(ai_tat_reduction),
            )
            st.download_button(
                label="📊 Export 4-Slide Executive PPTX",
                data=pptx_bytes,
                file_name=f"GQS_Commercial_Executive_Deck_{dt.date.today().strftime('%Y%m%d')}.pptx",
                mime="application/vnd.openxmlformats-officedocument.presentationml.presentation",
                type="primary",
                use_container_width=True,
            )

        # 4 Bento 2.0 KPI Cards with Inline Sparklines
        k1, k2, k3, k4 = st.columns(4, gap="small")
        _render_bento_kpi(
            k1, "Quoted Pipeline", f"€{pipe_m:.1f}M",
            f"{tot_q:,} RFQs · €{gp_m:.1f}M Est. Gross Profit",
            accent="#2F5CA8", pill_text=f"{len(fdf['GQS_Hub'].unique())} HUBS", pill_bg="#EFF6FF", pill_fg="#1D4ED8",
            spark_values=sp_pipe, spark_fill="rgba(47, 92, 168, 0.12)",
        )
        m_ok = avg_margin >= target_margin_floor
        m_gap = avg_margin - target_margin_floor
        _render_bento_kpi(
            k2, "Avg Gross Margin", f"{avg_margin:.1f}%",
            f"Target: {target_margin_floor}% · Alloy Shock: {cost_shock_pct:+d}%",
            accent="#059669" if m_ok else "#E11D48",
            pill_text=f"{'▲' if m_ok else '▼'} {m_gap:+.1f} pts",
            pill_bg="#ECFDF5" if m_ok else "#FFF1F2",
            pill_fg="#047857" if m_ok else "#BE123C",
            spark_values=sp_margin,
            spark_fill="rgba(5, 150, 105, 0.13)" if m_ok else "rgba(225, 29, 72, 0.13)",
        )
        _render_bento_kpi(
            k3, "On-Time SLA (≤5d)", f"{sla_pct:.1f}%",
            f"Avg {avg_tat:.1f}d → AI Sim {ai_tat:.1f}d (−{ai_tat_reduction}%)",
            accent="#0891B2",
            pill_text=f"⚡ AI {ai_tat:.1f}d", pill_bg="#ECFEFF", pill_fg="#0E7490",
            spark_values=sp_tat, spark_fill="rgba(8, 145, 178, 0.13)",
        )
        _render_bento_kpi(
            k4, "Decided Win Rate", f"{win_rate:.1f}%",
            f"Data Health: {data_comp_pct:.1f}% · Naming: {naming_ok_pct:.1f}%",
            accent="#6D54CE",
            pill_text=f"{int((fdf['Status'] == 'Won').sum())} WON", pill_bg="#F5F3FF", pill_fg="#5B21B6",
            spark_values=win_q if len(win_q) >= 2 else [win_rate, win_rate],
            spark_fill="rgba(109, 84, 206, 0.13)",
        )

        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        # 1. Full-Width Analytics Cockpit (Zero Squeezed Labels)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            v_t1, v_t2, v_t3, v_t4, v_t5 = st.tabs([
                "📊 Executive Dashboard",
                "🏆 Win/Loss Trend",
                "⏱️ AI Turnaround Runway",
                "🔥 Supplier Cost Pareto",
                "🎯 Excellence Radar",
            ])
            with v_t1:
                st.caption("💡 **Power BI Cross-Filter:** Click any Equipment bar or lollipop dot to filter the Header, KPIs, Radial Badge & Heatmaps.")
                st.plotly_chart(
                    build_margin_sla_cockpit(cockpit_df, target_margin=float(target_margin_floor), height=465),
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key=f"cockpit_chart_{_cv}",
                )
            with v_t2:
                st.plotly_chart(build_win_loss_trend(fdf, height=430), use_container_width=True)
            with v_t3:
                st.plotly_chart(
                    build_turnaround_runway(fdf, ai_reduction_pct=float(ai_tat_reduction), height=420),
                    use_container_width=True,
                )
            with v_t4:
                st.caption("💡 **Power BI Cross-Filter:** Click any Supplier bar to filter the entire dashboard to that vendor.")
                st.plotly_chart(
                    build_cost_variance_pareto(pareto_df, height=410),
                    use_container_width=True,
                    on_select="rerun",
                    selection_mode="points",
                    key=f"pareto_chart_{_cv}",
                )
            with v_t5:
                win_index = round(min(100.0, (win_rate / 50.0) * 100.0), 1)
                pillars = {
                    "Cost Accuracy": round(cost_acc_pct, 1),
                    "On-Time SLA": round(sla_pct, 1),
                    "Win Rate Index": win_index,
                    "Data Completeness": round(data_comp_pct, 1),
                }
                targets = {
                    "Cost Accuracy": 90.0,
                    "On-Time SLA": 85.0,
                    "Win Rate Index": 80.0,
                    "Data Completeness": 95.0,
                }
                radar_notes = {
                    "Cost Accuracy": f"Cost Accuracy: {cost_acc_pct:.1f}% within ±8% SAP baseline (Target: 90%)",
                    "On-Time SLA": f"On-Time SLA: {sla_pct:.1f}% quoted within ≤5.0 days (Target: 85%)",
                    "Win Rate Index": f"Actual Win Rate: {win_rate:.1f}% ({win_index:.0f}% of 50% stretch goal)",
                    "Data Completeness": f"Data Completeness: {data_comp_pct:.1f}% clean records (Target: 95%)",
                }
                st.plotly_chart(
                    build_excellence_radar(pillars, targets, notes=radar_notes, height=410),
                    use_container_width=True,
                )

        # 2. Full-Width Interactive Radial Pipeline Status Badge + 6 Clickable Cross-Filter Pills
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        components.html(
            build_pipeline_status_badge_html(badge_df, active_bucket=xflt_bucket, show_bottom_pills=False),
            height=355,
            scrolling=False,
        )
        _b_counts = [
            ("Won", "🟢 Won", int((badge_df["Status"] == "Won").sum())),
            ("Quoted - Open", "🔵 Quoted Open", int((badge_df["Status"] == "Quoted - Open").sum())),
            ("In Review", "🟡 In Review", int((badge_df["Status"] == "In Review").sum())),
            ("Lost - Price", "🔴 Lost — Price", int((badge_df["Status"] == "Lost - Price").sum())),
            ("Lost - Lead Time", "🟠 Lost — Lead", int((badge_df["Status"] == "Lost - Lead Time").sum())),
        ]
        bp_cols = st.columns(6, gap="small")
        for bcol, (b_key, b_lbl, b_n) in zip(bp_cols, _b_counts):
            is_act = (xflt_bucket == b_key)
            bcol.button(
                f"{'✓ ' if is_act else ''}{b_lbl} ({b_n})",
                key=f"bpill_{b_key}",
                on_click=_toggle_bucket,
                args=(b_key,),
                type="primary" if is_act else "secondary",
                use_container_width=True,
                help=f"Cross-filter entire dashboard to {b_key} (click again to clear)",
            )
        # Clean Tabbed Executive Heatmap Tables (Zero Clutter!)
        st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
        with st.container(border=True):
            hm_t1, hm_t2 = st.tabs([
                "🔥 Historical Pricing & SAP Cost Heatmap (Repeat Equipment)",
                "🧼 Data Quality & Cost Exception Heatmap Ledger",
            ])
            with hm_t1:
                q_search = st.text_input(
                    "Search Equipment Line or Supplier",
                    placeholder="e.g. SAG Mill, NordCast, HPGR, Crusher...",
                    label_visibility="collapsed",
                )
                view_ref = ref_pricing_df.copy()
                if xflt_equip:
                    view_ref = view_ref[view_ref["Equipment_Line"] == xflt_equip]
                if xflt_supplier:
                    view_ref = view_ref[view_ref["Supplier"] == xflt_supplier]
                if q_search.strip():
                    mask_s = (
                        view_ref["Equipment_Line"].str.contains(q_search, case=False, na=False)
                        | view_ref["Supplier"].str.contains(q_search, case=False, na=False)
                    )
                    view_ref = view_ref[mask_s]
                st.dataframe(
                    style_pricing_heatmap(view_ref, target_margin=float(target_margin_floor)),
                    use_container_width=True,
                    hide_index=True,
                    height=330,
                )
            with hm_t2:
                n_cost_exc = int(fdf["Cost_Exception"].sum())
                n_margin_exc = int((fdf["Gross_Margin_Pct"] < 24.0).sum())
                n_name_exc = int((~fdf["Naming_Compliant"]).sum())

                triage_filter = st.radio(
                    "Exception Filter",
                    [
                        f"All Recent ({len(fdf)})",
                        f"Cost Spikes ≥8% ({n_cost_exc})",
                        f"Margin <24% ({n_margin_exc})",
                        f"Naming Errors ({n_name_exc})",
                    ],
                    horizontal=True,
                    label_visibility="collapsed",
                )
                ledger_df = fdf.copy()
                if "Cost Spikes" in triage_filter:
                    ledger_df = ledger_df[ledger_df["Cost_Exception"]]
                elif "Margin <24%" in triage_filter:
                    ledger_df = ledger_df[ledger_df["Gross_Margin_Pct"] < 24.0]
                elif "Naming Errors" in triage_filter:
                    ledger_df = ledger_df[~ledger_df["Naming_Compliant"]]

                st.dataframe(
                    style_exception_heatmap(
                        ledger_df.tail(25).iloc[::-1],
                        target_margin=float(target_margin_floor),
                    ),
                    use_container_width=True,
                    hide_index=True,
                    height=320,
                )

        # 4. Dynamic Luminous "Recommended Action" Card Based on Live Filtered Analysis
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

        eq_diag = fdf.groupby("Equipment_Line", as_index=False)["Gross_Margin_Pct"].mean().sort_values("Gross_Margin_Pct")
        worst_eq = str(eq_diag.iloc[0]["Equipment_Line"]) if not eq_diag.empty else "Grinding Spares"
        worst_m = float(eq_diag.iloc[0]["Gross_Margin_Pct"]) if not eq_diag.empty else avg_margin

        tmp_ov = fdf.copy()
        tmp_ov["_ov"] = np.maximum(0.0, (tmp_ov["Supplier_Unit_Cost_EUR"] - tmp_ov["SAP_Ref_Unit_Cost_EUR"]) * tmp_ov["Qty"]) / 1e3
        sup_diag = tmp_ov.groupby("Supplier")["_ov"].sum().sort_values(ascending=False)
        top_sup = str(sup_diag.index[0]) if not sup_diag.empty else "Key Foundry Vendor"
        top_sup_k = float(sup_diag.iloc[0]) if not sup_diag.empty else 0.0

        margin_gap_pts = max(0.0, float(target_margin_floor) - avg_margin)
        est_recovery_eur = round(
            max(25000.0, (top_sup_k * 1000.0 * 0.55) + (margin_gap_pts / 100.0) * float(fdf["Total_Quote_EUR"].sum()) * 0.45),
            -3,
        )
        proj_margin_after = round(min(36.0, max(avg_margin + 1.4, float(target_margin_floor) + 0.5)), 1)

        if avg_margin < target_margin_floor:
            rec_headline = f"Reprice {worst_eq} ({worst_m:.1f}% margin) & audit {top_sup} (€{top_sup_k:,.0f}k SAP overrun)"
            rec_sub = (
                f"Closes the {margin_gap_pts:.1f}-pt margin gap → projected {proj_margin_after:.1f}% portfolio margin "
                f"and +€{est_recovery_eur:,.0f} gross profit uplift across active scope."
            )
        elif sla_pct < 85.0:
            rec_headline = f"Deploy AI PDF Quote Triage on {worst_eq} to accelerate On-Time SLA above 90%"
            rec_sub = (
                f"Cuts average turnaround from {avg_tat:.1f}d → {ai_tat:.1f}d (−{ai_tat_reduction}%) "
                f"while protecting {avg_margin:.1f}% gross margin across active hubs."
            )
        else:
            rec_headline = f"Scale repeat-equipment frame pricing on {worst_eq} & lock 2026 rates with {top_sup}"
            rec_sub = (
                f"Preserves {avg_margin:.1f}% margin above your {target_margin_floor}% target "
                f"and unlocks +€{est_recovery_eur:,.0f} incremental commercial value."
            )

        if "exec_action_applied" not in st.session_state:
            st.session_state["exec_action_applied"] = False

        act_l, act_r = st.columns([3.3, 1.35], gap="medium")
        with act_l:
            st.markdown(
                f"""
<div style="
  background: radial-gradient(circle at 14% 12%, rgba(125, 211, 252, 0.52) 0%, transparent 46%),
              radial-gradient(circle at 90% 85%, rgba(99, 102, 241, 0.45) 0%, transparent 45%),
              linear-gradient(128deg, #38BDF8 0%, #2563EB 54%, #1D4ED8 100%);
  border: 1.5px solid rgba(255, 255, 255, 0.45);
  border-radius: 20px;
  padding: 20px 24px;
  color: #FFFFFF;
  box-shadow: 0 18px 36px -14px rgba(37, 99, 235, 0.50), inset 0 1px 1px rgba(255, 255, 255, 0.55);
">
<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;padding-bottom:12px;border-bottom:1px solid rgba(255,255,255,0.24);">
<div style="display:flex;align-items:center;gap:10px;">
<svg width="26" height="26" viewBox="0 0 24 24" fill="none" stroke="#FFFFFF" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">
<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1.5" fill="#FFFFFF"/>
<path d="M18.5 5.5L13 11"/><path d="M16 4h3.5v3.5"/>
</svg>
<span style="font-size:16px;font-weight:800;letter-spacing:-0.2px;">Recommended Action</span>
</div>
<span style="font-size:10px;font-weight:800;letter-spacing:0.7px;background:rgba(255,255,255,0.18);border:1px solid rgba(255,255,255,0.34);padding:3.5px 11px;border-radius:999px;">LIVE ANALYSIS · {tot_q:,} RFQS</span>
</div>
<div style="font-size:18.5px;font-weight:800;line-height:1.3;margin-top:14px;letter-spacing:-0.3px;">{rec_headline}</div>
<div style="font-size:13px;color:rgba(241,245,249,0.92);margin-top:7px;line-height:1.45;">{rec_sub}</div>
</div>
""",
                unsafe_allow_html=True,
            )

        with act_r:
            st.markdown(
                f"""
<div style="background:#FFFFFF;border:1px solid #DBEAFE;border-top:3.5px solid #2563EB;border-radius:18px;padding:15px 16px 10px 16px;box-shadow:0 10px 24px -14px rgba(37,99,235,0.22);margin-bottom:8px;">
<div style="font-size:10px;font-weight:800;letter-spacing:0.7px;color:#2563EB;text-transform:uppercase;">PROJECTED COMMERCIAL UPLIFT</div>
<div style="font-family:'JetBrains Mono',monospace;font-size:24px;font-weight:700;color:#0F172A;margin:4px 0 2px 0;">+€{est_recovery_eur:,.0f}</div>
<div style="font-size:11.5px;color:#475569;">Margin: <b>{avg_margin:.1f}% → {proj_margin_after:.1f}%</b> · Human Gate Active</div>
</div>
""",
                unsafe_allow_html=True,
            )
            exec_btn_lbl = "✅ Executed & Staged (Reset)" if st.session_state["exec_action_applied"] else "Apply & Execute  →"
            if st.button(exec_btn_lbl, key="btn_apply_execute", type="primary", use_container_width=True):
                st.session_state["exec_action_applied"] = not st.session_state["exec_action_applied"]
                st.rerun()

        if st.session_state["exec_action_applied"]:
            action_plan_txt = (
                f"GQS EXECUTIVE ACTION PLAN — STAGED FOR HUMAN APPROVAL\n"
                f"Generated : {dt.date.today().strftime('%Y-%m-%d')}\n"
                f"Scope     : {filter_label}\n"
                f"------------------------------------------------------------\n"
                f"RECOMMENDED ACTION:\n{rec_headline}\n\n"
                f"BUSINESS IMPACT:\n{rec_sub}\n\n"
                f"NEXT STEPS (GOVERNED WORKFLOW):\n"
                f"1. Route {worst_eq} quotes below {target_margin_floor}% margin to GQS Pricing Specialist.\n"
                f"2. Trigger Sourcing cost-variance audit with {top_sup} (€{top_sup_k:,.0f}k SAP overrun).\n"
                f"3. Sync approved repriced offers to SAP/Salesforce after Proposal Manager sign-off.\n"
            )
            st.success(
                f"🚀 **Action Staged for GQS Approval:** `{rec_headline}` — Projected Margin **{avg_margin:.1f}% → {proj_margin_after:.1f}%** "
                f"(+€{est_recovery_eur:,.0f}). Zero autonomous ERP writes until specialist sign-off."
            )
            st.download_button(
                label="📥 Download Staged Executive Action Plan (.txt)",
                data=action_plan_txt.encode("utf-8"),
                file_name=f"GQS_Executive_Action_Plan_{dt.date.today().strftime('%Y%m%d')}.txt",
                mime="text/plain",
            )

# ==============================================================================
# TAB 3: AUTOMATED RFQ PDF PARSER & HUMAN-IN-THE-LOOP CONTROL GATE
# ==============================================================================
with tab_rfq:
    st.markdown("### 📄 Automated Supplier Quote PDF Parser & SAP Cost Control Gate")
    st.caption(
        "Parses multi-hub vendor PDF quotations (`Espoo`, `York PA`, `Sorocaba`, `Vadodara`) with `pdfplumber`, "
        "reconciles against SAP Costing baselines, and routes exceptions through a **Human-in-the-Loop Approval Gate**."
    )

    sample_pdfs = get_sample_pdfs()

    if "gate_editor_v" not in st.session_state:
        st.session_state["gate_editor_v"] = 0

    with st.container(border=True):
        p_c1, p_c2 = st.columns([2.35, 1.65], gap="medium")
        with p_c1:
            st.markdown("**Option A — 1-Click Live Multi-Hub Synthetic Demo (4 Sample PDFs)**")
            st.write(
                "Runs live `pdfplumber` extraction on 4 generated Grinding Services PDFs across "
                "**Espoo, York PA, Sorocaba & Vadodara** (3 flagged exceptions, 1 clean auto-validated)."
            )
            if st.button("⚡ Run Live Extraction & SAP Reconciliation on 4 Sample PDFs", type="primary", use_container_width=True):
                parsed = parse_supplier_quote_pdfs(sample_pdfs)
                gate = reconcile_quotes_with_sap(parsed, base_df, cost_alert_pct=8.0, margin_floor_pct=24.0)
                st.session_state["demo_parsed_df"] = parsed
                st.session_state["demo_gate_base_df"] = gate
                st.session_state["gate_editor_v"] += 1

            dl_cols = st.columns(len(sample_pdfs), gap="small")
            for col_d, (fn, fbytes) in zip(dl_cols, sample_pdfs):
                short_lbl = fn.split("_")[2] if len(fn.split("_")) > 2 else fn[:14]
                col_d.download_button(
                    label=f"⬇ {short_lbl}",
                    data=fbytes,
                    file_name=fn,
                    mime="application/pdf",
                    use_container_width=True,
                )

        with p_c2:
            st.markdown("**Option B — Upload Your Own Sample PDF(s)**")
            up_pdfs = st.file_uploader(
                "Upload Quote PDF(s)", type=["pdf"], accept_multiple_files=True, label_visibility="collapsed"
            )
            if up_pdfs and st.button("🔍 Parse Uploaded PDF(s)", use_container_width=True):
                items = [(f.name, f.getvalue()) for f in up_pdfs]
                parsed = parse_supplier_quote_pdfs(items)
                gate = reconcile_quotes_with_sap(parsed, base_df, cost_alert_pct=8.0, margin_floor_pct=24.0)
                st.session_state["demo_parsed_df"] = parsed
                st.session_state["demo_gate_base_df"] = gate
                st.session_state["gate_editor_v"] += 1

    # Auto-initialize so reviewers see live parsed results immediately
    if "demo_parsed_df" not in st.session_state:
        st.session_state["demo_parsed_df"] = parse_supplier_quote_pdfs(sample_pdfs)
        st.session_state["demo_gate_base_df"] = reconcile_quotes_with_sap(
            st.session_state["demo_parsed_df"], base_df, cost_alert_pct=8.0, margin_floor_pct=24.0
        )

    parsed_df = st.session_state["demo_parsed_df"]
    gate_base_df = st.session_state["demo_gate_base_df"]

    if not gate_base_df.empty:
        with st.container(border=True):
            st.markdown("#### 🛡️ Step 1 — Human-in-the-Loop Control Gate (Interactive Approval Table)")
            st.caption(
                "Quotes with **Cost Variance ≥ +8%** or **Projected Margin < 24%** are blocked from SAP/CRM sync "
                "until a GQS Specialist reviews and checks **Approve?** (or opens Tab 4 to run the AI Repricing Copilot)."
            )
            edited_gate = st.data_editor(
                gate_base_df,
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
                key=f"gqs_gate_editor_{st.session_state['gate_editor_v']}",
            )
            st.session_state["demo_gate_latest_df"] = edited_gate

            approved_n = int(edited_gate["Approve?"].sum())
            held_n = len(edited_gate) - approved_n
            c_m1, c_m2 = st.columns([2.5, 1.5])
            with c_m1:
                st.info(
                    f"✅ **{approved_n} of {len(edited_gate)}** supplier quotes approved for SAP/Salesforce sync · "
                    f"🔒 **{held_n}** held for commercial repricing or supplier negotiation."
                )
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
# TAB 4: LIVE CONTROLLED GQS AI QUOTE & MARGIN TRIAGE AGENT
# ==============================================================================
with tab_agent:
    st.markdown("### ✨ Controlled GQS AI Quote & Margin Triage Copilot Agent")
    st.caption(
        "Demonstrates enterprise-ready AI agent architecture with verifiable tool traces, quantitative "
        "Expected-Value (EV) repricing optimization, and strict **Human-in-the-Loop Governance Guardrails** "
        "(100% deterministic · zero external API keys required)."
    )

    with st.container(border=True):
        a_src, a_sel = st.columns([1.4, 2.6], gap="medium")
        with a_src:
            agent_source = st.radio(
                "Select Quote Input Queue",
                ["Parsed Supplier PDFs (Tab 3)", "Live Pipeline Exceptions (Tab 2)"],
                horizontal=False,
            )

        selected_record: dict = {}
        with a_sel:
            if "PDFs" in agent_source and not parsed_df.empty:
                gate_ref = st.session_state.get("demo_gate_latest_df", gate_base_df)
                pdf_options = []
                for idx_p, r_p in parsed_df.iterrows():
                    g_row = gate_ref.iloc[idx_p] if idx_p < len(gate_ref) else {}
                    v_pct = float(g_row.get("Cost Variance %", 0.0)) if len(g_row) else 0.0
                    flag_ico = "🔴" if "REVIEW" in str(g_row.get("Control Gate", "")) else "🟢"
                    lbl = (
                        f"{flag_ico} {r_p['Quote No']} · {r_p['GQS Hub']} · {r_p['Equipment Line']} "
                        f"({r_p['Supplier']} | Cost {v_pct:+.1f}%)"
                    )
                    pdf_options.append((lbl, idx_p))

                chosen_lbl = st.selectbox(
                    "Choose a Supplier Quote PDF to Triage",
                    [x[0] for x in pdf_options],
                    index=0,
                )
                chosen_idx = dict(pdf_options)[chosen_lbl]
                pr = parsed_df.iloc[chosen_idx]
                gr = gate_ref.iloc[chosen_idx] if chosen_idx < len(gate_ref) else {}
                proj_m = float(gr.get("Proj. Margin %", 25.0)) if len(gr) else 25.0
                supp_u = float(pr["Quoted Unit Cost (EUR)"])
                implied_price = supp_u / max(0.10, (1.0 - proj_m / 100.0))
                selected_record = {
                    "RFQ_ID": str(pr["RFQ Reference"]),
                    "Equipment_Line": str(pr["Equipment Line"]),
                    "Supplier": str(pr["Supplier"]),
                    "Client": str(pr["End Customer"]),
                    "Region": str(pr["Region"]),
                    "GQS_Hub": str(pr.get("GQS Hub", "Espoo, FI")),
                    "Qty": int(pr["Qty"]),
                    "Quote_Type": "ETO Custom" if "HPGR" in str(pr["Equipment Line"]) else "Repeat Equipment",
                    "SAP_Ref_Unit_Cost_EUR": float(gr.get("SAP Baseline (EUR)", supp_u)) if len(gr) else supp_u,
                    "Supplier_Unit_Cost_EUR": supp_u,
                    "Quoted_Unit_Price_EUR": round(implied_price, 2),
                    "Turnaround_Days": 5.4 if "REVIEW" in str(gr.get("Control Gate", "")) else 3.2,
                    "SharePoint_File": str(pr["File Name"]),
                }
            else:
                pool = fdf if not fdf.empty else base_df
                ranked = pool.sort_values(["Cost_Exception", "Cost_Variance_Pct"], ascending=[False, False]).head(25)
                rfq_options = []
                for _, r_f in ranked.iterrows():
                    flag_ico = "🔴" if (r_f["Cost_Exception"] or r_f["Gross_Margin_Pct"] < 24.0) else "🟢"
                    lbl = (
                        f"{flag_ico} {r_f['RFQ_ID']} · {r_f['GQS_Hub']} · {r_f['Equipment_Line']} "
                        f"({r_f['Supplier']} | Margin {r_f['Gross_Margin_Pct']:.1f}% | Var {r_f['Cost_Variance_Pct']:+.1f}%)"
                    )
                    rfq_options.append((lbl, r_f.to_dict()))
                chosen_lbl = st.selectbox(
                    "Choose a Live Pipeline RFQ (Sorted by Risk)",
                    [x[0] for x in rfq_options],
                    index=0,
                )
                selected_record = dict(rfq_options)[chosen_lbl]

    # Run Controlled AI Agent
    agent_out = run_gqs_triage_agent(
        selected_record,
        df=fdf if not fdf.empty else base_df,
        target_margin=float(target_margin_floor),
        cost_alert_pct=8.0,
        margin_floor_pct=24.0,
    )
    sm = agent_out["summary"]

    # ── ZONE 0: EXECUTIVE AGENT VERDICT HERO STRIP ────────────────────────────
    tier_styles = {
        "high": ("linear-gradient(110deg,#FFF1F2 0%,#FFFFFF 65%)", "#FECDD3", "#BE123C", "#FFE4E6"),
        "medium": ("linear-gradient(110deg,#FFFBEB 0%,#FFFFFF 65%)", "#FDE68A", "#B45309", "#FEF3C7"),
        "low": ("linear-gradient(110deg,#ECFDF5 0%,#FFFFFF 65%)", "#A7F3D0", "#047857", "#D1FAE5"),
    }
    t_bg, t_bd, t_fg, t_pill = tier_styles[sm["risk_tier"]]
    tot_ms = sum(int(s["latency_ms"]) for s in agent_out["tool_trace"])
    st.markdown(
        f"""
<div style="background:{t_bg};border:1px solid {t_bd};border-left:5px solid {t_fg};border-radius:16px;padding:16px 20px;margin:10px 0 14px 0;box-shadow:0 8px 22px -16px rgba(15,23,42,0.16);">
<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:10px;">
<span style="font-size:10.5px;font-weight:800;letter-spacing:0.9px;color:{t_fg};background:{t_pill};padding:4px 10px;border-radius:999px;">🤖 AI TRIAGE VERDICT · {sm["risk_level"]}</span>
<div style="display:flex;gap:8px;flex-wrap:wrap;align-items:center;">
<span style="font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;color:#1E293B;background:#F8FAFC;border:1px solid #E2E8F0;padding:3px 10px;border-radius:999px;">{sm["rfq_id"]} · {sm["hub"]}</span>
<span style="font-family:'JetBrains Mono',monospace;font-size:11px;font-weight:700;color:#0E7490;background:#ECFEFF;border:1px solid #A5F3FC;padding:3px 10px;border-radius:999px;">⚡ 4 Tools · {tot_ms}ms</span>
</div>
</div>
<div style="font-size:16px;font-weight:800;color:#0F172A;margin-top:9px;letter-spacing:-0.25px;">{sm["headline"]}</div>
<div style="display:flex;gap:18px;flex-wrap:wrap;margin-top:8px;font-size:12px;color:#475569;">
<span>SAP Baseline: <b style="color:#0F172A;font-family:'JetBrains Mono',monospace;">€{sm["sap_baseline"]:,.0f}</b></span>
<span>Supplier Quote: <b style="color:{t_fg};font-family:'JetBrains Mono',monospace;">€{sm["supplier_cost"]:,.0f} ({sm["cost_var_pct"]:+.1f}%)</b></span>
<span>Current Margin: <b style="color:{t_fg};font-family:'JetBrains Mono',monospace;">{sm["current_margin"]:.1f}%</b></span>
<span>Peer Win Rate: <b style="color:#0F172A;font-family:'JetBrains Mono',monospace;">{sm["hist_win_rate"]:.1f}%</b></span>
<span>Qty: <b style="color:#0F172A;">{sm["qty"]} × {sm["equipment"]}</b></span>
</div>
</div>
""",
        unsafe_allow_html=True,
    )

    # ── ZONE 1 (FULL WIDTH): HORIZONTAL 4-STEP AGENT EXECUTION PIPELINE ──────
    st_meta = {
        "PASS": ("#10B981", "#ECFDF5", "#047857", "#A7F3D0"),
        "WARN": ("#F59E0B", "#FFFBEB", "#B45309", "#FDE68A"),
        "BLOCK": ("#E11D48", "#FFF1F2", "#BE123C", "#FECDD3"),
    }
    step_kpis = [
        (f"{sm['cost_var_pct']:+.1f}% vs SAP", "SAP S/4 Costing Check"),
        (f"{sm['hist_win_rate']:.1f}% Win Rate", "Salesforce Elasticity"),
        ("Compliant" if agent_out["tool_trace"][2]["status"] == "PASS" else "Auto-Rename Flag", "SharePoint Governance"),
        (f"{sm['current_margin']:.1f}% Margin", "Commercial Authority Gate"),
    ]
    pipe_cards = []
    for idx_s, (step, (kpi_big, nice_title)) in enumerate(zip(agent_out["tool_trace"], step_kpis)):
        ac, sbg, sfg, sbd = st_meta.get(step["status"], ("#64748B", "#F1F5F9", "#334155", "#CBD5E1"))
        pipe_cards.append(
            f'<div style="background:#FFFFFF;border:1px solid #E2E8F0;border-top:3.5px solid {ac};'
            f'border-radius:14px;padding:13px 15px;display:flex;flex-direction:column;'
            f'box-shadow:0 4px 16px -12px rgba(15,23,42,0.14);">'
            f'<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:8px;">'
            f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:10px;font-weight:700;color:#475569;background:#F1F5F9;padding:2.5px 7px;border-radius:7px;">STEP {step["step"]} · {step["latency_ms"]}ms</span>'
            f'<span style="font-size:9.8px;font-weight:800;padding:2.5px 8px;border-radius:999px;background:{sbg};color:{sfg};border:1px solid {sbd};">{step["status"]}</span>'
            f'</div>'
            f'<div style="font-size:11.2px;font-weight:700;color:#64748B;">{nice_title}</div>'
            f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:17px;font-weight:700;color:#0F172A;margin:3px 0 6px 0;">{kpi_big}</div>'
            f'<div style="font-size:11.6px;color:#475569;line-height:1.42;">{step["finding"]}</div>'
            f'</div>'
        )

    st.markdown(
        f"""
<div style="display:flex;justify-content:space-between;align-items:center;margin:2px 0 8px 0;">
<span style="font-size:13.5px;font-weight:800;color:#0F172A;">🔎 Auditable 4-Stage Agent Execution Pipeline</span>
<span style="font-size:11px;color:#64748B;font-weight:600;">Zero hallucination · Deterministic ERP, CRM &amp; SharePoint tool checks</span>
</div>
<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(240px, 1fr));gap:12px;margin-bottom:8px;">
{''.join(pipe_cards)}
</div>
""",
        unsafe_allow_html=True,
    )

    with st.expander("</> Inspect Raw Agent Tool Queries & Execution Audit Log", expanded=False):
        trace_df = pd.DataFrame([
            {
                "Step": s["step"],
                "Tool Endpoint": s["tool"],
                "Latency": f"{s['latency_ms']} ms",
                "Status": s["status"],
                "Executed Query / Rule": s["query"],
            }
            for s in agent_out["tool_trace"]
        ])
        st.dataframe(trace_df, use_container_width=True, hide_index=True)

    # ── ZONE 2 (FULL WIDTH): INTERACTIVE EV REPRICING STUDIO ─────────────────
    st.markdown("<div style='height:6px;'></div>", unsafe_allow_html=True)
    with st.container(border=True):
        st.markdown(
            """
<div style="display:flex;justify-content:space-between;align-items:center;flex-wrap:wrap;gap:8px;margin-bottom:10px;">
<div>
<div style="font-size:15px;font-weight:800;color:#0F172A;">⚖️ AI-Modeled Commercial Repricing Studio (Expected-Value Optimization)</div>
<div style="font-size:12px;color:#64748B;">Compare Gross Margin, Win Probability &amp; Expected Profit side-by-side before selecting your approved offer.</div>
</div>
<span style="font-size:10.5px;font-weight:800;color:#0E7490;background:#ECFEFF;border:1px solid #A5F3FC;padding:4px 10px;border-radius:999px;">EV = Qty × Unit Profit × Win Prob</span>
</div>
""",
            unsafe_allow_html=True,
        )

        max_ev = max(float(s["expected_profit_eur"]) for s in agent_out["scenarios"])
        min_ev = min(float(s["expected_profit_eur"]) for s in agent_out["scenarios"])

        scen_cards = []
        accent_list = [("#0891B2", "#ECFEFF", "#A5F3FC"), ("#314CA8", "#EEF2FF", "#C7D2FE"), ("#D97706", "#FFFBEB", "#FDE68A")]
        for sc, (ac, tbg, tbd) in zip(agent_out["scenarios"], accent_list):
            is_rec = sc["recommended"]
            ev_lift = sc["expected_profit_eur"] - min_ev
            ev_badge = (
                f"🏆 Highest EV (+€{ev_lift:,.0f})"
                if sc["expected_profit_eur"] == max_ev and ev_lift > 0
                else (f"+€{ev_lift:,.0f} vs lowest EV" if ev_lift > 0 else "Sourcing-dependent")
            )
            m_bar_w = min(100, max(12, int(sc["gross_margin_pct"] * 2.3)))
            w_bar_w = min(100, max(12, int(sc["est_win_prob"] * 1.4)))
            e_bar_w = min(100, max(18, int((sc["expected_profit_eur"] / max(1.0, max_ev)) * 100)))
            card_bg = "linear-gradient(180deg,#F0FDFA 0%,#FFFFFF 42%)" if is_rec else "#FFFFFF"
            card_bd = f"2px solid {ac}" if is_rec else "1px solid #E2E8F0"
            card_sh = "0 14px 28px -16px rgba(8,145,178,0.40)" if is_rec else "0 4px 14px -10px rgba(15,23,42,0.10)"
            pill_bg = ac if is_rec else tbg
            pill_fg = "#FFFFFF" if is_rec else ac

            scen_cards.append(
                f'<div style="background:{card_bg};border:{card_bd};border-radius:16px;padding:16px 18px;'
                f'display:flex;flex-direction:column;box-shadow:{card_sh};">'
                f'<div style="display:flex;justify-content:space-between;align-items:center;gap:6px;margin-bottom:10px;">'
                f'<span style="font-size:9.8px;font-weight:800;letter-spacing:0.5px;padding:3px 9px;border-radius:999px;background:{pill_bg};color:{pill_fg};">{"★ " if is_rec else ""}{sc["badge"]}</span>'
                f'<span style="font-size:10px;font-weight:700;color:{ac};background:{tbg};border:1px solid {tbd};padding:2.5px 8px;border-radius:999px;">{ev_badge}</span>'
                f'</div>'
                f'<div style="font-size:15px;font-weight:800;color:#0F172A;">{sc["name"]}</div>'
                f'<div style="display:flex;align-items:baseline;gap:10px;margin:8px 0 12px 0;">'
                f'<span style="font-family:\'JetBrains Mono\',monospace;font-size:26px;font-weight:700;color:{ac};letter-spacing:-0.8px;">€{sc["unit_price"]:,.0f}</span>'
                f'<span style="font-size:11px;font-weight:600;color:#64748B;">/ unit · Total €{sc["total_quote"]:,.0f}</span>'
                f'</div>'
                f'<div style="display:flex;flex-direction:column;gap:8px;margin-bottom:12px;">'
                f'<div><div style="display:flex;justify-content:space-between;font-size:11.2px;margin-bottom:3px;"><span style="color:#475569;font-weight:600;">Gross Margin</span><b style="color:#0F172A;font-family:\'JetBrains Mono\',monospace;">{sc["gross_margin_pct"]:.1f}%</b></div>'
                f'<div style="height:6px;border-radius:999px;background:#E2E8F0;overflow:hidden;"><div style="width:{m_bar_w}%;height:100%;background:#10B981;border-radius:999px;"></div></div></div>'
                f'<div><div style="display:flex;justify-content:space-between;font-size:11.2px;margin-bottom:3px;"><span style="color:#475569;font-weight:600;">Est. Win Probability</span><b style="color:#0F172A;font-family:\'JetBrains Mono\',monospace;">{sc["est_win_prob"]:.1f}%</b></div>'
                f'<div style="height:6px;border-radius:999px;background:#E2E8F0;overflow:hidden;"><div style="width:{w_bar_w}%;height:100%;background:#0891B2;border-radius:999px;"></div></div></div>'
                f'<div><div style="display:flex;justify-content:space-between;font-size:11.2px;margin-bottom:3px;"><span style="color:#475569;font-weight:600;">Expected Gross Profit</span><b style="color:{ac};font-family:\'JetBrains Mono\',monospace;">€{sc["expected_profit_eur"]:,.0f}</b></div>'
                f'<div style="height:6px;border-radius:999px;background:#E2E8F0;overflow:hidden;"><div style="width:{e_bar_w}%;height:100%;background:{ac};border-radius:999px;"></div></div></div>'
                f'</div>'
                f'<div style="margin-top:auto;padding-top:9px;border-top:1px dashed #CBD5E1;font-size:11.2px;color:#475569;line-height:1.42;">{sc["tradeoff"]}</div>'
                f'</div>'
            )

        st.markdown(
            f'<div style="display:grid;grid-template-columns:repeat(auto-fit, minmax(260px, 1fr));gap:14px;">{"".join(scen_cards)}</div>',
            unsafe_allow_html=True,
        )

        # Interactive Human Decision Selector
        st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)
        dec_c1, dec_c2 = st.columns([3.0, 1.4], gap="medium")
        scen_labels = [f"{s['name']} (€{s['unit_price']:,.0f}/unit · {s['gross_margin_pct']:.1f}% margin)" for s in agent_out["scenarios"]]
        with dec_c1:
            chosen_scen_lbl = st.radio(
                "Specialist Decision — Select Strategy to Lock into Commercial Brief:",
                scen_labels,
                horizontal=True,
                key=f"agent_decision_{sm['rfq_id']}",
            )
        chosen_sc = agent_out["scenarios"][scen_labels.index(chosen_scen_lbl)]
        with dec_c2:
            st.markdown("<div style='height:18px;'></div>", unsafe_allow_html=True)
            signed_off = st.toggle("🔓 Specialist Human Sign-Off", value=False, key=f"signoff_{sm['rfq_id']}")

        if signed_off:
            st.success(
                f"✅ **APPROVED FOR STAGING:** `{chosen_sc['name']}` locked at **€{chosen_sc['unit_price']:,.0f}/unit** "
                f"({chosen_sc['gross_margin_pct']:.1f}% margin · Exp. Profit €{chosen_sc['expected_profit_eur']:,.0f}). Ready for SAP/Salesforce sync."
            )
        else:
            st.markdown(
                '<div class="guard-banner">'
                '<b>🔒 HUMAN-IN-THE-LOOP CONTROL GATE ACTIVE:</b> Advisory mode only — toggle <b>Specialist Human Sign-Off</b> above '
                'after reviewing drafts below before releasing externally or updating SAP/Salesforce.'
                '</div>',
                unsafe_allow_html=True,
            )

    # ── ZONE 3 (CLEAN 7.2 / 4.8 SPLIT): DRAFT STUDIO + AI GOVERNANCE SHIELD ──
    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)
    dr_col, gd_col = st.columns([7.2, 4.8], gap="medium")

    with dr_col:
        with st.container(border=True):
            art_t1, art_t2 = st.tabs(["✉️ Supplier Pushback Email", "📋 Commercial Approval Brief"])
            with art_t1:
                st.markdown(
                    f'<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-radius:10px;padding:9px 13px;margin-bottom:8px;font-size:11.5px;color:#334155;">'
                    f'<div><b>To:</b> {sm["supplier"]} Commercial Desk &nbsp;·&nbsp; <b>Hub:</b> {sm["hub"]}</div>'
                    f'<div style="margin-top:2px;"><b>Subject:</b> Commercial Cost Review — {sm["rfq_id"]} | {sm["equipment"]} ({sm["qty"]} units)</div>'
                    f'</div>',
                    unsafe_allow_html=True,
                )
                st.text_area(
                    "Editable Email Body",
                    value=agent_out["supplier_email"],
                    height=220,
                    label_visibility="collapsed",
                    key=f"email_draft_{sm['rfq_id']}",
                )
            with art_t2:
                dynamic_brief = (
                    agent_out["commercial_brief"]
                    + f"\n\nSPECIALIST SELECTED STRATEGY: {chosen_sc['name']} @ EUR {chosen_sc['unit_price']:,.0f}/unit "
                    + f"({chosen_sc['gross_margin_pct']:.1f}% margin)\n"
                    + f"SIGN-OFF STATUS: {'APPROVED BY SPECIALIST' if signed_off else 'PENDING HUMAN APPROVAL'}"
                )
                st.text_area(
                    "Proposal Manager Decision Brief",
                    value=dynamic_brief,
                    height=210,
                    label_visibility="collapsed",
                    key=f"brief_draft_{sm['rfq_id']}_{chosen_sc['id']}_{signed_off}",
                )
                st.download_button(
                    label="⬇ Download Commercial Decision Brief (.txt)",
                    data=dynamic_brief.encode("utf-8"),
                    file_name=f"GQS_AI_Decision_Brief_{sm['rfq_id']}.txt",
                    mime="text/plain",
                    type="primary",
                )

    with gd_col:
        with st.container(border=True):
            st.markdown(
                """
<div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:8px;">
<span style="font-size:14.5px;font-weight:800;color:#0F172A;">🛡️ Enterprise AI Governance Shield</span>
<span style="font-size:9.8px;font-weight:800;color:#314CA8;background:#EEF2FF;border:1px solid #C7D2FE;padding:3px 9px;border-radius:999px;">IT &amp; AI COMPLIANT</span>
</div>
""",
                unsafe_allow_html=True,
            )
            gd_cards = []
            for gd in agent_out["guardrails"]:
                is_trig = gd["status"] == "TRIGGERED" and not signed_off
                g_fg = "#B45309" if is_trig else "#047857"
                g_bg = "#FFFBEB" if is_trig else "#ECFDF5"
                g_bd = "#FDE68A" if is_trig else "#A7F3D0"
                g_lbl = "APPROVED" if (gd["status"] == "TRIGGERED" and signed_off) else gd["status"]
                g_ico = "⚠️" if is_trig else "✓"
                gd_cards.append(
                    f'<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-left:3.5px solid {g_fg};'
                    f'border-radius:11px;padding:10px 12px;margin-bottom:8px;">'
                    f'<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;">'
                    f'<b style="font-size:12.2px;color:#0F172A;">{g_ico} {gd["policy"]}</b>'
                    f'<span style="font-size:9.5px;font-weight:800;padding:2px 8px;border-radius:999px;background:{g_bg};color:{g_fg};border:1px solid {g_bd};white-space:nowrap;">{g_lbl}</span>'
                    f'</div>'
                    f'<div style="font-size:11.2px;color:#475569;margin-top:3px;line-height:1.38;">{gd["detail"]}</div>'
                    f'</div>'
                )
            st.markdown("".join(gd_cards), unsafe_allow_html=True)

# ==============================================================================
# TAB 5: GOVERNANCE, AI PRIORITIZATION MATRIX & GLOBAL HUB ADOPTION
# ==============================================================================
with tab_gov:
    st.markdown("### 🛡️ AI Use-Case Prioritization, ETO SharePoint Standards & Global Hub Adoption")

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
            "Short_Name": "AI Triage Copilot",
            "Use_Case": "EV Repricing & Proposal Scope Drafting Agent",
            "Value_Score": 9.1,
            "Effort_Score": 6.4,
            "Data_Readiness": 7.2,
            "Risk_Level": "Medium",
            "Target_Phase": "Phase 2 (Q2–Q3)",
            "Control_Gate": "Approved clause library RAG only; mandatory Commercial Manager sign-off",
        },
        {
            "Short_Name": "Win-Prob Optimizer",
            "Use_Case": "Dynamic Margin & Win-Probability ML Engine",
            "Value_Score": 8.4,
            "Effort_Score": 8.2,
            "Data_Readiness": 5.8,
            "Risk_Level": "High",
            "Target_Phase": "Phase 3 (Q4+)",
            "Control_Gate": "Advisory score only after 12+ months of clean Salesforce win/loss history",
        },
    ])

    with st.container(border=True):
        st.markdown("**📊 AI Use-Case Prioritization Matrix (Value vs. Effort)**")
        st.caption("Bubble size = Data Readiness (1–10) · Color = Governance Risk (Green = Low, Amber = Medium, Red = High)")
        st.plotly_chart(build_ai_priority_matrix(use_cases, height=405), use_container_width=True)

    st.markdown("<div style='height:8px;'></div>", unsafe_allow_html=True)

    with st.container(border=True):
        st.markdown("**🗂️ Controlled AI Backlog & Governance Gates**")
        st.dataframe(
            style_ai_backlog_heatmap(use_cases),
            use_container_width=True,
            hide_index=True,
            height=222,
        )

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)

    # ETO SharePoint Naming Convention Live Validator
    with st.container(border=True):
        st.markdown("#### 📁 ETO SharePoint Data Standards & Live Naming Convention Validator")
        st.caption(
            "Standard format: `[REGION]_[EQUIP_CODE]_[RFQ-YYYY-NNNN]_[R##]_[STATUS].[ext]` — "
            "enables zero-touch Power Query / Power BI ingestion across Espoo, York PA, Sorocaba & Vadodara."
        )
        if "sp_test_input" not in st.session_state:
            st.session_state["sp_test_input"] = "EMEA_SAG_RFQ-2026-0412_R02_APPR.xlsx"

        v_c1, v_c2 = st.columns([2.5, 2.5], gap="medium")
        with v_c1:
            qb1, qb2 = st.columns(2, gap="small")
            if qb1.button("✅ Load Valid Example", use_container_width=True):
                st.session_state["sp_test_input"] = "EMEA_SAG_RFQ-2026-0412_R02_APPR.xlsx"
            if qb2.button("❌ Load Non-Compliant Example", use_container_width=True):
                st.session_state["sp_test_input"] = "Quote 412 SAG liners final v2.xlsx"

            test_name = st.text_input("Test any ETO SharePoint filename:", key="sp_test_input")
            is_valid, msgs, parsed_meta = validate_eto_filename(test_name)
            if is_valid:
                st.success("✅ " + msgs[0])
                meta_chips = "".join(
                    f'<div style="background:#F8FAFC;border:1px solid #E2E8F0;border-left:3px solid #10B981;'
                    f'border-radius:10px;padding:8px 11px;">'
                    f'<div style="font-size:9.5px;font-weight:800;letter-spacing:0.6px;color:#64748B;text-transform:uppercase;">{k}</div>'
                    f'<div style="font-family:\'JetBrains Mono\',monospace;font-size:13px;font-weight:700;color:#0F172A;margin-top:2px;">{v}</div>'
                    f'</div>'
                    for k, v in parsed_meta.items()
                )
                st.markdown(
                    f'<div style="display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:8px;margin-top:6px;">'
                    f'{meta_chips}</div>',
                    unsafe_allow_html=True,
                )
            else:
                st.error("❌ Non-Compliant Filename — Blocked from Master BI Ingestion")
                for m in msgs:
                    st.write(f"• {m}")
        with v_c2:
            st.markdown("**Recommended Grinding Services ETO SharePoint Taxonomy**")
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
                "🔒 **Security & Privacy Pattern:** Production deployments apply role-based access control (RBAC), "
                "reversible boundary alias masking (HMAC-SHA256) for external LLM calls, and full Power BI/SharePoint audit logging."
            )

    st.markdown("<div style='height:12px;'></div>", unsafe_allow_html=True)

    # Global Hub Adoption Telemetry & 90-Day Enablement Playbook
    st.markdown("#### 🌍 User Adoption Telemetry & 90-Day Global Enablement Roadmap")
    ad1, ad2 = st.columns([5.8, 6.2], gap="medium")
    with ad1:
        with st.container(border=True):
            st.markdown("**📈 Quarterly Enablement Trajectory (Compliance & Hours Saved)**")
            st.caption("Tracks how governance standards, training, and automation scale commercial capacity across Q1–Q4.")
            st.plotly_chart(build_adoption_progress_chart(q_adopt_df), use_container_width=True)
    with ad2:
        with st.container(border=True):
            st.markdown("**🏢 Global GQS Hub Adoption Scorecard (4 Hubs)**")
            st.caption("Training completion, active BI adoption, and monthly automated hours saved by location.")
            st.dataframe(
                style_adoption_heatmap(hub_adopt_df),
                use_container_width=True,
                hide_index=True,
                height=195,
            )
            st.info(
                "🏆 **Total Simulated Enablement Impact (Q4 Run-Rate):** **420 commercial hours/month** reclaimed across "
                "Espoo, York PA, Sorocaba & Vadodara · **95.2%** ETO SharePoint naming compliance · **93.5%** active BI adoption."
            )

    st.markdown("<div style='height:10px;'></div>", unsafe_allow_html=True)
    r1, r2, r3 = st.columns(3, gap="small")
    r1.markdown(
        '<div class="roadmap-card" style="border-top-color:#2F5CA8;">'
        '  <div style="font-size:10px;font-weight:800;letter-spacing:0.8px;color:#2F5CA8;">DAYS 1–30 · DATA FOUNDATION</div>'
        '  <div style="font-size:15px;font-weight:800;color:#0F172A;margin:5px 0 8px 0;">Standards, Taxonomy &amp; Baseline</div>'
        '  <div style="font-size:12px;color:#334155;line-height:1.55;">'
        '    • Audit SAP, Salesforce &amp; Excel pricing sources across all 4 GQS hubs<br>'
        '    • Launch Grinding Services ETO SharePoint folder &amp; naming rules<br>'
        '    • Publish unified KPI dictionary (Margin, TAT SLA, Win/Loss)<br>'
        '    • Nominate 1 Regional Data Champion per hub'
        '  </div>'
        '</div>',
        unsafe_allow_html=True,
    )
    r2.markdown(
        '<div class="roadmap-card" style="border-top-color:#D97706;">'
        '  <div style="font-size:10px;font-weight:800;letter-spacing:0.8px;color:#B45309;">DAYS 31–60 · CONTROLLED AUTOMATION</div>'
        '  <div style="font-size:15px;font-weight:800;color:#0F172A;margin:5px 0 8px 0;">PDF Gate &amp; AI Triage Pilot</div>'
        '  <div style="font-size:12px;color:#334155;line-height:1.55;">'
        '    • Deploy automated supplier PDF parsing + SAP variance gate<br>'
        '    • Partner with Digital, AI &amp; IT to validate human-in-the-loop controls<br>'
        '    • Launch Power BI Pricing, Margin &amp; Repeat-Equipment Lookup Hub<br>'
        '    • Run pilot workshops with Espoo &amp; York PA pricing specialists'
        '  </div>'
        '</div>',
        unsafe_allow_html=True,
    )
    r3.markdown(
        '<div class="roadmap-card" style="border-top-color:#0891B2;">'
        '  <div style="font-size:10px;font-weight:800;letter-spacing:0.8px;color:#0E7490;">DAYS 61–90 · GLOBAL ADOPTION</div>'
        '  <div style="font-size:15px;font-weight:800;color:#0F172A;margin:5px 0 8px 0;">Scale, Train &amp; Measure ROI</div>'
        '  <div style="font-size:12px;color:#334155;line-height:1.55;">'
        '    • Expand training &amp; playbooks to Sorocaba &amp; Vadodara hubs<br>'
        '    • Track adoption KPIs (active users, turnaround cut, hours saved)<br>'
        '    • Embed exception feedback loops into monthly GQS governance reviews<br>'
        '    • Prioritize Phase 2 AI Proposal Drafting backlog with IT/Digital'
        '  </div>'
        '</div>',
        unsafe_allow_html=True,
    )
