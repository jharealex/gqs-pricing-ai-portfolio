"""
Executive Plotly Visualizations for the GQS Pricing & AI Enablement Control Tower.

Features the signature Soft-Glass Executive Cockpit style (translucent Cyan, Mint,
Yellow, Apricot, Peach & Coral stacked bars + smooth Cyan spline wave + boxed
tier-colored percentage pills + alternating product-family zones).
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
    "cyan": "#06B6D4",
    "cyan_deep": "#0891B2",
    "cyan_dark": "#0E7490",
    "blue": "#2F5CA8",
    "blue_light": "#5EAEEB",
    "emerald": "#10B981",
    "mint": "#43A68A",
    "violet": "#6D54CE",
    "amber": "#D97706",
    "coral": "#E11D48",
    "coral_soft": "#E27C78",
}

FONT_FAMILY = "Inter, 'Segoe UI', -apple-system, BlinkMacSystemFont, sans-serif"

# Soft-Glass Stacked Bar Palette (matching the signature Executive Cockpit aesthetic)
COCKPIT_BUCKETS = [
    ("Won (Repeat)",     "rgba(6, 182, 212, 0.52)",   "#164E63"),  # Soft Sky-Cyan
    ("Won (ETO)",        "rgba(16, 185, 129, 0.44)",  "#064E3B"),  # Soft Mint-Emerald
    ("In Review",        "rgba(234, 179, 8, 0.45)",   "#713F12"),  # Soft Warm Yellow
    ("Quoted - Open",    "rgba(234, 88, 12, 0.48)",   "#7C2D12"),  # Soft Apricot Orange
    ("Lost - Lead Time", "rgba(251, 146, 60, 0.42)",  "#7C2D12"),  # Soft Peach
    ("Lost - Price",     "rgba(239, 68, 68, 0.50)",   "#991B1B"),  # Soft Dusty Coral
]

PRODUCT_FAMILY_MAP = {
    "SAG Mill Liners": ("GRINDING MILLS", 0),
    "Ball Mill Pinion Kits": ("GRINDING MILLS", 1),
    "Regrind Mill Seals": ("GRINDING MILLS", 2),
    "HPGR Roll Assemblies": ("COMMINUTION", 3),
    "Crusher Wear Parts": ("COMMINUTION", 4),
    "Slurry Pump Spares": ("FLUID HANDLING", 5),
}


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


def build_margin_sla_cockpit(df: pd.DataFrame, target_margin: float = 29.0, height: int = 490) -> go.Figure:
    """
    Signature Soft-Glass Executive Cockpit:
      - Alternating product-family background zones with top grey family pills
      - Soft translucent stacked outcome bars (Cyan -> Mint -> Yellow -> Apricot -> Peach -> Coral)
      - Crisp white bar dividers, dark centered slice counts, and bold total caps
      - Smooth #06B6D4 Cyan Gross Margin % spline wave with soft cyan under-fill
      - Collision-aware boxed % callout pills (with subtle pointer arrows when lifted)
      - Dotted Cyan Target line + top-right portfolio summary badge
    """
    if df.empty:
        return go.Figure()

    work = df.copy()
    work["Outcome_Bucket"] = np.where(
        (work["Status"] == "Won") & (work["Quote_Type"] == "Repeat Equipment"),
        "Won (Repeat)",
        np.where(
            (work["Status"] == "Won") & (work["Quote_Type"] == "ETO Custom"),
            "Won (ETO)",
            work["Status"].astype(str),
        ),
    )

    bucket_names = [b[0] for b in COCKPIT_BUCKETS]
    piv = (
        work.groupby(["Equipment_Line", "Outcome_Bucket"])
        .size()
        .unstack(fill_value=0)
        .reset_index()
    )
    for b_name in bucket_names:
        if b_name not in piv.columns:
            piv[b_name] = 0

    meta_agg = (
        work.groupby("Equipment_Line", as_index=False)
        .agg(
            Equip_Code=("Equip_Code", "first"),
            Total_Quotes=("RFQ_ID", "count"),
            Avg_Margin=("Gross_Margin_Pct", "mean"),
            Pipeline_MEUR=("Total_Quote_EUR", lambda s: s.sum() / 1e6),
        )
    )
    chart_df = pd.merge(meta_agg, piv, on="Equipment_Line", how="left")
    chart_df["Family"] = chart_df["Equipment_Line"].map(lambda e: PRODUCT_FAMILY_MAP.get(e, ("OTHER", 99))[0])
    chart_df["_sort"] = chart_df["Equipment_Line"].map(lambda e: PRODUCT_FAMILY_MAP.get(e, ("OTHER", 99))[1])
    chart_df = chart_df.sort_values(["_sort", "Equipment_Line"]).reset_index(drop=True)

    n_b = len(chart_df)
    x_idx = list(range(n_b))
    equip_names = chart_df["Equipment_Line"].tolist()
    codes = chart_df["Equip_Code"].tolist()
    x_labels = [
        f"<b>{name}</b><br><span style='color:#64748B; font-size:11px;'>{code}</span>"
        for name, code in zip(equip_names, codes)
    ]

    margins = chart_df["Avg_Margin"].round(1).tolist()
    tot_vals = chart_df["Total_Quotes"].astype(int).tolist()
    pipe_vals = chart_df["Pipeline_MEUR"].round(2).tolist()

    max_quotes = max(tot_vals) if tot_vals else 10
    y2_max = max(10.0, float(max_quotes) * 1.32)
    y1_max = 48.0

    fig = go.Figure()

    # 1. Alternating Product-Family Background Bands + Top Grey Pills
    fam_list = chart_df["Family"].tolist()
    groups: list[tuple[str, int, int]] = []
    if fam_list:
        g_start = 0
        for i in range(1, len(fam_list)):
            if fam_list[i] != fam_list[i - 1]:
                groups.append((fam_list[g_start], g_start, i - 1))
                g_start = i
        groups.append((fam_list[g_start], g_start, len(fam_list) - 1))

    for g_idx, (fam_name, s_i, e_i) in enumerate(groups):
        if g_idx % 2 == 1:
            fig.add_vrect(
                x0=s_i - 0.48,
                x1=e_i + 0.48,
                fillcolor="rgba(241, 245, 249, 0.58)",
                layer="below",
                line_width=0,
            )
        if g_idx > 0:
            fig.add_vline(x=s_i - 0.5, line_width=1.1, line_dash="dot", line_color="#CBD5E1")
        fig.add_annotation(
            x=(s_i + e_i) / 2.0,
            y=45.6,
            xref="x",
            yref="y",
            text=f"<b>{fam_name}</b>",
            showarrow=False,
            font=dict(size=10, color="#475569", family="Arial"),
            bgcolor="rgba(226, 232, 240, 0.72)",
            borderpad=4,
        )

    # 2. Soft-Glass Stacked Outcome Bars (yaxis="y2") with Collision-Dodged Inside Counts
    min_visible_slice = max(3, int(max_quotes * 0.06))
    running_bottom = np.zeros(n_b, dtype=float)
    dodged_slice_annotations: list[tuple[int, float, str, str]] = []
    occupied_label_ys: list[list[float]] = [[] for _ in range(n_b)]

    for bucket_name, rgba_fill, txt_hex in COCKPIT_BUCKETS:
        vals = chart_df[bucket_name].values.astype(float)
        if vals.sum() == 0:
            continue

        bar_texts = []
        for xi, (v, btm, m_pct, tot_v) in enumerate(zip(vals, running_bottom, margins, tot_vals)):
            slice_h_y1 = (v / y2_max) * y1_max
            if v < min_visible_slice or slice_h_y1 < 3.0:
                bar_texts.append("")
                continue

            slice_mid_y1 = ((btm + v / 2.0) / y2_max) * y1_max
            if abs(m_pct - slice_mid_y1) < 3.6:
                bar_texts.append("")
                alt_y2 = (btm + v * 0.25) if m_pct >= slice_mid_y1 else (btm + v * 0.75)
                alt_y1 = (alt_y2 / y2_max) * y1_max
                if slice_h_y1 >= 4.2 and abs(m_pct - alt_y1) >= 2.6:
                    dodged_slice_annotations.append((xi, alt_y2, f"<b>{int(v)}</b>", txt_hex))
                    occupied_label_ys[xi].append(alt_y1)
            else:
                bar_texts.append(f"<b>{int(v)}</b>")
                occupied_label_ys[xi].append(slice_mid_y1)

        fig.add_trace(
            go.Bar(
                name=bucket_name,
                x=x_idx,
                y=vals,
                yaxis="y2",
                width=0.54,
                marker=dict(color=rgba_fill, line=dict(color="#FFFFFF", width=1.15)),
                text=bar_texts,
                textposition="inside",
                insidetextanchor="middle",
                textangle=0,
                constraintext="none",
                textfont=dict(color=txt_hex, size=11, family="Arial"),
                customdata=[[e, bucket_name] for e in equip_names],
                hovertemplate="<b>%{customdata[0]}</b> · <b>%{customdata[1]}</b><br>Volume: <b>%{y:,} quotes</b><extra></extra>",
            )
        )
        running_bottom += vals

    for xi, alt_y2, txt_html, txt_c in dodged_slice_annotations:
        fig.add_annotation(
            x=xi,
            y=alt_y2,
            xref="x",
            yref="y2",
            text=txt_html,
            showarrow=False,
            font=dict(size=11, color=txt_c, family="Arial"),
        )

    # 3. Dotted Cyan Target Line
    fig.add_hline(
        y=target_margin,
        line_dash="dot",
        line_color="rgba(8, 145, 178, 0.55)",
        line_width=1.4,
        annotation_text=f"<b>{target_margin:.0f}% Target</b>",
        annotation_position="top right",
        annotation_font=dict(size=10.5, color="#0E7490"),
    )

    # 4. Smooth Cyan Margin % Wave Line + Subtle Soft-Cyan Area Fill
    marker_colors = [_margin_tier_style(v, target_margin)[0] for v in margins]
    fig.add_trace(
        go.Scatter(
            name="Avg Gross Margin %",
            x=x_idx,
            y=margins,
            yaxis="y",
            mode="lines+markers",
            line=dict(color="#06B6D4", width=3.5, shape="spline", smoothing=0.72),
            fill="tozeroy",
            fillcolor="rgba(6, 182, 212, 0.08)",
            marker=dict(
                size=10,
                color=marker_colors,
                line=dict(color="#FFFFFF", width=2.2),
            ),
            customdata=[[e, t, p] for e, t, p in zip(equip_names, tot_vals, pipe_vals)],
            hovertemplate=(
                "<b>%{customdata[0]}</b> · Avg Gross Margin: <b>%{y:.1f}%</b><br>"
                "Total Quotes: <b>%{customdata[1]:,}</b> · Pipeline: <b>EUR %{customdata[2]:.2f}M</b><extra></extra>"
            ),
        )
    )

    # 5. Boxed Tier-Colored % Pills (with Pointer Arrows When Lifted) + Total Count Caps
    arrow_rgba_map = {
        "#0891B2": "rgba(8, 145, 178, 0.30)",
        "#D97706": "rgba(217, 119, 6, 0.32)",
        "#E11D48": "rgba(225, 29, 72, 0.30)",
    }

    for xi, (m_pct, tot_v) in enumerate(zip(margins, tot_vals)):
        p_col, p_bg, p_bd, _ = _margin_tier_style(m_pct, target_margin)
        bar_top_y1 = (float(tot_v) / y2_max) * y1_max
        cap_y1 = bar_top_y1 + 1.8
        default_pill_y1 = m_pct + 3.2

        hits_inside = any(abs(default_pill_y1 - ly) < 4.5 for ly in occupied_label_ys[xi])
        hits_cap = abs(default_pill_y1 - cap_y1) < 4.5
        dot_hits_cap = abs(m_pct - cap_y1) < 2.2
        can_lift = (bar_top_y1 + 6.5) <= 42.2

        if (hits_inside or hits_cap) and can_lift:
            lifted_y1 = min(42.2, max(bar_top_y1 + 5.8, m_pct + 5.5))
            fig.add_annotation(
                x=xi,
                y=m_pct,
                xref="x",
                yref="y",
                ax=xi,
                ay=lifted_y1,
                axref="x",
                ayref="y",
                text=f"<b>{m_pct:.1f}%</b>",
                showarrow=True,
                arrowhead=2,
                arrowsize=0.85,
                arrowwidth=1.2,
                arrowcolor=arrow_rgba_map.get(p_col, "rgba(100, 116, 139, 0.28)"),
                standoff=5,
                startstandoff=3,
                font=dict(size=11, color=p_col, family="Arial"),
                bgcolor=p_bg,
                bordercolor=p_bd,
                borderwidth=1.3,
                borderpad=4,
            )
        else:
            fig.add_annotation(
                x=xi,
                y=m_pct,
                xref="x",
                yref="y",
                yshift=18,
                text=f"<b>{m_pct:.1f}%</b>",
                showarrow=False,
                font=dict(size=11, color=p_col, family="Arial"),
                bgcolor=p_bg,
                bordercolor=p_bd,
                borderwidth=1.3,
                borderpad=4,
            )

        if not dot_hits_cap:
            fig.add_annotation(
                x=xi,
                y=tot_v,
                xref="x",
                yref="y2",
                yshift=10,
                text=f"<b>{int(tot_v)}</b>",
                showarrow=False,
                font=dict(size=10.5, color="#334155", family="Arial"),
                bgcolor="rgba(255, 255, 255, 0.88)",
                borderpad=1,
            )

    # 6. Top-Right Overall Portfolio Margin Summary Badge (mirrors top-right badge)
    overall_margin = float(work["Gross_Margin_Pct"].mean()) if not work.empty else 0.0
    b_col, b_bg, b_bd, b_lbl = _margin_tier_style(overall_margin, target_margin)
    b_icon = "💎" if overall_margin >= target_margin else ("🟡" if overall_margin >= target_margin - 2.0 else "🔴")
    fig.add_annotation(
        xref="paper",
        yref="paper",
        x=0.99,
        y=1.14,
        text=(
            f"<span style='font-size:9.5px; font-weight:800; color:{b_col};'>{b_icon} {b_lbl}</span><br>"
            f"<span style='font-size:15px; font-weight:800; color:{b_col};'>{overall_margin:.1f}%</span> "
            f"<span style='font-size:10px; color:#64748B;'>Avg Gross Margin</span>"
        ),
        showarrow=False,
        align="right",
        font=dict(family="Arial"),
        bgcolor=b_bg,
        bordercolor=b_bd,
        borderwidth=1.4,
        borderpad=6,
    )

    fig.update_layout(
        **_base_layout(height=height, margin=dict(l=55, r=30, t=78, b=36)),
        barmode="stack",
        hovermode="closest",
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=1.04,
            xanchor="left",
            x=0.0,
            font=dict(size=11.5, color="#334155"),
            bgcolor="rgba(255,255,255,0.92)",
            bordercolor="#E2E8F0",
            borderwidth=1,
        ),
        xaxis=dict(
            tickmode="array",
            tickvals=x_idx,
            ticktext=x_labels,
            showgrid=False,
            linecolor="#CBD5E1",
            zeroline=False,
            tickfont=dict(size=12, color="#0F172A", family="Arial"),
        ),
        yaxis=dict(
            title=dict(text="Avg Gross Margin (%)", font=dict(color="#64748B", size=12)),
            range=[0, y1_max],
            tickvals=[0, 10, 20, 30, 40],
            ticktext=["0%", "10%", "20%", "30%", "40%"],
            showgrid=False,
            zeroline=True,
            zerolinecolor="rgba(148, 163, 184, 0.45)",
            zerolinewidth=1.2,
            tickfont=dict(size=11, color="#475569"),
        ),
        yaxis2=dict(
            overlaying="y",
            side="right",
            showticklabels=False,
            showgrid=False,
            zeroline=False,
            range=[0, y2_max],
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
                color=[PALETTE["coral"] if v > 5.0 else PALETTE["cyan_deep"] for v in agg["Current_TAT"]],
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
    colors_bar = ["rgba(239, 68, 68, 0.58)" if i <= cut_idx else "rgba(148, 163, 184, 0.45)" for i in range(len(agg))]

    fig = go.Figure()
    fig.add_vrect(x0=-0.45, x1=cut_idx + 0.45, fillcolor="rgba(225, 29, 72, 0.05)", line_width=0, layer="below")
    fig.add_hline(y=80.0, yref="y2", line_dash="dash", line_color=PALETTE["cyan_deep"], line_width=1.4)

    fig.add_trace(
        go.Bar(
            name="Cost Overrun (k EUR)",
            x=agg["Supplier"].tolist(),
            y=agg["Overrun_kEUR"].round(1).tolist(),
            marker=dict(color=colors_bar, line=dict(color="#FFFFFF", width=1.0), cornerradius=5),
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
            line=dict(color=PALETTE["cyan_deep"], width=2.8, shape="spline", smoothing=0.35),
            marker=dict(size=8, color="#FFFFFF", line=dict(color=PALETTE["cyan_deep"], width=2.2)),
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

    labels = [f"<b>{k}</b><br><span style='color:#0891B2;'>{pillars[k]:.1f}%</span>" for k in names]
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
            fillcolor="rgba(6, 182, 212, 0.16)",
            line=dict(color=PALETTE["cyan"], width=3.0),
            marker=dict(
                size=9,
                color=[PALETTE["cyan_deep"] if v >= t else PALETTE["coral"] for v, t in zip(vals, tgts)]
                + [PALETTE["cyan_deep"] if vals[0] >= tgts[0] else PALETTE["coral"]],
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
    fig.add_shape(type="rect", x0=5.0, x1=10.5, y0=5.5, y1=10.5, fillcolor="rgba(6, 182, 212, 0.06)", line_width=0, layer="below")
    fig.add_vline(x=5.0, line_dash="dot", line_color="#CBD5E1")
    fig.add_hline(y=5.5, line_dash="dot", line_color="#CBD5E1")

    fig.add_annotation(x=0.3, y=10.2, xanchor="left", text="<b>⚡ PHASE 1 · QUICK WINS (HIGH VALUE / LOW EFFORT)</b>", showarrow=False, font=dict(size=10, color="#047857"))
    fig.add_annotation(x=10.2, y=10.2, xanchor="right", text="<b>🎯 PHASE 2 · STRATEGIC AI AGENTS</b>", showarrow=False, font=dict(size=10, color=PALETTE["cyan_dark"]))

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
        **_base_layout(height=height, margin=dict(l=46, r=24, t=24, b=42)),
        xaxis=dict(title="Implementation Effort (1 = Weeks, 10 = Multi-Quarter)", range=[0, 10.6], showgrid=True, gridcolor=PALETTE["grid"]),
        yaxis=dict(title="Commercial Value Impact (1–10)", range=[2, 10.8], showgrid=True, gridcolor=PALETTE["grid"]),
    )
    return fig
