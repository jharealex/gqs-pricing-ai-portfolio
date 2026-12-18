"""
Executive Plotly Visualizations for the GQS Pricing & AI Enablement Control Tower.

Follows a clean Light Executive Bento aesthetic (Royal Cobalt, Mint-Emerald, Violet,
and Soft Coral; gridlines minimized; rich unified hover cards).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import plotly.graph_objects as go


PALETTE = {
    "ink": "#0F172A",
    "navy": "#1E293B",
    "slate": "#475569",
    "muted": "#64748B",
    "grid": "#F1F5F9",
    "blue": "#2F5CA8",
    "blue_light": "#5EAEEB",
    "emerald": "#10B981",
    "mint": "#43A68A",
    "violet": "#6D54CE",
    "amber": "#F59E0B",
    "coral": "#E11D48",
    "coral_soft": "#E27C78",
}

FONT_FAMILY = "Inter, 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"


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


def build_margin_sla_cockpit(df: pd.DataFrame, target_margin: float = 29.0, height: int = 440) -> go.Figure:
    """
    Executive Cockpit: Stacked Quote Volume by Outcome (Won / Open / Lost)
    with Gross Margin % smooth wave & Target Margin reference line.
    """
    if df.empty:
        return go.Figure()

    eq_df = (
        df.groupby("Equipment_Line", as_index=False)
        .agg(
            Total_Quotes=("RFQ_ID", "count"),
            Won=("Status", lambda s: int((s == "Won").sum())),
            Open=("Status", lambda s: int(s.isin(["In Review", "Quoted - Open"]).sum())),
            Lost=("Status", lambda s: int(s.str.startswith("Lost").sum())),
            Avg_Margin=("Gross_Margin_Pct", "mean"),
            Pipeline_MEUR=("Total_Quote_EUR", lambda s: s.sum() / 1e6),
        )
        .sort_values("Total_Quotes", ascending=False)
        .reset_index(drop=True)
    )

    x_lbls = eq_df["Equipment_Line"].tolist()
    max_q = int(eq_df["Total_Quotes"].max()) if not eq_df.empty else 10

    fig = go.Figure()
    for col_name, color, alpha in (
        ("Won", "rgba(16, 185, 129, 0.80)", 1.0),
        ("Open", "rgba(47, 92, 168, 0.72)", 1.0),
        ("Lost", "rgba(226, 124, 120, 0.78)", 1.0),
    ):
        fig.add_trace(
            go.Bar(
                name=f"{col_name} Quotes",
                x=x_lbls,
                y=eq_df[col_name].tolist(),
                yaxis="y2",
                width=0.52,
                marker=dict(color=color, line=dict(color="#FFFFFF", width=1.1), cornerradius=4),
                text=[f"<b>{v}</b>" if v >= max(3, int(max_q * 0.08)) else "" for v in eq_df[col_name]],
                textposition="inside",
                textfont=dict(color="#FFFFFF", size=10.5),
                hovertemplate=f"<b>%{{x}}</b><br>{col_name}: <b>%{{y}} quotes</b><extra></extra>",
            )
        )

    fig.add_hline(
        y=target_margin,
        line_dash="dot",
        line_color=PALETTE["blue"],
        line_width=1.6,
        annotation_text=f"<b>Target Margin {target_margin:.0f}%</b>",
        annotation_position="top right",
        annotation_font=dict(size=10.5, color=PALETTE["blue"]),
    )

    margins = eq_df["Avg_Margin"].round(1).tolist()
    fig.add_trace(
        go.Scatter(
            name="Avg Gross Margin %",
            x=x_lbls,
            y=margins,
            yaxis="y",
            mode="lines+markers+text",
            line=dict(color=PALETTE["violet"], width=3.2, shape="spline", smoothing=0.65),
            marker=dict(
                size=10,
                color=[PALETTE["emerald"] if m >= target_margin else PALETTE["coral"] for m in margins],
                line=dict(color="#FFFFFF", width=2.2),
            ),
            text=[f"<b>{m:.1f}%</b>" for m in margins],
            textposition="top center",
            textfont=dict(size=11, color=PALETTE["ink"]),
            customdata=eq_df["Pipeline_MEUR"].round(2).tolist(),
            hovertemplate=(
                "<b>%{x}</b><br>Avg Gross Margin: <b>%{y:.1f}%</b><br>"
                "Quoted Volume: <b>EUR %{customdata:.2f}M</b><extra></extra>"
            ),
        )
    )

    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=48, r=48, t=60, b=40)),
        barmode="stack",
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(showgrid=False, linecolor="#CBD5E1", tickfont=dict(size=11, color=PALETTE["ink"])),
        yaxis=dict(
            title="Gross Margin (%)",
            range=[15, 42],
            ticksuffix="%",
            showgrid=False,
            zeroline=False,
        ),
        yaxis2=dict(
            title="Quote Count",
            overlaying="y",
            side="right",
            range=[0, max_q * 1.48],
            showgrid=False,
            zeroline=False,
        ),
    )
    return fig


def build_turnaround_runway(df: pd.DataFrame, ai_reduction_pct: float = 35.0, height: int = 390) -> go.Figure:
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
    agg["Label"] = agg["Equipment_Line"] + " · " + agg["Quote_Type"].replace({"ETO Custom": "ETO", "Repeat Equipment": "Repeat"})
    agg["AI_TAT"] = (agg["Current_TAT"] * (1.0 - ai_reduction_pct / 100.0)).clip(lower=1.0).round(1)
    agg["Current_TAT"] = agg["Current_TAT"].round(1)
    agg = agg.sort_values("Current_TAT", ascending=True).tail(10).reset_index(drop=True)

    y_idx = list(range(len(agg)))
    fig = go.Figure()
    fig.add_vrect(x0=0, x1=5.0, fillcolor="rgba(16, 185, 129, 0.08)", line_width=0, layer="below")
    fig.add_vline(
        x=5.0,
        line_dash="dash",
        line_color=PALETTE["emerald"],
        line_width=1.8,
        annotation_text="<b>5.0d SLA Target</b>",
        annotation_position="top right",
        annotation_font=dict(size=10, color="#047857"),
    )

    for i, r in agg.iterrows():
        fig.add_shape(
            type="line",
            x0=float(r["AI_TAT"]),
            x1=float(r["Current_TAT"]),
            y0=i,
            y1=i,
            line=dict(color=PALETTE["blue_light"], width=3.5),
            layer="below",
        )

    fig.add_trace(
        go.Scatter(
            name=f"AI-Assisted TAT (−{ai_reduction_pct:.0f}%)",
            x=agg["AI_TAT"].tolist(),
            y=y_idx,
            mode="markers+text",
            marker=dict(size=14, color=PALETTE["emerald"], line=dict(color="#FFFFFF", width=2)),
            text=[f"<b>{v:.1f}d</b>" for v in agg["AI_TAT"]],
            textposition="middle left",
            textfont=dict(size=10, color="#047857"),
            hovertemplate="<b>%{customdata}</b><br>AI-Assisted Turnaround: <b>%{x:.1f} days</b><extra></extra>",
            customdata=agg["Label"].tolist(),
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Current Avg TAT (Days)",
            x=agg["Current_TAT"].tolist(),
            y=y_idx,
            mode="markers+text",
            marker=dict(
                size=14,
                color=[PALETTE["coral"] if v > 5.0 else PALETTE["blue"] for v in agg["Current_TAT"]],
                line=dict(color="#FFFFFF", width=2),
            ),
            text=[f"<b>{v:.1f}d</b>" for v in agg["Current_TAT"]],
            textposition="middle right",
            textfont=dict(size=10, color=PALETTE["ink"]),
            hovertemplate="<b>%{customdata}</b><br>Current Turnaround: <b>%{x:.1f} days</b><extra></extra>",
            customdata=agg["Label"].tolist(),
        )
    )

    max_x = max(float(agg["Current_TAT"].max()) + 1.8, 8.5)
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=12, r=32, t=54, b=30)),
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(title="Quotation Turnaround Time (Business Days)", range=[0, max_x], showgrid=False, zeroline=False),
        yaxis=dict(tickmode="array", tickvals=y_idx, ticktext=agg["Label"].tolist(), showgrid=False, tickfont=dict(size=10.8)),
    )
    return fig


def build_cost_variance_pareto(df: pd.DataFrame, height: int = 380) -> go.Figure:
    """80/20 Pareto identifying top suppliers driving supplier-cost overrun exceptions."""
    if df.empty:
        return go.Figure()

    over_df = df[df["Cost_Variance_Pct"] > 4.0].copy()
    if over_df.empty:
        over_df = df.copy()

    over_df["Cost_Overrun_EUR"] = np.maximum(0.0, (over_df["Supplier_Unit_Cost_EUR"] - over_df["SAP_Ref_Unit_Cost_EUR"]) * over_df["Qty"])
    agg = (
        over_df.groupby("Supplier", as_index=False)
        .agg(Overrun_kEUR=("Cost_Overrun_EUR", lambda s: s.sum() / 1e3), Avg_Var=("Cost_Variance_Pct", "mean"), Quotes=("RFQ_ID", "count"))
        .sort_values("Overrun_kEUR", ascending=False)
        .reset_index(drop=True)
    )
    tot = max(float(agg["Overrun_kEUR"].sum()), 1.0)
    agg["Cum_Pct"] = (agg["Overrun_kEUR"].cumsum() / tot * 100.0).round(1)

    cut_idx = next((i for i, v in enumerate(agg["Cum_Pct"]) if v >= 80.0), len(agg) - 1)
    colors_bar = [PALETTE["coral"] if i <= cut_idx else "#94A3B8" for i in range(len(agg))]

    fig = go.Figure()
    fig.add_vrect(x0=-0.45, x1=cut_idx + 0.45, fillcolor="rgba(225, 29, 72, 0.06)", line_width=0, layer="below")
    fig.add_hline(y=80.0, yref="y2", line_dash="dash", line_color=PALETTE["blue"], line_width=1.4)

    fig.add_trace(
        go.Bar(
            name="Cost Overrun (k EUR)",
            x=agg["Supplier"].tolist(),
            y=agg["Overrun_kEUR"].round(1).tolist(),
            marker=dict(color=colors_bar, cornerradius=5),
            text=[f"<b>€{v:.0f}k</b>" for v in agg["Overrun_kEUR"]],
            textposition="outside",
            textfont=dict(size=10, color=PALETTE["ink"]),
            hovertemplate="<b>%{x}</b><br>Overrun vs SAP: <b>EUR %{y:,.1f}k</b><extra></extra>",
        )
    )
    fig.add_trace(
        go.Scatter(
            name="Cumulative Share %",
            x=agg["Supplier"].tolist(),
            y=agg["Cum_Pct"].tolist(),
            yaxis="y2",
            mode="lines+markers",
            line=dict(color=PALETTE["ink"], width=2.6, shape="spline", smoothing=0.3),
            marker=dict(size=8, color="#FFFFFF", line=dict(color=PALETTE["ink"], width=2.0)),
            hovertemplate="<b>%{x}</b><br>Cumulative Impact: <b>%{y:.1f}%</b><extra></extra>",
        )
    )

    max_b = max(float(agg["Overrun_kEUR"].max()), 10.0)
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=48, r=48, t=54, b=52)),
        hovermode="x unified",
        legend=dict(orientation="h", yanchor="bottom", y=1.04, xanchor="left", x=0.0, font=dict(size=11)),
        xaxis=dict(showgrid=False, tickangle=-22, tickfont=dict(size=10.5)),
        yaxis=dict(title="Cost Overrun vs SAP (k EUR)", range=[0, max_b * 1.42], showgrid=False),
        yaxis2=dict(title="Cumulative %", overlaying="y", side="right", range=[0, 112], ticksuffix="%", showgrid=False),
    )
    return fig


def build_excellence_radar(pillars: dict[str, float], targets: dict[str, float], height: int = 340) -> go.Figure:
    """4-Pillar Commercial GQS Excellence Radar (Pricing, SLA, Win Rate, Data Quality)."""
    names = list(pillars.keys())
    vals = [float(pillars[k]) for k in names]
    tgts = [float(targets.get(k, 85.0)) for k in names]

    labels = [f"<b>{k}</b><br><span style='color:#2F5CA8;'>{pillars[k]:.1f}%</span>" for k in names]
    fig = go.Figure()
    fig.add_trace(
        go.Scatterpolar(
            r=tgts + [tgts[0]],
            theta=labels + [labels[0]],
            mode="lines",
            name="GQS Target",
            line=dict(color="#94A3B8", width=1.8, dash="dot"),
        )
    )
    fig.add_trace(
        go.Scatterpolar(
            r=vals + [vals[0]],
            theta=labels + [labels[0]],
            mode="lines+markers",
            name="Current Performance",
            fill="toself",
            fillcolor="rgba(47, 92, 168, 0.18)",
            line=dict(color=PALETTE["blue"], width=3.0),
            marker=dict(
                size=9,
                color=[PALETTE["emerald"] if v >= t else PALETTE["coral"] for v, t in zip(vals, tgts)] + [PALETTE["emerald"] if vals[0] >= tgts[0] else PALETTE["coral"]],
                line=dict(color="#FFFFFF", width=2),
            ),
        )
    )
    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=64, r=64, t=44, b=28)),
        legend=dict(orientation="h", yanchor="bottom", y=1.08, xanchor="center", x=0.5, font=dict(size=10.5)),
        polar=dict(
            bgcolor="rgba(248, 250, 252, 0.7)",
            radialaxis=dict(visible=True, range=[0, 105], tickvals=[25, 50, 75, 100], gridcolor="#E2E8F0", tickfont=dict(size=9)),
            angularaxis=dict(tickfont=dict(size=11, color=PALETTE["ink"]), gridcolor="#E2E8F0"),
        ),
    )
    return fig


def build_ai_priority_matrix(use_cases_df: pd.DataFrame, height: int = 390) -> go.Figure:
    """Business Value vs. Implementation Effort matrix sized by Data Readiness & colored by Risk."""
    fig = go.Figure()
    fig.add_shape(type="rect", x0=0, x1=5.0, y0=5.5, y1=10.5, fillcolor="rgba(16, 185, 129, 0.08)", line_width=0, layer="below")
    fig.add_shape(type="rect", x0=5.0, x1=10.5, y0=5.5, y1=10.5, fillcolor="rgba(47, 92, 168, 0.06)", line_width=0, layer="below")
    fig.add_vline(x=5.0, line_dash="dot", line_color="#CBD5E1")
    fig.add_hline(y=5.5, line_dash="dot", line_color="#CBD5E1")

    fig.add_annotation(x=0.3, y=10.2, xanchor="left", text="<b>⚡ PHASE 1 · QUICK WINS (HIGH VALUE / LOW EFFORT)</b>", showarrow=False, font=dict(size=10, color="#047857"))
    fig.add_annotation(x=10.2, y=10.2, xanchor="right", text="<b>🎯 PHASE 2 · STRATEGIC AI AGENTS</b>", showarrow=False, font=dict(size=10, color=PALETTE["blue"]))

    risk_col = {"Low": PALETTE["emerald"], "Medium": PALETTE["amber"], "High": PALETTE["coral"]}
    fig.add_trace(
        go.Scatter(
            x=use_cases_df["Effort_Score"].tolist(),
            y=use_cases_df["Value_Score"].tolist(),
            mode="markers+text",
            text=[f"<b>{n}</b>" for n in use_cases_df["Short_Name"]],
            textposition="top center",
            textfont=dict(size=10.5, color=PALETTE["ink"]),
            marker=dict(
                size=[float(r) * 3.8 for r in use_cases_df["Data_Readiness"]],
                color=[risk_col.get(rk, PALETTE["blue"]) for rk in use_cases_df["Risk_Level"]],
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
        **_base_layout(height=height, margin=dict(l=46, r=24, t=24, b=42)),
        xaxis=dict(title="Implementation Effort (1 = Weeks, 10 = Multi-Quarter)", range=[0, 10.6], showgrid=True, gridcolor=PALETTE["grid"]),
        yaxis=dict(title="Commercial Value Impact (1–10)", range=[2, 10.8], showgrid=True, gridcolor=PALETTE["grid"]),
    )
    return fig
