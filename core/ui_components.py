"""
Executive UI Components & Heatmap Table Stylers for the GQS Commercial Control Tower.

Provides:
  - build_command_header_html: Indigo-to-cerulean live Command Header with glowing SVG gauge & glass pills
  - build_pipeline_status_badge_html: Mint-framed layered Radial Donut + Progress Bars + 2x3 Status Pill Grid
  - style_pricing_heatmap: Color-coded Heatmap Styler for Historical Repeat-Equipment Pricing Lookup
  - style_exception_heatmap: Color-coded Heatmap Styler for Commercial Exception & Data Quality Ledger
  - style_adoption_heatmap: Color-coded Heatmap Styler for Global GQS Hub Adoption Scorecard
"""
from __future__ import annotations

import math

import numpy as np
import pandas as pd


# ------------------------------------------------------------------------------
# 1. LIVE EXECUTIVE COMMAND HEADER (Indigo -> Cerulean + Glowing SVG Ring)
# ------------------------------------------------------------------------------
def build_command_header_html(
    df: pd.DataFrame,
    target_margin: float = 29.0,
    ai_tat_reduction: float = 35.0,
    cost_shock_pct: int = 0,
) -> str:
    if df.empty:
        return ""

    tot_q = len(df)
    pipe_m = float(df["Total_Quote_EUR"].sum() / 1e6)
    avg_m = float(df["Gross_Margin_Pct"].mean())
    avg_tat = float(df["Turnaround_Days"].mean())
    ai_tat = max(1.0, avg_tat * (1.0 - ai_tat_reduction / 100.0))
    data_health = float(df["Data_Complete"].mean() * 100.0)
    n_hubs = int(df["GQS_Hub"].nunique()) if "GQS_Hub" in df.columns else int(df["Region"].nunique())

    # Top supplier cost overrun
    tmp = df.copy()
    tmp["_over"] = np.maximum(0.0, (tmp["Supplier_Unit_Cost_EUR"] - tmp["SAP_Ref_Unit_Cost_EUR"]) * tmp["Qty"]) / 1e3
    sup_agg = tmp.groupby("Supplier")["_over"].sum().sort_values(ascending=False)
    top_sup = str(sup_agg.index[0]) if not sup_agg.empty else "None"
    top_sup_k = float(sup_agg.iloc[0]) if not sup_agg.empty else 0.0

    # Repricing margin potential
    pot_margin = min(36.0, round(avg_m + max(1.6, (target_margin - avg_m) + 1.4), 1))
    gap = avg_m - target_margin

    if gap < -2.0:
        headline = f"Critical: {abs(gap):.1f} pts below the {target_margin:.0f}% margin target"
        arc_col = "#FDA4AF"
        glow_rgba = "rgba(253, 164, 175, 0.45)"
        val_col = "#FECDD3"
        pill1_bg = "rgba(244, 63, 94, 0.24)"
        pill1_bd = "rgba(253, 164, 175, 0.55)"
    elif gap < 0.0:
        headline = f"Watch: {abs(gap):.1f} pts below the {target_margin:.0f}% margin target"
        arc_col = "#FDBA74"
        glow_rgba = "rgba(253, 186, 116, 0.45)"
        val_col = "#FED7AA"
        pill1_bg = "rgba(245, 158, 11, 0.22)"
        pill1_bd = "rgba(252, 211, 77, 0.50)"
    else:
        headline = f"On Track: +{gap:.1f} pts above the {target_margin:.0f}% margin target"
        arc_col = "#34D399"
        glow_rgba = "rgba(52, 211, 153, 0.45)"
        val_col = "#A7F3D0"
        pill1_bg = "rgba(16, 185, 129, 0.24)"
        pill1_bd = "rgba(110, 231, 183, 0.52)"

    # Gauge arc math (scaled cleanly against 45% max commercial margin for crisp visual proportion)
    r = 39
    circ = 2 * math.pi * r
    pct_fill = max(0.08, min(1.0, avg_m / 45.0))
    dash_val = round(circ * pct_fill, 1)
    dash_gap = round(circ - dash_val, 1)

    q_vals = sorted(df["Quarter"].unique().tolist())
    q_span = f"{q_vals[0].split()[0]}–{q_vals[-1]}" if len(q_vals) > 1 else (q_vals[0] if q_vals else "FY 2026")
    shock_txt = f" · Shock {cost_shock_pct:+d}%" if cost_shock_pct != 0 else ""

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    overflow: hidden;
    padding: 4px 2px 10px 2px;
  }}
  .cmd-hdr {{
    background:
      radial-gradient(circle at 12% 50%, rgba(124, 58, 237, 0.45) 0%, transparent 45%),
      radial-gradient(circle at 92% 18%, rgba(56, 189, 248, 0.32) 0%, transparent 45%),
      linear-gradient(108deg, #4B2A9B 0%, #314CA8 48%, #3B82C4 100%);
    border-radius: 18px;
    padding: 16px 24px;
    color: #FFFFFF;
    display: flex;
    align-items: center;
    justify-content: space-between;
    gap: 20px;
    box-shadow: 0 12px 28px -12px rgba(49, 76, 168, 0.55);
  }}
  .left-grp {{
    display: flex;
    align-items: center;
    gap: 18px;
    min-width: 0;
  }}
  .gauge-wrap {{
    position: relative;
    width: 88px;
    height: 88px;
    flex-shrink: 0;
    filter: drop-shadow(0 0 10px {glow_rgba});
  }}
  .gauge-svg {{
    display: block;
    animation: gaugeSpinCW 6s linear infinite;
    will-change: transform;
  }}
  @keyframes gaugeSpinCW {{
    from {{ transform: rotate(0deg); }}
    to {{ transform: rotate(360deg); }}
  }}
  .gauge-center {{
    position: absolute;
    inset: 0;
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
  }}
  .g-val {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 20px;
    font-weight: 700;
    color: {val_col};
    line-height: 1.05;
  }}
  .g-lbl {{
    font-size: 8.5px;
    font-weight: 800;
    letter-spacing: 1px;
    color: #CBD5E1;
    margin-top: 2px;
  }}
  .eyebrow {{
    font-size: 10px;
    font-weight: 800;
    letter-spacing: 1.15px;
    text-transform: uppercase;
    color: #67E8F9;
    display: flex;
    align-items: center;
    gap: 7px;
    margin-bottom: 4px;
  }}
  .live-dot {{
    width: 7px; height: 7px; border-radius: 50%; background: #34D399;
    box-shadow: 0 0 0 3px rgba(52, 211, 153, 0.28);
  }}
  .headline {{
    font-size: 23px;
    font-weight: 800;
    letter-spacing: -0.45px;
    color: #FFFFFF;
    line-height: 1.15;
  }}
  .subline {{
    font-size: 12.5px;
    color: rgba(241, 245, 249, 0.90);
    margin-top: 5px;
    font-weight: 500;
  }}
  .subline b {{ color: #FFFFFF; font-weight: 700; }}
  .sub-hl {{ color: {val_col}; font-weight: 800; }}
  .pills-col {{
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    gap: 8px;
    flex-shrink: 0;
  }}
  .pill-row {{
    display: flex;
    gap: 8px;
    flex-wrap: wrap;
    justify-content: flex-end;
  }}
  .g-pill {{
    background: rgba(255, 255, 255, 0.13);
    border: 1px solid rgba(255, 255, 255, 0.24);
    backdrop-filter: blur(8px);
    border-radius: 999px;
    padding: 5px 12px;
    font-size: 11px;
    font-weight: 700;
    color: #F8FAFC;
    white-space: nowrap;
  }}
  .g-pill-accent {{
    background: {pill1_bg};
    border-color: {pill1_bd};
  }}
  .g-pill-teal {{
    background: rgba(20, 184, 166, 0.24);
    border-color: rgba(94, 234, 212, 0.45);
  }}
</style>
</head>
<body>
<div class="cmd-hdr">
  <div class="left-grp">
    <div class="gauge-wrap">
      <svg class="gauge-svg" width="88" height="88" viewBox="0 0 92 92">
        <circle cx="46" cy="46" r="39" fill="#0B1324" stroke="rgba(255,255,255,0.14)" stroke-width="6.5"/>
        <circle cx="46" cy="46" r="39" fill="none" stroke="{arc_col}" stroke-width="6.5"
                stroke-linecap="round" stroke-dasharray="{dash_val} {dash_gap}"
                transform="rotate(-90 46 46)"/>
      </svg>
      <div class="gauge-center">
        <div class="g-val">{avg_m:.1f}%</div>
        <div class="g-lbl">MARGIN</div>
      </div>
    </div>
    <div>
      <div class="eyebrow"><span class="live-dot"></span>LIVE · GQS COMMERCIAL CONTROL TOWER</div>
      <div class="headline">{headline}</div>
      <div class="subline">
        <b>€{pipe_m:.1f}M</b> pipeline · <b>{tot_q:,}</b> RFQs · AI triage unlocks
        <span class="sub-hl">{ai_tat:.1f}d avg TAT (−{ai_tat_reduction:.0f}%)</span> · {n_hubs} Global Hubs{shock_txt}
      </div>
    </div>
  </div>

  <div class="pills-col">
    <div class="pill-row">
      <span class="g-pill g-pill-accent">🛡️ {avg_m:.1f}% → {pot_margin:.1f}% repriced potential</span>
      <span class="g-pill">📅 Scope: {q_span} · {n_hubs} Hubs</span>
    </div>
    <div class="pill-row">
      <span class="g-pill g-pill-teal">⚡ #1 Overrun: {top_sup} · €{top_sup_k:.0f}k</span>
      <span class="g-pill">✓ Data Health {data_health:.1f}%</span>
    </div>
  </div>
</div>
</body>
</html>"""


# ------------------------------------------------------------------------------
# 2. RADIAL PIPELINE STATUS BADGE (Layered Donut + Progress Bars + 2x3 Pills)
# ------------------------------------------------------------------------------
def build_pipeline_status_badge_html(
    df: pd.DataFrame,
    active_bucket: str = "All",
    show_bottom_pills: bool = False,
) -> str:
    if df.empty:
        return ""

    tot = len(df)
    won_rep = int(((df["Status"] == "Won") & (df["Quote_Type"] == "Repeat Equipment")).sum())
    won_eto = int(((df["Status"] == "Won") & (df["Quote_Type"] == "ETO Custom")).sum())
    in_rev = int((df["Status"] == "In Review").sum())
    quoted = int((df["Status"] == "Quoted - Open").sum())
    lost_lt = int((df["Status"] == "Lost - Lead Time").sum())
    lost_pr = int((df["Status"] == "Lost - Price").sum())

    won_tot = won_rep + won_eto
    decided_tot = max(1, won_tot + lost_lt + lost_pr)
    win_rate = round(won_tot / decided_tot * 100.0)

    # Dynamic Center Disc KPI (updates live when any Status pill is clicked!)
    status_meta = {
        "Won": (won_tot, "#059669", "#ECFDF5", "#6EE7B7", "#047857"),
        "Quoted - Open": (quoted, "#0891B2", "#ECFEFF", "#A5F3FC", "#0E7490"),
        "In Review": (in_rev, "#D97706", "#FFFBEB", "#FCD34D", "#B45309"),
        "Lost - Price": (lost_pr, "#E11D48", "#FFF1F2", "#FECDD3", "#BE123C"),
        "Lost - Lead Time": (lost_lt, "#EA580C", "#FFF7ED", "#FDBA74", "#C2410C"),
    }
    if active_bucket in status_meta:
        sel_cnt, center_col, pill_bg, pill_bd, pill_fg = status_meta[active_bucket]
        sel_pct = round(sel_cnt / max(1, tot) * 100.0, 1)
        center_pct_txt = f"{sel_pct:.1f}%"
        center_frac_txt = f"{sel_cnt:,} / {tot:,} RFQs"
        center_sub_txt = "Share of Pipeline"
    else:
        center_col = "#059669" if win_rate >= 45 else ("#0891B2" if win_rate >= 36 else "#E11D48")
        pill_bg, pill_bd, pill_fg = "#ECFDF5", "#6EE7B7", "#047857"
        center_pct_txt = f"{win_rate}%"
        center_frac_txt = f"{won_tot:,} / {decided_tot:,} Closed"
        center_sub_txt = f"Win Rate (Excl. {quoted + in_rev} Open)"

    # Dynamic Card Aura Theme (morphs card background, border & glow to match clicked status!)
    card_themes = {
        "Won": ("#ECFDF7", "#F7FEFB", "#A7F3D0", "#10B981", "rgba(16, 185, 129, 0.25)", "rgba(16, 185, 129, 0.09)"),
        "Quoted - Open": ("#ECFEFF", "#F5FEFF", "#A5F3FC", "#0891B2", "rgba(8, 145, 178, 0.25)", "rgba(8, 145, 178, 0.09)"),
        "In Review": ("#FEF3C7", "#FFFBEB", "#FCD34D", "#D97706", "rgba(217, 119, 6, 0.28)", "rgba(245, 158, 11, 0.12)"),
        "Lost - Price": ("#FFF1F2", "#FFF8F9", "#FECDD3", "#E11D48", "rgba(225, 29, 72, 0.24)", "rgba(225, 29, 72, 0.09)"),
        "Lost - Lead Time": ("#FFEDD5", "#FFF7ED", "#FDBA74", "#EA580C", "rgba(234, 88, 12, 0.24)", "rgba(234, 88, 12, 0.10)"),
    }
    c_bg1, c_bg2, c_bd, c_top, c_sh, row_tint = card_themes.get(active_bucket, card_themes["Won"])

    # Map clicked pill status -> its parent donut group for Power BI cross-highlighting
    bucket_to_group = {
        "Won": "Won",
        "Quoted - Open": "Open & In Review",
        "In Review": "Open & In Review",
        "Lost - Price": "Lost — Price",
        "Lost - Lead Time": "Lost — Lead Time",
    }
    active_group = bucket_to_group.get(active_bucket, "")

    open_dot_col = "#D97706" if active_bucket == "In Review" else "#06B6D4"
    open_seg_col = "rgba(217, 119, 6, 0.78)" if active_bucket == "In Review" else "rgba(6, 182, 212, 0.62)"
    rows_spec = [
        ("Won", won_tot, "#10B981", "#10B981"),
        ("Open & In Review", quoted + in_rev, open_dot_col, open_seg_col),
        ("Lost — Price", lost_pr, "#F43F5E", "rgba(244, 63, 94, 0.60)"),
        ("Lost — Lead Time", lost_lt, "#EA580C", "rgba(234, 88, 12, 0.62)"),
    ]
    lead_row_name, lead_row_cnt, _, _ = max(rows_spec, key=lambda x: x[1])
    lead_row_pct = round(lead_row_cnt / max(1, tot) * 100.0, 1)

    rows_html = []
    for name, cnt, dot_c, _ in rows_spec:
        pct = round(cnt / max(1, tot) * 100.0, 1)
        is_selected = (name == active_group) if active_group else (name == lead_row_name)
        is_dimmed = bool(active_group) and (name != active_group)
        row_cls = "bar-row bar-row-lead" if is_selected else ("bar-row bar-row-dim" if is_dimmed else "bar-row")
        rows_html.append(
            f'<div class="{row_cls}" style="--hl:{dot_c};">'
            f'  <div class="bar-head">'
            f'    <span class="bar-lbl"><span class="dot" style="background:{dot_c};"></span>{name}</span>'
            f'    <span class="bar-cnt"><b>{cnt}</b> <span class="bar-pct">({pct:.1f}%)</span></span>'
            f'  </div>'
            f'  <div class="track"><div class="fill" style="width:{max(3.0, pct)}%;background:{dot_c};"></div></div>'
            f'</div>'
        )

    # SVG segmented donut arcs (highlights active cross-filtered slice & dims non-selected slices!)
    r_ring = 92
    circ = 2 * math.pi * r_ring
    offset_acc = 0.0
    gap_px = 4.0
    arcs_svg = []
    for name, cnt, _, seg_col in rows_spec:
        if cnt <= 0:
            continue
        seg_len = max(6.0, (cnt / max(1, tot)) * circ - gap_px)
        is_hl = (name == active_group) if active_group else (name == lead_row_name)
        is_dim = bool(active_group) and (name != active_group)
        sw = 23 if is_hl else 16
        op = 0.22 if is_dim else 1.0
        arcs_svg.append(
            f'<circle cx="115" cy="115" r="{r_ring}" fill="none" stroke="{seg_col}" opacity="{op}" '
            f'stroke-width="{sw}" stroke-dasharray="{seg_len:.1f} {circ:.1f}" '
            f'stroke-dashoffset="{-offset_acc:.1f}" transform="rotate(-90 115 115)" />'
        )
        offset_acc += (cnt / max(1, tot)) * circ

    n_hubs = int(df["GQS_Hub"].nunique()) if "GQS_Hub" in df.columns else 4
    pill_text = (
        f"🎯 {active_bucket}" if active_bucket != "All" else f"★ {lead_row_name.split(' (')[0]} ({lead_row_pct}%)"
    )
    sub_hint = (
        f"Cross-filtered by <b>{active_bucket}</b> — click any pill below to switch or reset."
        if active_bucket != "All"
        else f"Live outcome distribution across <b>{n_hubs} Global Hubs</b> · Click any status pill below to cross-filter the entire dashboard."
    )

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    overflow: hidden;
    padding: 3px 2px 6px 2px;
  }}
  .badge-card {{
    background: linear-gradient(180deg, {c_bg1} 0%, {c_bg2} 46%, #FFFFFF 100%);
    border: 1.4px solid {c_bd};
    border-top: 3.5px solid {c_top};
    border-radius: 18px;
    padding: 16px 20px 16px 20px;
    box-shadow: 0 8px 24px -14px {c_sh};
  }}
  .card-title {{ font-size: 16.5px; font-weight: 800; color: #0F172A; letter-spacing: -0.3px; }}
  .card-sub {{ font-size: 11.5px; color: #64748B; margin-top: 3px; margin-bottom: 14px; }}
  .stage {{
    position: relative;
    min-height: 248px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .bars-bg {{
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 10px;
    position: relative;
    z-index: 1;
  }}
  .bar-row {{
    background: rgba(255, 255, 255, 0.90);
    border: 1px solid #E2E8F0;
    border-radius: 11px;
    padding: 9px 14px;
    transition: opacity 0.2s ease;
  }}
  .bar-row-lead {{
    background: {row_tint};
    border: 1.6px solid var(--hl, {c_top});
    box-shadow: 0 4px 12px -6px {c_sh};
  }}
  .bar-row-dim {{ opacity: 0.38; }}
  .bar-head {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; font-size: 11.8px; }}
  .bar-lbl {{ font-weight: 700; color: #0F172A; display: inline-flex; align-items: center; gap: 7px; }}
  .dot {{ width: 8.5px; height: 8.5px; border-radius: 50%; display: inline-block; }}
  .bar-cnt {{ font-size: 11.8px; color: #0F172A; }}
  .bar-pct {{ color: #64748B; font-weight: 500; }}
  .track {{ width: 100%; height: 4.5px; border-radius: 999px; background: #E2E8F0; overflow: hidden; }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .donut-fg {{
    position: absolute; z-index: 2; width: 230px; height: 230px;
    display: flex; align-items: center; justify-content: center; pointer-events: none;
  }}

  .center-disc {{
    position: absolute; width: 152px; height: 152px; border-radius: 50%;
    background: #FFFFFF; border: 1.5px solid #E2E8F0;
    box-shadow: 0 8px 24px -8px rgba(15, 23, 42, 0.16);
    display: flex; flex-direction: column; align-items: center; justify-content: center;
    text-align: center; padding: 8px;
  }}
  .c-pct {{
    font-family: 'JetBrains Mono', monospace; font-size: 30px; font-weight: 700;
    color: {center_col}; line-height: 1.0; letter-spacing: -1px;
  }}
  .c-frac {{ font-size: 11px; font-weight: 800; color: #1E293B; margin-top: 4px; }}
  .c-scope {{ font-size: 9.8px; color: #64748B; margin-top: 2px; }}
  .c-lead-pill {{
    margin-top: 6px; font-size: 9.2px; font-weight: 800; color: {pill_fg};
    background: {pill_bg}; border: 1px solid {pill_bd}; border-radius: 999px;
    padding: 2.5px 9px; max-width: 138px; white-space: nowrap; overflow: hidden; text-overflow: ellipsis;
  }}
</style>
</head>
<body>
<div class="badge-card">
  <div class="card-title">💎 Pipeline Status ({tot:,} RFQs)</div>
  <div class="card-sub">{sub_hint}</div>
  <div class="stage">
    <div class="bars-bg">{''.join(rows_html)}</div>
    <div class="donut-fg">
      <svg width="230" height="230" viewBox="0 0 230 230">{''.join(arcs_svg)}</svg>
      <div class="center-disc">
        <div class="c-pct">{center_pct_txt}</div>
        <div class="c-frac">{center_frac_txt}</div>
        <div class="c-scope">{center_sub_txt}</div>
        <div class="c-lead-pill">{pill_text}</div>
      </div>
    </div>
  </div>
</div>
</body>
</html>"""
    if df.empty:
        return ""

    tot = len(df)
    won_rep = int(((df["Status"] == "Won") & (df["Quote_Type"] == "Repeat Equipment")).sum())
    won_eto = int(((df["Status"] == "Won") & (df["Quote_Type"] == "ETO Custom")).sum())
    in_rev = int((df["Status"] == "In Review").sum())
    quoted = int((df["Status"] == "Quoted - Open").sum())
    lost_lt = int((df["Status"] == "Lost - Lead Time").sum())
    lost_pr = int((df["Status"] == "Lost - Price").sum())

    won_tot = won_rep + won_eto
    decided_tot = max(1, won_tot + lost_lt + lost_pr)
    win_rate = round(won_tot / decided_tot * 100.0)
    center_col = "#059669" if win_rate >= 45 else ("#0891B2" if win_rate >= 36 else "#E11D48")

    # 4 primary layered rows behind the donut (Won leads cleanly in emerald!)
    rows_spec = [
        ("Won (Repeat + ETO)", won_tot, "#10B981", "#10B981"),
        ("Open & In Review", quoted + in_rev, "#06B6D4", "rgba(6, 182, 212, 0.58)"),
        ("Lost — Price", lost_pr, "#F43F5E", "rgba(244, 63, 94, 0.55)"),
        ("Lost — Lead Time", lost_lt, "#F59E0B", "rgba(245, 158, 11, 0.55)"),
    ]
    lead_row_name, lead_row_cnt, _, _ = max(rows_spec, key=lambda x: x[1])
    lead_row_pct = round(lead_row_cnt / max(1, tot) * 100.0, 1)

    # 6 bottom status pills
    pills_spec = [
        ("Won Repeat", won_rep, "#06B6D4"),
        ("Won ETO", won_eto, "#10B981"),
        ("Quoted Open", quoted, "#F59E0B"),
        ("In Review", in_rev, "#EAB308"),
        ("Lost Lead", lost_lt, "#FB923C"),
        ("Lost Price", lost_pr, "#F43F5E"),
    ]
    lead_pill_name = max(pills_spec, key=lambda x: x[1])[0]

    # Build layered background progress rows HTML
    rows_html = []
    for name, cnt, dot_c, _ in rows_spec:
        pct = round(cnt / max(1, tot) * 100.0, 1)
        is_lead = name == lead_row_name
        row_cls = "bar-row bar-row-lead" if is_lead else "bar-row"
        rows_html.append(
            f'<div class="{row_cls}">'
            f'  <div class="bar-head">'
            f'    <span class="bar-lbl"><span class="dot" style="background:{dot_c};"></span>{name}</span>'
            f'    <span class="bar-cnt"><b>{cnt}</b> <span class="bar-pct">({pct:.1f}%)</span></span>'
            f'  </div>'
            f'  <div class="track"><div class="fill" style="width:{max(3.0, pct)}%;background:{dot_c};"></div></div>'
            f'</div>'
        )

    # Build SVG segmented donut arcs (leading slice slightly thicker for depth!)
    r_ring = 92
    circ = 2 * math.pi * r_ring
    offset_acc = 0.0
    gap_px = 4.0
    arcs_svg = []
    for name, cnt, _, seg_col in rows_spec:
        if cnt <= 0:
            continue
        seg_len = max(6.0, (cnt / max(1, tot)) * circ - gap_px)
        is_lead = name == lead_row_name
        sw = 22 if is_lead else 17
        arcs_svg.append(
            f'<circle cx="115" cy="115" r="{r_ring}" fill="none" stroke="{seg_col}" '
            f'stroke-width="{sw}" stroke-dasharray="{seg_len:.1f} {circ:.1f}" '
            f'stroke-dashoffset="{-offset_acc:.1f}" transform="rotate(-90 115 115)" />'
        )
        offset_acc += (cnt / max(1, tot)) * circ

    # Build 2x3 bottom pill grid
    pills_html = []
    for pname, pcnt, pcol in pills_spec:
        is_lp = pname == lead_pill_name
        pcls = "st-pill st-pill-lead" if is_lp else "st-pill"
        star = "★ " if is_lp else ""
        pills_html.append(
            f'<div class="{pcls}">'
            f'  <span class="orb" style="background:radial-gradient(circle at 32% 32%, #FFFFFF 0%, {pcol} 68%);"></span>'
            f'  <span>{star}{pname} <b>({pcnt})</b></span>'
            f'</div>'
        )

    n_hubs = int(df["GQS_Hub"].nunique()) if "GQS_Hub" in df.columns else 4

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@700&family=Plus+Jakarta+Sans:wght@500;600;700;800&display=swap');
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Plus Jakarta Sans', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
    overflow: hidden;
  }}
  .badge-card {{
    background: linear-gradient(180deg, {c_bg1} 0%, {c_bg2} 46%, #FFFFFF 100%);
    border: 1.4px solid {c_bd};
    border-top: 3.5px solid {c_top};
    border-radius: 18px;
    padding: 16px 20px 16px 20px;
    box-shadow: 0 8px 24px -14px {c_sh};
  }}
  .card-title {{
    font-size: 16.5px;
    font-weight: 800;
    color: #0F172A;
    letter-spacing: -0.3px;
  }}
  .card-sub {{
    font-size: 11.5px;
    color: #64748B;
    margin-top: 3px;
    margin-bottom: 14px;
  }}
  .stage {{
    position: relative;
    min-height: 248px;
    display: flex;
    align-items: center;
    justify-content: center;
  }}
  .bars-bg {{
    width: 100%;
    display: flex;
    flex-direction: column;
    gap: 10px;
    position: relative;
    z-index: 1;
  }}
  .bar-row {{
    background: rgba(255, 255, 255, 0.88);
    border: 1px solid #E2E8F0;
    border-radius: 11px;
    padding: 9px 13px;
  }}
  .bar-row-lead {{
    background: rgba(16, 185, 129, 0.09);
    border: 1.5px solid #10B981;
    box-shadow: 0 4px 12px -6px rgba(16, 185, 129, 0.35);
  }}
  .bar-head {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 6px;
    font-size: 11.5px;
  }}
  .bar-lbl {{
    font-weight: 700;
    color: #0F172A;
    display: inline-flex;
    align-items: center;
    gap: 7px;
  }}
  .dot {{
    width: 8px; height: 8px; border-radius: 50%; display: inline-block;
  }}
  .bar-cnt {{ font-size: 11.5px; color: #0F172A; }}
  .bar-pct {{ color: #64748B; font-weight: 500; }}
  .track {{
    width: 100%; height: 4.5px; border-radius: 999px; background: #E2E8F0; overflow: hidden;
  }}
  .fill {{ height: 100%; border-radius: 999px; }}
  .donut-fg {{
    position: absolute;
    z-index: 2;
    width: 230px;
    height: 230px;
    display: flex;
    align-items: center;
    justify-content: center;
    pointer-events: none;
  }}
  .center-disc {{
    position: absolute;
    width: 152px;
    height: 152px;
    border-radius: 50%;
    background: #FFFFFF;
    border: 1.5px solid #E2E8F0;
    box-shadow: 0 8px 24px -8px rgba(15, 23, 42, 0.16);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    text-align: center;
    padding: 8px;
  }}
  .c-pct {{
    font-family: 'JetBrains Mono', monospace;
    font-size: 34px;
    font-weight: 700;
    color: {center_col};
    line-height: 1.0;
    letter-spacing: -1.2px;
  }}
  .c-frac {{
    font-size: 11px;
    font-weight: 800;
    color: #1E293B;
    margin-top: 4px;
  }}
  .c-scope {{
    font-size: 9.8px;
    color: #64748B;
    margin-top: 2px;
  }}
  .c-lead-pill {{
    margin-top: 6px;
    font-size: 9px;
    font-weight: 800;
    color: #047857;
    background: #ECFDF5;
    border: 1px solid #6EE7B7;
    border-radius: 999px;
    padding: 2.5px 8px;
    max-width: 136px;
    white-space: nowrap;
    overflow: hidden;
    text-overflow: ellipsis;
  }}
  .pill-grid {{
    margin-top: 14px;
    display: grid;
    grid-template-columns: repeat(3, minmax(0, 1fr));
    gap: 8px;
  }}
  .st-pill {{
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    border-radius: 10px;
    padding: 7px 8px;
    font-size: 10.8px;
    font-weight: 600;
    color: #334155;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 6px;
    white-space: nowrap;
  }}
  .st-pill-lead {{
    background: #ECFDF5;
    border: 1.5px solid #10B981;
    color: #065F46;
    font-weight: 800;
    box-shadow: 0 3px 10px -5px rgba(16, 185, 129, 0.35);
  }}
  .orb {{
    width: 9px; height: 9px; border-radius: 50%; flex-shrink: 0;
  }}
</style>
</head>
<body>
<div class="badge-card">
  <div class="card-title">💎 Pipeline Status ({tot:,} RFQs)</div>
  <div class="card-sub">Live commercial outcome distribution &amp; win share across <b>{n_hubs} Global Hubs</b>.</div>

  <div class="stage">
    <div class="bars-bg">
      {''.join(rows_html)}
    </div>
    <div class="donut-fg">
      <svg width="230" height="230" viewBox="0 0 230 230">
        {''.join(arcs_svg)}
      </svg>
      <div class="center-disc">
        <div class="c-pct">{win_rate}%</div>
        <div class="c-frac">{won_tot} / {decided_tot} Won</div>
        <div class="c-scope">Decided Win Rate</div>
        <div class="c-lead-pill">★ {lead_row_name.split(' (')[0]} ({lead_row_pct}%)</div>
      </div>
    </div>
  </div>

  <div class="pill-grid">
    {''.join(pills_html)}
  </div>
</div>
</body>
</html>"""


# ------------------------------------------------------------------------------
# 3. EXECUTIVE HEATMAP TABLE STYLERS (Clean Headers + Pastel Risk Scales)
# ------------------------------------------------------------------------------
def _heat_high_good(val: float, low: float, mid: float, high: float) -> str:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return ""
    if v >= high:
        return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
    if v >= mid:
        return "background-color: #ECFDF5; color: #047857; font-weight: 600;"
    if v >= low:
        return "background-color: #FEF3C7; color: #92400E; font-weight: 600;"
    return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"


def _heat_low_good(val: float, good: float, watch: float, bad: float) -> str:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return ""
    if v <= good:
        return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
    if v <= watch:
        return "background-color: #ECFDF5; color: #047857; font-weight: 600;"
    if v <= bad:
        return "background-color: #FEF3C7; color: #92400E; font-weight: 600;"
    return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"


def _heat_volume_blue(val: float, q50: float, q80: float) -> str:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return ""
    if v >= q80:
        return "background-color: #BAE6FD; color: #0C4A6E; font-weight: 700;"
    if v >= q50:
        return "background-color: #E0F2FE; color: #0369A1; font-weight: 600;"
    return "background-color: #F8FAFC; color: #334155;"


def style_pricing_heatmap(ref_df: pd.DataFrame, target_margin: float = 29.0):
    """Turn the Historical Repeat-Equipment Pricing Reference into an Executive Heatmap Table."""
    disp = ref_df.rename(columns={
        "Equipment_Line": "Equipment Line",
        "Equip_Code": "Code",
        "Supplier": "Supplier",
        "Historical_Quotes": "Quotes",
        "SAP_Baseline_Cost_EUR": "SAP Baseline",
        "Median_Quoted_Price_EUR": "Median Price",
        "Avg_Margin_Pct": "Avg Margin",
        "Avg_Lead_Weeks": "Lead Time",
        "Win_Rate_Pct": "Win Rate",
    }).copy()

    q50 = float(disp["Quotes"].median()) if not disp.empty else 5.0
    q80 = float(disp["Quotes"].quantile(0.80)) if not disp.empty else 10.0

    return (
        disp.style
        .format({
            "Quotes": "{:,.0f}",
            "SAP Baseline": "€{:,.0f}",
            "Median Price": "€{:,.0f}",
            "Avg Margin": "{:.1f}%",
            "Lead Time": "{:.1f}w",
            "Win Rate": "{:.1f}%",
        })
        .map(lambda v: _heat_volume_blue(v, q50, q80), subset=["Quotes"])
        .map(lambda v: _heat_high_good(v, target_margin - 3.5, target_margin - 1.0, target_margin + 0.5), subset=["Avg Margin"])
        .map(lambda v: _heat_low_good(v, 5.5, 7.5, 9.5), subset=["Lead Time"])
        .map(lambda v: _heat_high_good(v, 25.0, 38.0, 50.0), subset=["Win Rate"])
    )


def style_exception_heatmap(ledger_df: pd.DataFrame, target_margin: float = 29.0):
    """Turn the Commercial Data Quality & Exception Ledger into a Color-Coded Heatmap Table."""
    cols = [
        "RFQ_ID", "GQS_Hub", "Equipment_Line", "Supplier",
        "SAP_Ref_Unit_Cost_EUR", "Supplier_Unit_Cost_EUR",
        "Cost_Variance_Pct", "Gross_Margin_Pct", "Turnaround_Days", "Status", "SharePoint_File",
    ]
    disp = ledger_df[cols].rename(columns={
        "RFQ_ID": "RFQ ID",
        "GQS_Hub": "Hub",
        "Equipment_Line": "Equipment",
        "Supplier": "Supplier",
        "SAP_Ref_Unit_Cost_EUR": "SAP Cost",
        "Supplier_Unit_Cost_EUR": "Vendor Cost",
        "Cost_Variance_Pct": "Cost Var",
        "Gross_Margin_Pct": "Margin",
        "Turnaround_Days": "TAT",
        "Status": "Status",
        "SharePoint_File": "SharePoint File",
    }).copy()

    def _status_pill(val: str) -> str:
        s = str(val)
        if s == "Won":
            return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
        if "Lost" in s:
            return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"
        return "background-color: #E0F2FE; color: #0369A1; font-weight: 600;"

    return (
        disp.style
        .format({
            "SAP Cost": "€{:,.0f}",
            "Vendor Cost": "€{:,.0f}",
            "Cost Var": "{:+.1f}%",
            "Margin": "{:.1f}%",
            "TAT": "{:.1f}d",
        })
        .map(lambda v: _heat_low_good(v, 2.0, 5.0, 8.0), subset=["Cost Var"])
        .map(lambda v: _heat_high_good(v, 24.0, target_margin - 1.0, target_margin + 0.5), subset=["Margin"])
        .map(lambda v: _heat_low_good(v, 3.5, 5.0, 6.5), subset=["TAT"])
        .map(_status_pill, subset=["Status"])
    )


def style_adoption_heatmap(hub_df: pd.DataFrame):
    """Style Global GQS Hub Adoption Scorecard as an executive heatmap with zero column clipping."""
    disp = hub_df.copy()
    disp["Region_Scope"] = disp["Region_Scope"].replace({
        "EMEA & Africa/ME": "EMEA / MEA",
        "North America": "N. America",
        "South America (LATAM)": "LATAM",
        "APAC & Global Support": "APAC",
    })
    disp = disp.rename(columns={
        "GQS_Hub": "Hub",
        "Region_Scope": "Region",
        "Specialists_Trained": "Trained",
        "BI_Adoption_Pct": "BI Adopt",
        "SharePoint_Score_Pct": "SP Std",
        "Hours_Saved_Mo": "Saved/Mo",
        "Champion_Status": "Stage",
    })

    return (
        disp.style
        .format({
            "BI Adopt": "{:.1f}%",
            "SP Std": "{:.1f}%",
            "Saved/Mo": "{:,}h",
        })
        .map(lambda v: _heat_high_good(v, 80.0, 91.0, 95.0), subset=["BI Adopt", "SP Std"])
        .map(lambda v: _heat_volume_blue(v, 95.0, 125.0), subset=["Saved/Mo"])
    )


def style_ai_backlog_heatmap(use_cases_df: pd.DataFrame):
    """Style the Controlled AI Backlog & Governance Gates as a crisp full-width heatmap."""
    cols = ["Use_Case", "Target_Phase", "Value_Score", "Effort_Score", "Data_Readiness", "Risk_Level", "Control_Gate"]
    disp = use_cases_df[cols].rename(columns={
        "Use_Case": "AI Use Case",
        "Target_Phase": "Target Phase",
        "Value_Score": "Value",
        "Effort_Score": "Effort",
        "Data_Readiness": "Readiness",
        "Risk_Level": "Risk",
        "Control_Gate": "Human-in-the-Loop Control Gate",
    }).copy()

    def _risk_pill(val: str) -> str:
        s = str(val).strip().lower()
        if s == "low":
            return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
        if s == "medium":
            return "background-color: #FEF3C7; color: #92400E; font-weight: 700;"
        return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"

    return (
        disp.style
        .format({
            "Value": "{:.1f} / 10",
            "Effort": "{:.1f} / 10",
            "Readiness": "{:.1f} / 10",
        })
        .map(lambda v: _heat_high_good(v, 7.0, 8.2, 9.0), subset=["Value"])
        .map(lambda v: _heat_low_good(v, 3.0, 5.0, 7.0), subset=["Effort"])
        .map(lambda v: _heat_high_good(v, 6.0, 7.5, 8.8), subset=["Readiness"])
        .map(_risk_pill, subset=["Risk"])
    )
    """Style the Controlled AI Backlog & Governance Gates as a crisp full-width heatmap."""
    cols = ["Use_Case", "Target_Phase", "Value_Score", "Effort_Score", "Data_Readiness", "Risk_Level", "Control_Gate"]
    disp = use_cases_df[cols].rename(columns={
        "Use_Case": "AI Use Case",
        "Target_Phase": "Target Phase",
        "Value_Score": "Value",
        "Effort_Score": "Effort",
        "Data_Readiness": "Readiness",
        "Risk_Level": "Risk",
        "Control_Gate": "Human-in-the-Loop Control Gate",
    }).copy()

    def _risk_pill(val: str) -> str:
        s = str(val).strip().lower()
        if s == "low":
            return "background-color: #D1FAE5; color: #065F46; font-weight: 700;"
        if s == "medium":
            return "background-color: #FEF3C7; color: #92400E; font-weight: 700;"
        return "background-color: #FFE4E6; color: #9F1239; font-weight: 700;"

    return (
        disp.style
        .format({
            "Value": "{:.1f} / 10",
            "Effort": "{:.1f} / 10",
            "Readiness": "{:.1f} / 10",
        })
        .map(lambda v: _heat_high_good(v, 7.0, 8.2, 9.0), subset=["Value"])
        .map(lambda v: _heat_low_good(v, 3.0, 5.0, 7.0), subset=["Effort"])
        .map(lambda v: _heat_high_good(v, 6.0, 7.5, 8.8), subset=["Readiness"])
        .map(_risk_pill, subset=["Risk"])
    )
