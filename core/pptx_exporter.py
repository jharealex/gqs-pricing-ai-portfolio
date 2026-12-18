"""
1-Click Dynamic Executive Commercial PowerPoint (.pptx) Deck Generator.

Builds a crisp 4-slide widescreen 16:9 boardroom presentation directly from the live
filtered & What-If simulated GQS dataset (reflecting live Target Margin, Alloy Cost Shock,
AI Turnaround Reduction, and Global GQS Hub breakdowns).
"""
from __future__ import annotations

import datetime as dt
import gc
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt


DPI = 150


def _add_fig(slide, fig, left: float, top: float, width: float):
    buf = io.BytesIO()
    try:
        fig.savefig(buf, format="png", dpi=DPI, bbox_inches="tight", transparent=True)
        buf.seek(0)
        slide.shapes.add_picture(buf, Inches(left), Inches(top), width=Inches(width))
    finally:
        plt.close(fig)
        buf.close()


def generate_gqs_executive_pptx(
    df: pd.DataFrame,
    filter_label: str = "All Hubs & Equipment Lines",
    target_margin: float = 29.0,
    ai_tat_reduction: float = 35.0,
) -> bytes:
    """Generate a dynamic 4-slide widescreen GQS Commercial Pricing & SLA Executive Deck."""
    prs = Presentation()
    prs.slide_width = Inches(13.333)
    prs.slide_height = Inches(7.5)
    blank = prs.slide_layouts[6]

    def add_chrome(slide, title: str, subtitle: str, page: int):
        bar = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(0.86))
        bar.fill.solid()
        bar.fill.fore_color.rgb = RGBColor(15, 23, 42)
        bar.line.color.rgb = RGBColor(15, 23, 42)

        stripe = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0), Inches(0.86), Inches(13.333), Inches(0.06))
        stripe.fill.solid()
        stripe.fill.fore_color.rgb = RGBColor(8, 145, 178)
        stripe.line.color.rgb = RGBColor(8, 145, 178)

        tb = slide.shapes.add_textbox(Inches(0.42), Inches(0.10), Inches(9.5), Inches(0.38))
        p = tb.text_frame.paragraphs[0]
        p.text = title
        p.font.bold = True
        p.font.size = Pt(17)
        p.font.color.rgb = RGBColor(255, 255, 255)

        tbs = slide.shapes.add_textbox(Inches(0.42), Inches(0.48), Inches(11.0), Inches(0.28))
        ps = tbs.text_frame.paragraphs[0]
        ps.text = subtitle
        ps.font.size = Pt(10.5)
        ps.font.color.rgb = RGBColor(148, 163, 184)

        tag = slide.shapes.add_textbox(Inches(9.6), Inches(0.16), Inches(3.3), Inches(0.30))
        pt = tag.text_frame.paragraphs[0]
        pt.alignment = PP_ALIGN.RIGHT
        pt.text = "SYNTHETIC DEMO PORTFOLIO"
        pt.font.bold = True
        pt.font.size = Pt(10.5)
        pt.font.color.rgb = RGBColor(103, 232, 249)

        ft = slide.shapes.add_textbox(Inches(0.42), Inches(7.10), Inches(9.4), Inches(0.25))
        pf = ft.text_frame.paragraphs[0]
        pf.text = (
            f"Alexander Cardenas · Commercial GQS & AI Enablement Portfolio | "
            f"Generated {dt.date.today().strftime('%d %b %Y')}"
        )
        pf.font.size = Pt(9)
        pf.font.color.rgb = RGBColor(100, 116, 139)

        pg = slide.shapes.add_textbox(Inches(11.0), Inches(7.10), Inches(1.9), Inches(0.25))
        pp = pg.text_frame.paragraphs[0]
        pp.alignment = PP_ALIGN.RIGHT
        pp.text = f"Slide {page} of 4"
        pp.font.size = Pt(9)
        pp.font.color.rgb = RGBColor(100, 116, 139)

    def add_kpi(slide, left: float, top: float, w: float, h: float, title: str, val: str, sub: str, accent: RGBColor):
        card = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(w), Inches(h))
        card.fill.solid()
        card.fill.fore_color.rgb = RGBColor(255, 255, 255)
        card.line.color.rgb = RGBColor(203, 213, 225)
        card.line.width = Pt(1.0)

        tf = card.text_frame
        tf.clear()
        tf.word_wrap = True
        p1 = tf.paragraphs[0]
        p1.text = title
        p1.font.bold = True
        p1.font.size = Pt(8.5)
        p1.font.color.rgb = accent
        p1.alignment = PP_ALIGN.CENTER

        p2 = tf.add_paragraph()
        p2.text = val
        p2.font.bold = True
        p2.font.size = Pt(20)
        p2.font.color.rgb = RGBColor(15, 23, 42)
        p2.alignment = PP_ALIGN.CENTER

        p3 = tf.add_paragraph()
        p3.text = sub
        p3.font.size = Pt(8)
        p3.font.color.rgb = RGBColor(100, 116, 139)
        p3.alignment = PP_ALIGN.CENTER

    tot_q = len(df)
    pipe_m = df["Total_Quote_EUR"].sum() / 1e6 if tot_q else 0.0
    avg_m = df["Gross_Margin_Pct"].mean() if tot_q else 0.0
    sla_pct = df["SLA_Met"].mean() * 100.0 if tot_q else 0.0
    decided = df[df["Status"].isin(["Won", "Lost - Price", "Lost - Lead Time"])]
    win_rate = (decided["Status"] == "Won").mean() * 100.0 if not decided.empty else 0.0
    avg_tat = df["Turnaround_Days"].mean() if tot_q else 0.0
    ai_sim_tat = avg_tat * (1.0 - ai_tat_reduction / 100.0)

    try:
        # ── SLIDE 1: EXECUTIVE KPI SUMMARY & EQUIPMENT MARGIN COCKPIT ─────────
        s1 = prs.slides.add_slide(blank)
        add_chrome(
            s1,
            "GQS COMMERCIAL PRICING & QUOTATION CONTROL TOWER",
            f"Executive Overview & Margin Performance  |  {filter_label}",
            1,
        )

        bw, gap = 2.95, 0.23
        x0 = (13.333 - (bw * 4 + gap * 3)) / 2
        m_accent = RGBColor(16, 185, 129) if avg_m >= target_margin else RGBColor(225, 29, 72)
        add_kpi(s1, x0, 1.05, bw, 0.92, "QUOTED PIPELINE", f"EUR {pipe_m:.1f}M", f"{tot_q:,} Synthetic RFQs", RGBColor(47, 92, 168))
        add_kpi(s1, x0 + (bw + gap), 1.05, bw, 0.92, "AVG GROSS MARGIN", f"{avg_m:.1f}%", f"Live Target: {target_margin:.0f}%", m_accent)
        add_kpi(s1, x0 + (bw + gap) * 2, 1.05, bw, 0.92, "ON-TIME SLA (<=5D)", f"{sla_pct:.1f}%", f"Avg {avg_tat:.1f}d -> AI {ai_sim_tat:.1f}d", RGBColor(8, 145, 178))
        add_kpi(s1, x0 + (bw + gap) * 3, 1.05, bw, 0.92, "DECIDED WIN RATE", f"{win_rate:.1f}%", f"{int((df['Status'] == 'Won').sum())} Won Quotes", RGBColor(109, 84, 206))

        work_s1 = df.copy()
        work_s1["Outcome_Bucket"] = np.where(
            (work_s1["Status"] == "Won") & (work_s1["Quote_Type"] == "Repeat Equipment"),
            "Won (Repeat)",
            np.where(
                (work_s1["Status"] == "Won") & (work_s1["Quote_Type"] == "ETO Custom"),
                "Won (ETO)",
                work_s1["Status"].astype(str),
            ),
        )
        s1_buckets = [
            ("Won (Repeat)", "#06B6D4", 0.52, "#164E63"),
            ("Won (ETO)", "#10B981", 0.44, "#064E3B"),
            ("In Review", "#EAB308", 0.45, "#713F12"),
            ("Quoted - Open", "#EA580C", 0.48, "#7C2D12"),
            ("Lost - Lead Time", "#FB923C", 0.42, "#7C2D12"),
            ("Lost - Price", "#EF4444", 0.50, "#991B1B"),
        ]
        piv_s1 = work_s1.groupby(["Equipment_Line", "Outcome_Bucket"]).size().unstack(fill_value=0).reset_index()
        for b_n, _, _, _ in s1_buckets:
            if b_n not in piv_s1.columns:
                piv_s1[b_n] = 0
        eq = work_s1.groupby("Equipment_Line", as_index=False).agg(Quotes=("RFQ_ID", "count"), Margin=("Gross_Margin_Pct", "mean"))
        eq = pd.merge(eq, piv_s1, on="Equipment_Line", how="left").sort_values("Quotes", ascending=False).reset_index(drop=True)

        fig1, ax1 = plt.subplots(figsize=(12.2, 4.4), dpi=DPI)
        ax1_b = ax1.twinx()
        x = np.arange(len(eq))
        btm = np.zeros(len(eq))
        max_q_s1 = max(int(eq["Quotes"].max()), 10)
        h_leg, l_leg = [], []
        for b_n, b_hex, b_alp, b_txt in s1_buckets:
            vals_b = eq[b_n].values.astype(float)
            if vals_b.sum() == 0:
                continue
            bars = ax1_b.bar(x, vals_b, bottom=btm, width=0.52, color=b_hex, alpha=b_alp, edgecolor="white", linewidth=1.0, zorder=2)
            h_leg.append(bars[0])
            l_leg.append(b_n)
            for xi, vb, bm in zip(x, vals_b, btm):
                if vb >= max(4, max_q_s1 * 0.08):
                    ax1_b.text(xi, bm + vb / 2.0, f"{int(vb)}", ha="center", va="center", fontsize=8.5, fontweight="bold", color=b_txt, zorder=4)
            btm += vals_b

        ax1.axhline(target_margin, color="#0891B2", linestyle=":", linewidth=1.4, alpha=0.65, zorder=2)
        ln_m, = ax1.plot(x, eq["Margin"], color="#06B6D4", linewidth=3.2, zorder=6)
        ax1.fill_between(x, 0, eq["Margin"], color="#06B6D4", alpha=0.08, zorder=1)
        h_leg.insert(0, ln_m)
        l_leg.insert(0, "Avg Gross Margin %")

        for xi, qv, mv in zip(x, eq["Quotes"], eq["Margin"]):
            mc = "#0891B2" if mv >= target_margin else ("#D97706" if mv >= target_margin - 2.0 else "#E11D48")
            mbg = "#ECFEFF" if mv >= target_margin else ("#FFFBEB" if mv >= target_margin - 2.0 else "#FFF1F2")
            mbd = "#A5F3FC" if mv >= target_margin else ("#FDE68A" if mv >= target_margin - 2.0 else "#FECDD3")
            ax1.scatter([xi], [mv], s=75, color=mc, edgecolors="white", linewidths=2.0, zorder=8)
            ax1.annotate(
                f"{mv:.1f}%", xy=(xi, mv), xytext=(0, 11), textcoords="offset points",
                ha="center", va="bottom", fontsize=8.5, fontweight="bold", color=mc,
                bbox=dict(boxstyle="round,pad=0.32", facecolor=mbg, edgecolor=mbd, lw=1.1), zorder=9,
            )
            ax1_b.text(xi, qv + max_q_s1 * 0.025, f"{int(qv)}", ha="center", va="bottom", fontsize=8.5, fontweight="bold", color="#334155", zorder=10)

        ax1.set_zorder(ax1_b.get_zorder() + 1)
        ax1.patch.set_visible(False)
        ax1.set_xticks(x)
        ax1.set_xticklabels(eq["Equipment_Line"], fontsize=9.2, fontweight="bold", color="#0F172A")
        ax1.set_ylabel("Avg Gross Margin (%)", fontweight="bold", color="#64748B")
        ax1.set_ylim(0, 46)
        ax1_b.set_ylim(0, max_q_s1 * 1.32)
        ax1_b.set_yticks([])
        for ax_c in (ax1, ax1_b):
            ax_c.grid(False)
            for sp_n, sp in ax_c.spines.items():
                sp.set_visible(sp_n == "bottom" and ax_c == ax1)
                if sp_n == "bottom":
                    sp.set_color("#CBD5E1")
        ax1.legend(h_leg, l_leg, loc="upper left", bbox_to_anchor=(0.0, 1.14), ncol=4, frameon=False, fontsize=8.2)
        plt.tight_layout()
        _add_fig(s1, fig1, 0.45, 2.15, 12.4)

        # ── SLIDE 2: GLOBAL HUB PIPELINE & AI TURNAROUND IMPACT ───────────────
        s2 = prs.slides.add_slide(blank)
        grp_col = "GQS_Hub" if "GQS_Hub" in df.columns else "Region"
        add_chrome(
            s2,
            "GLOBAL GQS HUB PERFORMANCE & AI TURNAROUND SIMULATOR",
            f"Quoted Pipeline & Current vs. AI-Simulated Turnaround (-{ai_tat_reduction:.0f}%)  |  {filter_label}",
            2,
        )
        hub_df = df.groupby(grp_col, as_index=False).agg(
            Pipeline_M=("Total_Quote_EUR", lambda s: s.sum() / 1e6),
            TAT=("Turnaround_Days", "mean"),
        ).sort_values("Pipeline_M", ascending=False).reset_index(drop=True)
        hub_df["AI_TAT"] = (hub_df["TAT"] * (1.0 - ai_tat_reduction / 100.0)).clip(lower=1.0)

        fig2, (a2l, a2r) = plt.subplots(1, 2, figsize=(12.2, 4.9), dpi=DPI)
        a2l.barh(hub_df[grp_col], hub_df["Pipeline_M"], color="#0891B2", height=0.50)
        a2l.invert_yaxis()
        a2l.set_title("Quoted Pipeline by Global Hub (EUR M)", fontweight="bold", pad=12)
        for i, v in enumerate(hub_df["Pipeline_M"]):
            a2l.text(v + 0.15, i, f"EUR {v:.1f}M", va="center", fontweight="bold", fontsize=9.5)
        a2l.grid(False)

        y_pos = np.arange(len(hub_df))
        a2r.barh(y_pos - 0.17, hub_df["TAT"], height=0.32, color="#E11D48", alpha=0.82, label="Current Avg TAT")
        a2r.barh(y_pos + 0.17, hub_df["AI_TAT"], height=0.32, color="#10B981", alpha=0.88, label=f"AI-Assisted (-{ai_tat_reduction:.0f}%)")
        a2r.axvline(5.0, color="#0F172A", linestyle="--", linewidth=1.4, label="5.0d SLA Target")
        a2r.set_yticks(y_pos)
        a2r.set_yticklabels(hub_df[grp_col], fontweight="bold")
        a2r.invert_yaxis()
        a2r.set_title("Avg Turnaround Days: Current vs. AI Target", fontweight="bold", pad=12)
        for i, (cur, ai_v) in enumerate(zip(hub_df["TAT"], hub_df["AI_TAT"])):
            a2r.text(cur + 0.10, i - 0.17, f"{cur:.1f}d", va="center", fontweight="bold", fontsize=8.8, color="#991B1B")
            a2r.text(ai_v + 0.10, i + 0.17, f"{ai_v:.1f}d", va="center", fontweight="bold", fontsize=8.8, color="#047857")
        a2r.legend(loc="lower right", frameon=True, fontsize=8.2)
        a2r.grid(False)
        for ax in (a2l, a2r):
            for sp in ("top", "right"):
                ax.spines[sp].set_visible(False)
        plt.tight_layout()
        _add_fig(s2, fig2, 0.45, 1.35, 12.4)

        # ── SLIDE 3: SUPPLIER COST VARIANCE PARETO ────────────────────────────
        s3 = prs.slides.add_slide(blank)
        add_chrome(
            s3,
            "SUPPLIER COST VARIANCE & MARGIN PROTECTION (80/20 PARETO)",
            f"Suppliers Driving Variance Against SAP Baseline  |  {filter_label}",
            3,
        )
        tmp = df.copy()
        tmp["Overrun_k"] = np.maximum(0.0, (tmp["Supplier_Unit_Cost_EUR"] - tmp["SAP_Ref_Unit_Cost_EUR"]) * tmp["Qty"]) / 1e3
        sup = tmp.groupby("Supplier", as_index=False)["Overrun_k"].sum().sort_values("Overrun_k", ascending=False).head(8)
        sup["Cum"] = sup["Overrun_k"].cumsum() / max(sup["Overrun_k"].sum(), 1.0) * 100.0

        fig3, ax3 = plt.subplots(figsize=(12.2, 5.0), dpi=DPI)
        ax3r = ax3.twinx()
        xs = np.arange(len(sup))
        ax3.bar(xs, sup["Overrun_k"], color="#E11D48", alpha=0.78, width=0.55)
        ax3r.plot(xs, sup["Cum"], color="#0891B2", linewidth=2.8, marker="o")
        ax3r.axhline(80.0, color="#0F172A", linestyle="--", linewidth=1.3)
        ax3.set_xticks(xs)
        ax3.set_xticklabels(sup["Supplier"], rotation=20, ha="right", fontsize=9, fontweight="bold")
        ax3.set_ylabel("Overrun vs SAP (k EUR)", fontweight="bold")
        ax3r.set_ylabel("Cumulative Share (%)", fontweight="bold")
        ax3r.set_ylim(0, 112)
        for xi, v in zip(xs, sup["Overrun_k"]):
            ax3.text(xi, v + max(sup["Overrun_k"].max() * 0.02, 2.0), f"EUR {v:.0f}k", ha="center", fontsize=8.5, fontweight="bold")
        ax3.grid(False)
        ax3r.grid(False)
        ax3.spines["top"].set_visible(False)
        ax3r.spines["top"].set_visible(False)
        plt.tight_layout()
        _add_fig(s3, fig3, 0.45, 1.30, 12.4)

        # ── SLIDE 4: DATA GOVERNANCE, AI AGENTS & GLOBAL ADOPTION ROADMAP ────
        s4 = prs.slides.add_slide(blank)
        add_chrome(
            s4,
            "GQS DATA GOVERNANCE, CONTROLLED AI & ADOPTION ROADMAP",
            "90-Day Enablement Blueprint Across Espoo, York PA, Sorocaba & Vadodara",
            4,
        )

        pillars = [
            (
                "DAYS 1–30 · DATA FOUNDATION",
                "ETO SharePoint Standards\n& SAP Cost Baseline",
                "• Standard naming: [Region]_[Equip]_[RFQ]_[Rev]_[Status]\n"
                "• Automated schema & quarantine validation rules\n"
                "• Consolidated SAP/CRM repeat-part price lookup\n"
                "• Clear regional data ownership & KPI dictionary",
                RGBColor(47, 92, 168),
            ),
            (
                "DAYS 31–60 · CONTROLLED AI",
                "PDF Quote Parser & AI\nTriage Approval Gate",
                "• Zero manual re-keying of supplier PDF quotations\n"
                "• Automated >+8% cost spike & <24% margin alerts\n"
                "• AI EV repricing scenarios & supplier email drafts\n"
                "• Human-in-the-loop sign-off + Excel audit log",
                RGBColor(217, 119, 6),
            ),
            (
                "DAYS 61–90 · GLOBAL ADOPTION",
                "Hub Enablement, Champions\n& Continuous Tracking",
                "• Role-based training across Espoo, York, Sorocaba, Vadodara\n"
                "• Monthly adoption KPIs (95% SharePoint compliance)\n"
                "• Cuts ETO quote turnaround time by 30–40%\n"
                "• Full IT, Digital & AI governance alignment",
                RGBColor(8, 145, 178),
            ),
        ]
        cw = 3.92
        cgap = 0.36
        cx0 = 0.42
        for idx, (eyebrow, head, body, col_rgb) in enumerate(pillars):
            lx = cx0 + idx * (cw + cgap)
            box = s4.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(lx), Inches(1.35), Inches(cw), Inches(5.30))
            box.fill.solid()
            box.fill.fore_color.rgb = RGBColor(248, 250, 252)
            box.line.color.rgb = col_rgb
            box.line.width = Pt(1.8)

            tf = box.text_frame
            tf.clear()
            tf.word_wrap = True
            tf.margin_left = Inches(0.22)
            tf.margin_right = Inches(0.20)
            tf.margin_top = Inches(0.25)

            p0 = tf.paragraphs[0]
            p0.text = eyebrow
            p0.font.bold = True
            p0.font.size = Pt(10)
            p0.font.color.rgb = col_rgb

            p1 = tf.add_paragraph()
            p1.text = "\n" + head
            p1.font.bold = True
            p1.font.size = Pt(15)
            p1.font.color.rgb = RGBColor(15, 23, 42)

            p2 = tf.add_paragraph()
            p2.text = "\n" + body
            p2.font.size = Pt(11.2)
            p2.font.color.rgb = RGBColor(51, 65, 85)

        out = io.BytesIO()
        prs.save(out)
        return out.getvalue()
    finally:
        plt.close("all")
        gc.collect()
