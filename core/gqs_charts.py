"""
Executive Plotly Visualizations & Bento SVG Sparklines for the GQS Commercial Control Tower.

Includes:
  - build_sparkline_svg: Crisp lightweight inline SVG trend sparklines for Bento KPI cards
  - build_margin_sla_cockpit: Signature Soft-Glass stacked outcome bars + Margin % spline wave
  - build_win_loss_trend: Quarterly Win/Loss volume breakdown + Decided Win Rate % trajectory
  - build_turnaround_runway: Current vs. AI-Assisted Turnaround dumbbell against 5.0d SLA
  - build_cost_variance_pareto: 80/20 Supplier Cost Overrun Pareto vs. SAP baseline
  - build_excellence_radar: Transparent 4-Pillar GQS Commercial Excellence Radar
  - build_ai_priority_matrix: Business Value vs. Effort AI Use-Case Prioritization Matrix
  - build_adoption_progress_chart: SharePoint Compliance % & Monthly Hours Saved progression
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots


PALETTE = {
    "ink": "#0F172A",
    "navy": "#1E293B",
    "slate": "#475569",
    "muted": "#64748B",
    "grid": "#F1F5F9",
    "cyan": "#06B6D4",
    "cyan_deep": "#0891B2",
    "cyan_dark": "#0E7490",
    "blue": "#2F5CA8",
    "blue_light": "#5EAEEB",
    "emerald": "#10B981",
    "mint": "#059669",
    "violet": "#6D54CE",
    "copper": "#D97706",
    "amber": "#EA580C",
    "coral": "#E11D48",
}

FONT_FAMILY = "'Plus Jakarta Sans', Inter, 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"

# Soft-Glass Stacked Bar Palette (signature Executive Cockpit aesthetic)
COCKPIT_BUCKETS = [
    ("Won (Repeat)",     "rgba(6, 182, 212, 0.52)",   "#164E63"),
    ("Won (ETO)",        "rgba(16, 185, 129, 0.44)",  "#064E3B"),
    ("In Review",        "rgba(234, 179, 8, 0.45)",   "#713F12"),
    ("Quoted - Open",    "rgba(234, 88, 12, 0.46)",   "#7C2D12"),
    ("Lost - Lead Time", "rgba(251, 146, 60, 0.42)",  "#7C2D12"),
    ("Lost - Price",     "rgba(239, 68, 68, 0.50)",   "#991B1B"),
]

PRODUCT_FAMILY_MAP = {
    "SAG Mill Liners": ("GRINDING MILLS", 0),
    "Ball Mill Pinion Kits": ("GRINDING MILLS", 1),
    "Regrind Mill Seals": ("GRINDING MILLS", 2),
    "HPGR Roll Assemblies": ("COMMINUTION", 3),
    "Crusher Wear Parts": ("COMMINUTION", 4),
    "Slurry Pump Spares": ("FLUID HANDLING", 5),
}


def build_sparkline_svg(
    values: list[float],
    stroke: str = "#0891B2",
    fill: str = "rgba(8, 145, 178, 0.14)",
    width: int = 86,
    height: int = 28,
) -> str:
    """Render a crisp, ultra-lightweight inline SVG sparkline with area fill and endpoint marker."""
    clean = [float(v) for v in values if v is not None and not np.isnan(v)]
    if len(clean) < 2:
        clean = [50.0, 50.0]

    vmin, vmax = min(clean), max(clean)
    span = (vmax - vmin) if (vmax - vmin) > 1e-6 else 1.0
    pad_x, pad_y = 4.0, 4.0
    usable_w = width - 2 * pad_x
    usable_h = height - 2 * pad_y

    pts: list[tuple[float, float]] = []
    n = len(clean)
    for i, v in enumerate(clean):
        x = pad_x + (usable_w * i / max(1, n - 1))
        y = height - pad_y - ((v - vmin) / span) * usable_h
        pts.append((round(x, 1), round(y, 1)))

    line_str = " ".join(f"{x},{y}" for x, y in pts)
    area_str = f"{pts[0][0]},{height - 1} {line_str} {pts[-1][0]},{height - 1}"
    lx, ly = pts[-1]

    return (
        f'<svg width="{width}" height="{height}" viewBox="0 0 {width} {height}" '
        f'style="display:block;overflow:visible;" aria-hidden="true">'
        f'<polygon points="{area_str}" fill="{fill}" />'
        f'<polyline fill="none" stroke="{stroke}" stroke-width="2" stroke-linecap="round" '
        f'stroke-linejoin="round" points="{line_str}" />'
        f'<circle cx="{lx}" cy="{ly}" r="2.8" fill="{stroke}" stroke="#FFFFFF" stroke-width="1.2" />'
        f'</svg>'
    )


def _margin_tier_style(margin_pct: float, target_margin: float) -> tuple[str, str, str, str]:
    """Consistent Executive Turquoise / Amber / Rose tier styling."""
    if margin_pct >= target_margin:
        return "#0891B2", "#ECFEFF", "#A5F3FC", "ON TRACK"
    if margin_pct >= target_margin - 2.0:
        return "#D97706", "#FFFBEB", "#FDE68A", "WATCH"
    return "#E11D48", "#FFF1F2", "#FECDD3", "AT RISK"


def _base_layout(height: int, margin: dict | None = None) -> dict:
    return dict(
        template="plotly_white",
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family=FONT_FAMILY, color=PALETTE["ink"], size=11.5),
        height=height,
        margin=margin or dict(l=20, r=20, t=54, b=32),
        hoverlabel=dict(
            bgcolor="#0F172A",
            bordercolor="#06B6D4",
            font=dict(family=FONT_FAMILY, size=12, color="#F8FAFC"),
        ),
    )


def build_margin_sla_cockpit(df: pd.DataFrame, target_margin: float = 29.0, height: int = 445) -> go.Figure:
    """
    Modern 2-Panel Synchronized Executive Commercial Cockpit:
      - Left Panel: Layered Bullet Bars showing Total Quoted Pipeline (€M) vs. Won Revenue (€M)
      - Right Panel: Diverging Margin Variance Lollipop vs. Target Benchmark (%)
      Zero overlapping labels, zero dual-axis clutter, reacts live to What-If Cost Shock sliders.
    """
    if df.empty:
        return go.Figure()

    work = df.copy()
    work["Won_EUR"] = np.where(work["Status"] == "Won", work["Total_Quote_EUR"], 0.0)

    agg = (
        work.groupby("Equipment_Line", as_index=False)
        .agg(
            Equip_Code=("Equip_Code", "first"),
            Total_Quotes=("RFQ_ID", "count"),
            Pipeline_MEUR=("Total_Quote_EUR", lambda s: s.sum() / 1e6),
            Won_MEUR=("Won_EUR", lambda s: s.sum() / 1e6),
            Avg_Margin=("Gross_Margin_Pct", "mean"),
            Avg_TAT=("Turnaround_Days", "mean"),
        )
        .sort_values("Pipeline_MEUR", ascending=True)  # ascending so largest appears at TOP
        .reset_index(drop=True)
    )
    agg["Margin_Delta"] = (agg["Avg_Margin"] - target_margin).round(1)
    agg["Win_Share_Pct"] = np.where(
        agg["Pipeline_MEUR"] > 0, (agg["Won_MEUR"] / agg["Pipeline_MEUR"] * 100.0).round(0), 0.0
    )

    y_idx = list(range(len(agg)))
    y_labels = [
        f"<b>{r['Equipment_Line']}</b><br>"
        f"<span style='color:#64748B;font-size:10.5px;'>{r['Equip_Code']} · {int(r['Total_Quotes'])} RFQs · {r['Avg_TAT']:.1f}d TAT</span>"
        for _, r in agg.iterrows()
    ]

    fig = make_subplots(
        rows=1,
        cols=2,
        shared_yaxes=True,
        horizontal_spacing=0.07,
        column_widths=[0.50, 0.50],
        subplot_titles=(
            "<b>QUOTED PIPELINE VS. WON VALUE (€M)</b>",
            f"<b>GROSS MARGIN % VS. {target_margin:.0f}% TARGET</b>",
        ),
    )

    # ── LEFT PANEL: LAYERED PIPELINE vs WON BULLET BARS ──────────────────────
    max_pipe = max(float(agg["Pipeline_MEUR"].max()), 1.0)

    fig.add_trace(
        go.Bar(
            name="Total Quoted Pipeline (€M)",
            y=y_idx,
            x=agg["Pipeline_MEUR"].round(2).tolist(),
            orientation="h",
            width=0.58,
            marker=dict(
                color="rgba(49, 76, 168, 0.20)",
                line=dict(color="rgba(49, 76, 168, 0.38)", width=1.1),
                cornerradius=6,
            ),
            text=[
                f" <b>€{p:.1f}M</b> <span style='color:#0E7490;font-size:10.5px;'>(€{w:.1f}M won)</span>"
                for p, w in zip(agg["Pipeline_MEUR"], agg["Won_MEUR"])
            ],
            textposition="outside",
            cliponaxis=False,
            textfont=dict(size=11.5, color=PALETTE["ink"], family=FONT_FAMILY),
            customdata=agg[["Equipment_Line", "Total_Quotes", "Won_MEUR", "Win_Share_Pct"]].values.tolist(),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Total Pipeline: <b>€%{x:.2f}M</b> (%{customdata[1]} RFQs)<br>"
                "Won Value: <b>€%{customdata[2]:.2f}M</b> (%{customdata[3]:.0f}% of € value)<extra></extra>"
            ),
        ),
        row=1,
        col=1,
    )

    fig.add_trace(
        go.Bar(
            name="Won Commercial Value (€M)",
            y=y_idx,
            x=agg["Won_MEUR"].round(2).tolist(),
            orientation="h",
            width=0.34,
            marker=dict(color="#0891B2", line=dict(width=0), cornerradius=5),
            customdata=agg[["Equipment_Line"]].values.tolist(),
            hoverinfo="skip",
        ),
        row=1,
        col=1,
    )

    # ── RIGHT PANEL: DIVERGING MARGIN VARIANCE LOLLIPOP ──────────────────────
    min_m = min(float(agg["Avg_Margin"].min()), target_margin - 4.0)
    max_m = max(float(agg["Avg_Margin"].max()), target_margin + 4.0)
    x2_min = max(0.0, min_m - 6.8)
    x2_max = min(50.0, max_m + 7.2)

    # Subtle target performance zones
    fig.add_vrect(
        x0=target_margin, x1=x2_max, fillcolor="rgba(16, 185, 129, 0.06)",
        line_width=0, layer="below", row=1, col=2,
    )
    fig.add_vrect(
        x0=x2_min, x1=max(x2_min, target_margin - 2.0), fillcolor="rgba(225, 29, 72, 0.035)",
        line_width=0, layer="below", row=1, col=2,
    )
    fig.add_vline(
        x=target_margin, line_dash="dash", line_color="#314CA8", line_width=1.8, row=1, col=2,
    )

    tier_cols = [_margin_tier_style(m, target_margin)[0] for m in agg["Avg_Margin"]]
    # Use clean emerald for on-track lollipop stems
    stem_cols = [
        "#10B981" if m >= target_margin else ("#F59E0B" if m >= target_margin - 2.0 else "#E11D48")
        for m in agg["Avg_Margin"]
    ]

    # Horizontal stems anchored at target_margin
    fig.add_trace(
        go.Bar(
            name="Margin Gap vs. Target",
            y=y_idx,
            x=agg["Margin_Delta"].tolist(),
            base=[target_margin] * len(agg),
            orientation="h",
            width=0.14,
            marker=dict(color=stem_cols, opacity=0.82, cornerradius=4),
            hoverinfo="skip",
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    # Crisp lollipop endpoint dots
    fig.add_trace(
        go.Scatter(
            name="Avg Gross Margin %",
            y=y_idx,
            x=agg["Avg_Margin"].round(1).tolist(),
            mode="markers",
            marker=dict(size=15, color=stem_cols, line=dict(color="#FFFFFF", width=2.4)),
            customdata=agg[["Equipment_Line", "Margin_Delta", "Pipeline_MEUR"]].values.tolist(),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Avg Gross Margin: <b>%{x:.1f}%</b> (<b>%{customdata[1]:+.1f} pts</b> vs Target)<br>"
                "Pipeline: <b>€%{customdata[2]:.2f}M</b><extra></extra>"
            ),
            showlegend=False,
        ),
        row=1,
        col=2,
    )

    # Smart non-overlapping value pills placed AWAY from the vertical Target line
    for xi, (m_val, d_val, scol) in enumerate(zip(agg["Avg_Margin"], agg["Margin_Delta"], stem_cols)):
        is_above = d_val >= 0
        bg_c = "#ECFDF5" if m_val >= target_margin else ("#FFFBEB" if m_val >= target_margin - 2.0 else "#FFF1F2")
        bd_c = "#A7F3D0" if m_val >= target_margin else ("#FDE68A" if m_val >= target_margin - 2.0 else "#FECDD3")
        txt_c = "#047857" if m_val >= target_margin else ("#B45309" if m_val >= target_margin - 2.0 else "#BE123C")
        fig.add_annotation(
            x=float(m_val),
            y=xi,
            xref="x2",
            yref="y2",
            xanchor="left" if is_above else "right",
            xshift=13 if is_above else -13,
            text=f"<b>{m_val:.1f}%</b> <span style='font-size:10px;'>({d_val:+.1f})</span>",
            showarrow=False,
            font=dict(size=11, color=txt_c, family=FONT_FAMILY),
            bgcolor=bg_c,
            bordercolor=bd_c,
            borderwidth=1.2,
            borderpad=4,
        )

    # Clean subplot header styling
    for ann in fig.layout.annotations:
        if "QUOTED PIPELINE" in ann.text or "GROSS MARGIN" in ann.text:
            ann.font = dict(size=11, color="#475569", family=FONT_FAMILY)
            ann.yshift = 8

    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=14, r=24, t=64, b=34)),
        barmode="overlay",
        hovermode="closest",
        legend=dict(
            orientation="h", yanchor="bottom", y=1.08, xanchor="left", x=0.0,
            font=dict(size=11, color="#334155"),
            bgcolor="rgba(255,255,255,0.92)", bordercolor="#E2E8F0", borderwidth=1,
        ),
        yaxis=dict(
            tickmode="array",
            tickvals=y_idx,
            ticktext=y_labels,
            showgrid=False,
            zeroline=False,
            tickfont=dict(size=11.5, color=PALETTE["ink"], family=FONT_FAMILY),
        ),
        xaxis=dict(
            title=dict(text="Commercial Value (€ Millions)", font=dict(size=10.5, color="#64748B")),
            range=[0, max_pipe * 1.44],
            showgrid=True,
            gridcolor=PALETTE["grid"],
            zeroline=True,
            zerolinecolor="#CBD5E1",
            ticksuffix="M",
            tickprefix="€",
            tickfont=dict(size=10.5, color="#475569"),
        ),
        xaxis2=dict(
            title=dict(text=f"Gross Margin % (Dashed Line = {target_margin:.0f}% Target)", font=dict(size=10.5, color="#64748B")),
            range=[x2_min, x2_max],
            showgrid=True,
            gridcolor=PALETTE["grid"],
            zeroline=False,
            ticksuffix="%",
            tickfont=dict(size=10.5, color="#475569"),
        ),
        yaxis2=dict(showgrid=False, zeroline=False, showticklabels=False),
    )
    return fig

def build_win_loss_trend(df: pd.DataFrame, height: int = 415) -> go.Figure:
    """
    Quarterly Win/Loss Outcome Trend & Loss-Driver Diagnostics:
      - Stacked Soft-Glass bars (Won, Lost - Price, Lost - Lead Time, Open / In Review)
      - Smooth Decided Win Rate % trajectory spline overlaid on secondary axis
      - Top-right Loss-Driver split summary pill (Price vs. Lead Time)
    """
    if df.empty:
        return go.Figure()

    work = df.copy()
    work["WL_Group"] = work["Status"].replace({"In Review": "Open / Review", "Quoted - Open": "Open / Review"})
    q_order = sorted(work["Quarter"].unique().tolist())

    piv = work.groupby(["Quarter", "WL_Group"]).size().unstack(fill_value=0).reindex(q_order, fill_value=0)
    for col in ("Won", "Lost - Price", "Lost - Lead Time", "Open / Review"):
        if col not in piv.columns:
            piv[col] = 0

    decided_tot = (piv["Won"] + piv["Lost - Price"] + piv["Lost - Lead Time"]).replace(0, np.nan)
    win_rates = ((piv["Won"] / decided_tot) * 100.0).fillna(0.0).round(1).tolist()

    total_lost_price = int(piv["Lost - Price"].sum())
    total_lost_lead = int(piv["Lost - Lead Time"].sum())
    tot_lost = max(1, total_lost_price + total_lost_lead)
    price_share = round(total_lost_price / tot_lost * 100.0)
    lead_share = 100 - price_share

    fig = go.Figure()
    series_spec = [
        ("Won", "rgba(16, 185, 129, 0.56)", "#064E3B"),
        ("Lost - Price", "rgba(239, 68, 68, 0.52)", "#991B1B"),
        ("Lost - Lead Time", "rgba(245, 158, 11, 0.50)", "#78350F"),
        ("Open / Review", "rgba(148, 163, 184, 0.36)", "#334155"),
    ]
    for name, fill_c, txt_c in series_spec:
        vals = piv[name].values.astype(int)
        fig.add_trace(
            go.Bar(
                name=name,
                x=q_order,
                y=vals,
                width=0.46,
                marker=dict(color=fill_c, line=dict(color="#FFFFFF", width=1.2)),
                text=[f"<b>{v}</b>" if v >= 4 else "" for v in vals],
                textposition="inside",
                insidetextanchor="middle",
                textfont=dict(size=11, color=txt_c, family=FONT_FAMILY),
                hovertemplate=f"<b>%{{x}}</b> · {name}: <b>%{{y}} RFQs</b><extra></extra>",
            )
        )

    fig.add_trace(
        go.Scatter(
            name="Decided Win Rate %",
            x=q_order,
            y=win_rates,
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#0F172A", width=3.2, shape="spline", smoothing=0.65),
            marker=dict(size=10, color="#0891B2", line=dict(color="#FFFFFF", width=2.2)),
            hovertemplate="<b>%{x}</b> · Decided Win Rate: <b>%{y:.1f}%</b><extra></extra>",
        )
    )

    for qx, wr in zip(q_order, win_rates):
        fig.add_annotation(
            x=qx, y=wr, xref="x", yref="y2", yshift=18,
            text=f"<b>{wr:.1f}%</b>", showarrow=False,
            font=dict(size=11, color="#0E7490", family=FONT_FAMILY),
            bgcolor="#ECFEFF", bordercolor="#A5F3FC", borderwidth=1.2, borderpad=4,
        )

    fig.add_annotation(
        xref="paper", yref="paper", x=0.99, y=1.15,
        text=(
            f"<span style='font-size:9.5px; font-weight:800; color:#BE123C;'>LOSS ROOT CAUSE SPLIT</span><br>"
            f"<span style='font-size:12.5px; font-weight:800; color:#0F172A;'>{price_share}% Price</span> "
            f"<span style='font-size:11px; color:#64748B;'>vs.</span> "
            f"<span style='font-size:12.5px; font-weight:800; color:#B45309;'>{lead_share}% Lead Time</span>"
        ),
        showarrow=False, align="right",
        bgcolor="#FFF1F2", bordercolor="#FECDD3", borderwidth=1.2, borderpad=6,
    )

    max_vol = max(int(piv.sum(axis=1).max()), 10)
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=52, r=52, t=74, b=32)),
        barmode="stack",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(showgrid=False, linecolor="#CBD5E1", tickfont=dict(size=11.5, color="#0F172A")),
        yaxis=dict(title="Quotation Volume (RFQs)", range=[0, max_vol * 1.32], showgrid=True, gridcolor=PALETTE["grid"]),
        yaxis2=dict(
            title="Decided Win Rate (%)", overlaying="y", side="right",
            range=[0, 88], ticksuffix="%", showgrid=False, tickfont=dict(color="#0E7490"),
        ),
    )
    return fig


def build_turnaround_runway(df: pd.DataFrame, ai_reduction_pct: float = 35.0, height: int = 400) -> go.Figure:
    """
    Dumbbell Runway: Current Avg Quote Turnaround (Days) vs. AI-Assisted Turnaround
    against the 5.0-Day GQS Commercial SLA Target.
    """
    if df.empty:
        return go.Figure()

    agg = (
        df.groupby(["Equipment_Line", "Quote_Type"], as_index=False)
        .agg(Current_TAT=("Turnaround_Days", "mean"), Quotes=("RFQ_ID", "count"))
    )
    agg["Label"] = (
        agg["Equipment_Line"]
        + " · "
        + agg["Quote_Type"].replace({"ETO Custom": "ETO", "Repeat Equipment": "Repeat"})
    )
    agg["AI_TAT"] = (agg["Current_TAT"] * (1.0 - ai_reduction_pct / 100.0)).clip(lower=1.0).round(1)
    agg["Current_TAT"] = agg["Current_TAT"].round(1)
    agg = agg.sort_values("Current_TAT", ascending=True).tail(10).reset_index(drop=True)

    y_idx = list(range(len(agg)))
    fig = go.Figure()
    fig.add_vrect(x0=0, x1=5.0, fillcolor="rgba(16, 185, 129, 0.07)", line_width=0, layer="below")
    fig.add_vline(
        x=5.0, line_dash="dash", line_color=PALETTE["emerald"], line_width=1.8,
        annotation_text="<b>5.0d SLA Target</b>", annotation_position="top right",
        annotation_font=dict(size=10, color="#047857"),
    )

    for i, r in agg.iterrows():
        fig.add_shape(
            type="line", x0=float(r["AI_TAT"]), x1=float(r["Current_TAT"]), y0=i, y1=i,
            line=dict(color="#93C5FD", width=3.5), layer="below",
        )

    fig.add_trace(
        go.Scatter(
            name=f"AI-Assisted TAT (−{ai_reduction_pct:.0f}%)",
            x=agg["AI_TAT"].tolist(), y=y_idx, mode="markers+text",
            marker=dict(size=13, color=PALETTE["emerald"], line=dict(color="#FFFFFF", width=2)),
            text=[f"<b>{v:.1f}d</b>" for v in agg["AI_TAT"]],
            textposition="middle left", textfont=dict(size=10, color="#047857"),
            hovertemplate="<b>%{customdata}</b><br>AI-Assisted Turnaround: <b>%{x:.1f} days</b><extra></extra>",
            customdata=agg["Label"].tolist(),
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Current Avg TAT (Days)",
            x=agg["Current_TAT"].tolist(), y=y_idx, mode="markers+text",
            marker=dict(
                size=13,
                color=[PALETTE["coral"] if v > 5.0 else PALETTE["cyan_deep"] for v in agg["Current_TAT"]],
                line=dict(color="#FFFFFF", width=2),
            ),
            text=[f"<b>{v:.1f}d</b>" for v in agg["Current_TAT"]],
            textposition="middle right", textfont=dict(size=10, color=PALETTE["ink"]),
            hovertemplate="<b>%{customdata}</b><br>Current Turnaround: <b>%{x:.1f} days</b><extra></extra>",
            customdata=agg["Label"].tolist(),
        )
    )

    max_x = max(float(agg["Current_TAT"].max()) + 1.8, 8.5)
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=12, r=34, t=54, b=30)),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(title="Quotation Turnaround Time (Business Days)", range=[0, max_x], showgrid=True, gridcolor=PALETTE["grid"], zeroline=False),
        yaxis=dict(tickmode="array", tickvals=y_idx, ticktext=agg["Label"].tolist(), showgrid=False, tickfont=dict(size=10.8)),
    )
    return fig


def build_cost_variance_pareto(df: pd.DataFrame, height: int = 390) -> go.Figure:
    """80/20 Pareto identifying top suppliers driving supplier-cost overrun exceptions."""
    if df.empty:
        return go.Figure()

    over_df = df[df["Cost_Variance_Pct"] > 4.0].copy()
    if over_df.empty:
        over_df = df.copy()

    over_df["Cost_Overrun_EUR"] = np.maximum(
        0.0, (over_df["Supplier_Unit_Cost_EUR"] - over_df["SAP_Ref_Unit_Cost_EUR"]) * over_df["Qty"]
    )
    agg = (
        over_df.groupby("Supplier", as_index=False)
        .agg(Overrun_kEUR=("Cost_Overrun_EUR", lambda s: s.sum() / 1e3), Avg_Var=("Cost_Variance_Pct", "mean"), Quotes=("RFQ_ID", "count"))
        .sort_values("Overrun_kEUR", ascending=False)
        .reset_index(drop=True)
    )
    tot = max(float(agg["Overrun_kEUR"].sum()), 1.0)
    agg["Cum_Pct"] = (agg["Overrun_kEUR"].cumsum() / tot * 100.0).round(1)

    cut_idx = next((i for i, v in enumerate(agg["Cum_Pct"]) if v >= 80.0), len(agg) - 1)
    colors_bar = ["rgba(225, 29, 72, 0.62)" if i <= cut_idx else "rgba(148, 163, 184, 0.42)" for i in range(len(agg))]

    fig = go.Figure()
    fig.add_vrect(x0=-0.45, x1=cut_idx + 0.45, fillcolor="rgba(225, 29, 72, 0.04)", line_width=0, layer="below")
    fig.add_hline(
        y=80.0, yref="y2", line_dash="dash", line_color=PALETTE["cyan_deep"], line_width=1.4,
        annotation_text="<b>80% Vital Few</b>", annotation_position="top right",
        annotation_font=dict(size=10, color=PALETTE["cyan_dark"]),
    )

    fig.add_trace(
        go.Bar(
            name="Cost Overrun (k EUR)",
            x=agg["Supplier"].tolist(), y=agg["Overrun_kEUR"].round(1).tolist(),
            marker=dict(color=colors_bar, line=dict(color="#FFFFFF", width=1.0), cornerradius=5),
            text=[f"<b>€{v:.0f}k</b>" for v in agg["Overrun_kEUR"]],
            textposition="outside", textfont=dict(size=10, color=PALETTE["ink"]),
            hovertemplate="<b>%{x}</b><br>Overrun vs SAP: <b>EUR %{y:,.1f}k</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Cumulative Share %",
            x=agg["Supplier"].tolist(), y=agg["Cum_Pct"].tolist(), yaxis="y2",
            mode="lines+markers",
            line=dict(color=PALETTE["cyan_deep"], width=2.8, shape="spline", smoothing=0.35),
            marker=dict(size=8, color="#FFFFFF", line=dict(color=PALETTE["cyan_deep"], width=2.2)),
            hovertemplate="<b>%{x}</b><br>Cumulative Impact: <b>%{y:.1f}%</b><extra></extra>",
        )
    )

    max_b = max(float(agg["Overrun_kEUR"].max()), 10.0)
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=48, r=48, t=54, b=54)),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(showgrid=False, tickangle=-22, tickfont=dict(size=10.5)),
        yaxis=dict(title="Cost Overrun vs SAP (k EUR)", range=[0, max_b * 1.42], showgrid=False),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 114], ticksuffix="%", showgrid=False),
    )
    return fig


def build_excellence_radar(
    pillars: dict[str, float],
    targets: dict[str, float],
    notes: dict[str, str] | None = None,
    height: int = 345,
) -> go.Figure:
    """4-Pillar Commercial GQS Excellence Radar with transparent tooltips & benchmark overlay."""
    names = list(pillars.keys())
    vals = [float(pillars[k]) for k in names]
    tgts = [float(targets.get(k, 85.0)) for k in names]
    note_list = [notes.get(k, f"Score: {pillars[k]:.1f}% vs Target {targets.get(k, 85.0):.0f}%") for k in names] if notes else [
        f"Score: {pillars[k]:.1f}% vs Target {targets.get(k, 85.0):.0f}%" for k in names
    ]

    labels = [f"<b>{k}</b><br><span style='color:#0891B2;'>{pillars[k]:.1f}%</span>" for k in names]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=tgts + [tgts[0]],
            theta=labels + [labels[0]],
            mode="lines",
            name="GQS Target",
            line=dict(color="#94A3B8", width=1.8, dash="dot"),
            hoverinfo="skip",
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=vals + [vals[0]],
            theta=labels + [labels[0]],
            mode="lines+markers",
            name="Current Score",
            fill="toself",
            fillcolor="rgba(6, 182, 212, 0.16)",
            line=dict(color=PALETTE["cyan_deep"], width=3.0),
            marker=dict(
                size=9,
                color=[PALETTE["cyan_deep"] if v >= t else PALETTE["coral"] for v, t in zip(vals, tgts)]
                + [PALETTE["cyan_deep"] if vals[0] >= tgts[0] else PALETTE["coral"]],
                line=dict(color="#FFFFFF", width=2),
            ),
            customdata=note_list + [note_list[0]],
            hovertemplate="<b>%{customdata}</b><extra></extra>",
        )
    )
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=66, r=66, t=44, b=26)),
        legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="center", x=0.5, font=dict(size=10.5)),
        polar=dict(
            bgcolor="rgba(248, 250, 252, 0.72)",
            radialaxis=dict(visible=True, range=[0, 105], tickvals=[25, 50, 75, 100], gridcolor="#E2E8F0", tickfont=dict(size=9)),
            angularaxis=dict(tickfont=dict(size=10.5, color=PALETTE["ink"]), gridcolor="#E2E8F0"),
        ),
    )
    return fig


def build_ai_priority_matrix(use_cases_df: pd.DataFrame, height: int = 400) -> go.Figure:
    """Business Value vs. Implementation Effort matrix sized by Data Readiness & colored by Risk."""
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, x1=5.0, y0=5.5, y1=11.1, fillcolor="rgba(16, 185, 129, 0.07)", line_width=0, layer="below")
    fig.add_shape(type="rect", x0=5.0, x1=10.5, y0=5.5, y1=11.1, fillcolor="rgba(6, 182, 212, 0.05)", line_width=0, layer="below")
    fig.add_vline(x=5.0, line_dash="dot", line_color="#CBD5E1")
    fig.add_hline(y=5.5, line_dash="dot", line_color="#CBD5E1")

    fig.add_annotation(
        x=0.25, y=10.72, xanchor="left",
        text="<b>⚡ PHASE 1 · QUICK WINS (HIGH VALUE / LOW EFFORT)</b>",
        showarrow=False, font=dict(size=10, color="#047857"),
        bgcolor="rgba(236, 253, 245, 0.9)", borderpad=4,
    )
    fig.add_annotation(
        x=10.25, y=10.72, xanchor="right",
        text="<b>🎯 PHASE 2 · STRATEGIC AI AGENTS</b>",
        showarrow=False, font=dict(size=10, color=PALETTE["cyan_dark"]),
        bgcolor="rgba(236, 254, 255, 0.9)", borderpad=4,
    )

    risk_col = {"Low": PALETTE["emerald"], "Medium": PALETTE["copper"], "High": PALETTE["coral"]}
    pos_map = {
        "PDF Quote Parser": "top center",
        "Repeat Price Lookup": "middle right",
        "SharePoint Tagger": "bottom center",
        "AI Triage Copilot": "top center",
        "Win-Prob Optimizer": "top center",
    }
    text_positions = [pos_map.get(n, "top center") for n in use_cases_df["Short_Name"]]

    fig.add_trace(
        go.Scatter(
            x=use_cases_df["Effort_Score"].tolist(),
            y=use_cases_df["Value_Score"].tolist(),
            mode="markers+text",
            text=[f"<b>{n}</b>" for n in use_cases_df["Short_Name"]],
            textposition=text_positions,
            textfont=dict(size=11, color=PALETTE["ink"]),
            marker=dict(
                size=[float(r) * 3.9 for r in use_cases_df["Data_Readiness"]],
                color=[risk_col.get(rk, PALETTE["cyan_deep"]) for rk in use_cases_df["Risk_Level"]],
                opacity=0.88,
                line=dict(color="#FFFFFF", width=2.2),
            ),
            customdata=use_cases_df[["Use_Case", "Data_Readiness", "Risk_Level", "Control_Gate"]].values.tolist(),
            hovertemplate=(
                "<b>%{customdata[0]}</b><br>"
                "Business Value: <b>%{y}/10</b> · Effort: <b>%{x}/10</b><br>"
                "Data Readiness: <b>%{customdata[1]}/10</b> · Risk: <b>%{customdata[2]}</b><br>"
                "Control Gate: <b>%{customdata[3]}</b><extra></extra>"
            ),
            showlegend=False,
        )
    )
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=48, r=28, t=22, b=42)),
        xaxis=dict(title="Implementation Effort (1 = Weeks, 10 = Multi-Quarter)", range=[0, 10.6], showgrid=True, gridcolor=PALETTE["grid"]),
        yaxis=dict(title="Commercial Value Impact (1–10)", range=[4.0, 11.3], showgrid=True, gridcolor=PALETTE["grid"]),
    )
    return fig

def build_adoption_progress_chart(quarterly_df: pd.DataFrame, height: int = 365) -> go.Figure:
    """
    User Adoption & Enablement Impact Tracker (Q1 -> Q4):
      - Bars (y1): Monthly Commercial Hours Saved via Automation across Global GQS Hubs
      - Lines (y2): ETO SharePoint Naming Compliance % & Active BI Adoption %
    """
    if quarterly_df.empty:
        return go.Figure()

    fig = go.Figure()
    fig.add_trace(
        go.Bar(
            name="Hours Saved / Month",
            x=quarterly_df["Quarter"].tolist(),
            y=quarterly_df["Hours_Saved_Monthly"].tolist(),
            width=0.44,
            marker=dict(color="rgba(8, 145, 178, 0.24)", line=dict(color="#0891B2", width=1.4), cornerradius=6),
            text=[f"<b>{int(h)}h</b>" for h in quarterly_df["Hours_Saved_Monthly"]],
            textposition="inside",
            insidetextanchor="end",
            textfont=dict(size=11, color="#0E7490"),
            customdata=quarterly_df["Milestone"].tolist(),
            hovertemplate="<b>%{x}</b> (%{customdata})<br>Automation Hours Saved: <b>%{y} hrs/mo</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            name="SharePoint Compliance %",
            x=quarterly_df["Quarter"].tolist(),
            y=quarterly_df["SharePoint_Compliance_Pct"].tolist(),
            yaxis="y2",
            mode="lines+markers+text",
            line=dict(color="#10B981", width=3.2, shape="spline", smoothing=0.6),
            marker=dict(size=9, color="#10B981", line=dict(color="#FFFFFF", width=2)),
            text=[f"<b>{v:.0f}%</b>" for v in quarterly_df["SharePoint_Compliance_Pct"]],
            textposition="top center",
            textfont=dict(size=10.5, color="#047857"),
            hovertemplate="<b>%{x}</b> · SharePoint Compliance: <b>%{y:.1f}%</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Active GQS BI Adoption %",
            x=quarterly_df["Quarter"].tolist(),
            y=quarterly_df["Active_BI_Users_Pct"].tolist(),
            yaxis="y2",
            mode="lines+markers",
            line=dict(color="#D97706", width=2.6, dash="dot", shape="spline", smoothing=0.6),
            marker=dict(size=8, color="#D97706", line=dict(color="#FFFFFF", width=2)),
            hovertemplate="<b>%{x}</b> · Active BI Adoption: <b>%{y:.1f}%</b><extra></extra>",
        )
    )

    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=48, r=48, t=54, b=30)),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=10.8)),
        xaxis=dict(showgrid=False, linecolor="#CBD5E1"),
        yaxis=dict(title="Commercial Hours Saved / Mo", range=[0, 520], showgrid=True, gridcolor=PALETTE["grid"]),
        yaxis2=dict(
            title="Compliance & Adoption (%)", overlaying="y", side="right",
            range=[40, 108], tickvals=[40, 55, 70, 85, 100], ticksuffix="%", showgrid=False,
        ),
    )
    return fig
