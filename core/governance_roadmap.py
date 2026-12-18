"""
Interactive Animated SVG GQS Architecture Roadmap & ETO SharePoint Naming Validator.

Demonstrates end-to-end commercial data governance:
  01. Multi-Source Commercial Ingestion (SAP Costing, Supplier PDFs, Salesforce CRM)
  02. ETO SharePoint Governance, Cleaning & Human-in-the-Loop AI Control Gate
  03. Executive Commercial BI, Historical Pricing Lookup & 1-Click PPTX Deck
"""
from __future__ import annotations

import json as _json
import re


NAMING_REGEX = re.compile(
    r"^(EMEA|AMERICAS|APAC|AFRICA)_(SAG|BML|HPG|CRW|SLP|RGM)_(RFQ-20\d{2}-\d{4})_(R\d{2})_(DRF|REV|QTD|APPR|WON|LST)\.(xlsx|pdf|docx)$"
)


def validate_eto_filename(filename: str) -> tuple[bool, list[str], dict[str, str]]:
    """Validate an ETO SharePoint filename against the GQS Naming Standard."""
    fname = (filename or "").strip()
    m = NAMING_REGEX.match(fname)
    if m:
        parsed = {
            "Region": m.group(1),
            "Equipment Code": m.group(2),
            "RFQ ID": m.group(3),
            "Revision": m.group(4),
            "Lifecycle Status": m.group(5),
            "Extension": m.group(6),
        }
        return True, ["100% Compliant with ETO SharePoint Metadata Auto-Tagging Standard"], parsed

    issues = []
    if " " in fname:
        issues.append("Contains spaces — use underscores (_) for clean SharePoint/Power BI URLs.")
    parts = fname.rsplit(".", 1)
    if len(parts) != 2 or parts[1].lower() not in ("xlsx", "pdf", "docx"):
        issues.append("Extension must be .xlsx, .pdf, or .docx.")
    tokens = parts[0].split("_") if parts else []
    if len(tokens) != 5:
        issues.append(f"Expected 5 underscore-separated segments ([Region]_[Equip]_[RFQ-ID]_[Rev]_[Status]), found {len(tokens)}.")
    else:
        if tokens[0] not in ("EMEA", "AMERICAS", "APAC", "AFRICA"):
            issues.append(f"Invalid Region '{tokens[0]}' — use EMEA, AMERICAS, APAC, or AFRICA.")
        if tokens[1] not in ("SAG", "BML", "HPG", "CRW", "SLP", "RGM"):
            issues.append(f"Invalid Equipment Code '{tokens[1]}' — use SAG, BML, HPG, CRW, SLP, or RGM.")
        if not re.match(r"^RFQ-20\d{2}-\d{4}$", tokens[2]):
            issues.append(f"Invalid RFQ ID '{tokens[2]}' — expected format RFQ-2026-0412.")
        if not re.match(r"^R\d{2}$", tokens[3]):
            issues.append(f"Invalid Revision '{tokens[3]}' — expected R01, R02, etc.")
        if tokens[4] not in ("DRF", "REV", "QTD", "APPR", "WON", "LST"):
            issues.append(f"Invalid Status '{tokens[4]}' — use DRF, REV, QTD, APPR, WON, or LST.")
    return False, issues, {}


def build_gqs_architecture_html() -> str:
    """Build an interactive, animated Pearl & Aurora SVG roadmap for GQS Data & AI Enablement."""
    node_meta = {
        "src_sap": ("SOURCE · ERP", "#2F5CA8", "SAP S/4HANA Costing & Master Data", "Standardized BOM costs, historical repeat-part rates, and supplier contract pricing baselines."),
        "src_pdf": ("SOURCE · UNSTRUCTURED", "#059669", "Supplier Quote PDFs & Spec Sheets", "Incoming multi-layout vendor quotations parsed via Python/pdfplumber into structured commercial line items."),
        "src_crm": ("SOURCE · CRM", "#0284C7", "Salesforce CRM Opportunities", "Regional RFQ intake, customer win/loss status, and proposal turnaround timestamps."),
        "gov_sp": ("GOVERNANCE · SHAREPOINT", "#6D54CE", "ETO SharePoint Single Source of Truth", "Enforces strict [Region]_[Equip]_[RFQ-ID]_[Rev]_[Status] naming, role-based access, and metadata versioning."),
        "ai_gate": ("CONTROLLED AI · HUMAN GATE", "#D97706", "AI Quote-Triage & Cost Variance Gate", "Matches specs against repeat history, flags >8% cost spikes or <24% margins, and holds exceptions for GQS specialist sign-off."),
        "bi_hub": ("DELIVERABLE · ANALYTICS", "#0891B2", "GQS Commercial Control Tower & Power BI", "Real-time margins, SLA turnaround runway, 80/20 supplier Pareto, What-If simulator, and 1-click executive PPTX deck."),
    }
    meta_json = _json.dumps(node_meta)

    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8"/>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  html, body {{
    background: transparent;
    font-family: 'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, Arial, sans-serif;
    color: #0F172A;
    overflow: hidden;
  }}
  .arch-wrap {{
    border-radius: 18px;
    border: 1px solid #D7E3F2;
    background:
      radial-gradient(ellipse 42% 48% at 10% 10%, rgba(16,185,129,0.08), transparent 70%),
      radial-gradient(ellipse 46% 48% at 50% 6%, rgba(47,92,168,0.09), transparent 70%),
      radial-gradient(ellipse 42% 48% at 90% 12%, rgba(109,84,206,0.09), transparent 70%),
      linear-gradient(180deg, #FAFBFD 0%, #F4F8FD 100%);
    padding: 14px 16px 12px 16px;
  }}
  .arch-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .arch-title {{ font-size: 13.5px; font-weight: 800; color: #0F172A; }}
  .arch-sub {{ font-size: 11px; color: #64748B; font-weight: 600; }}
  .arch-tag {{
    font-size: 10.5px; font-weight: 800; color: #0E7490;
    background: #ECFEFF; border: 1px solid #A5F3FC;
    padding: 3px 10px; border-radius: 999px;
  }}
  @keyframes dashFlow {{ to {{ stroke-dashoffset: -32; }} }}
  .flow-dash {{ animation: dashFlow 1.3s linear infinite; }}
  .g-node {{ cursor: pointer; transition: opacity 0.2s ease, transform 0.2s ease; transform-box: fill-box; transform-origin: center; }}
  .g-node:hover {{ transform: translateY(-2.5px); }}
  .g-flow {{ transition: opacity 0.2s ease; }}
  .dimmed {{ opacity: 0.18 !important; }}
  .insp {{
    margin-top: 8px;
    padding: 9px 13px;
    border-radius: 11px;
    background: rgba(255,255,255,0.94);
    border: 1px solid #D8E4F2;
    display: flex;
    align-items: center;
    gap: 10px;
  }}
  .insp-badge {{
    font-size: 9.5px; font-weight: 800; padding: 3px 9px;
    border-radius: 999px; background: #EEF2FF; color: #2F5CA8; white-space: nowrap;
  }}
  .insp-t {{ font-size: 12px; font-weight: 800; color: #0F172A; }}
  .insp-d {{ font-size: 11px; color: #475569; margin-top: 1px; }}
</style>
</head>
<body>
<div class="arch-wrap">
  <div class="arch-top">
    <div>
      <div class="arch-title">End-to-End GQS Data, Governance &amp; Controlled AI Enablement Architecture</div>
      <div class="arch-sub">Hover over any stage node to trace data lineage, controls, and stakeholder handoffs</div>
    </div>
    <span class="arch-tag">100% Synthetic Demo · Privacy-by-Default</span>
  </div>

  <svg viewBox="0 0 1100 326" width="100%" height="auto" style="display:block;overflow:visible;">
    <defs>
      <filter id="sh" x="-8%" y="-12%" width="116%" height="136%">
        <feDropShadow dx="0" dy="5" stdDeviation="5" flood-color="#0F172A" flood-opacity="0.08"/>
      </filter>
    </defs>

    <!-- Column Pills -->
    <rect x="34" y="6" width="224" height="22" rx="11" fill="#EEF2FF" stroke="#C7D2FE"/>
    <text x="146" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#2F5CA8">01 · MULTI-SOURCE COMMERCIAL INPUTS</text>

    <rect x="394" y="6" width="292" height="22" rx="11" fill="#FEF3C7" stroke="#FCD34D"/>
    <text x="540" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#B45309">02 · GOVERNANCE &amp; HUMAN-IN-THE-LOOP AI</text>

    <rect x="814" y="6" width="256" height="22" rx="11" fill="#ECFEFF" stroke="#A5F3FC"/>
    <text x="942" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0E7490">03 · EXECUTIVE DECISION &amp; BI</text>

    <!-- Animated S-Curve Cables -->
    <g class="g-flow" data-nodes="src_sap gov_sp">
      <path id="c1" d="M 274,82 C 330,82 330,104 388,104" fill="none" stroke="#DBEAFE" stroke-width="4.2"/>
      <path d="M 274,82 C 330,82 330,104 388,104" fill="none" stroke="#2F5CA8" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#2F5CA8"><animateMotion dur="2.5s" repeatCount="indefinite"><mpath href="#c1"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="src_pdf ai_gate">
      <path id="c2" d="M 274,174 C 330,174 330,224 388,224" fill="none" stroke="#D1FAE5" stroke-width="4.2"/>
      <path d="M 274,174 C 330,174 330,224 388,224" fill="none" stroke="#10B981" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#10B981"><animateMotion dur="2.2s" begin="-0.7s" repeatCount="indefinite"><mpath href="#c2"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="src_crm gov_sp">
      <path id="c3" d="M 274,266 C 332,266 332,126 388,126" fill="none" stroke="#E0F2FE" stroke-width="4.2"/>
      <path d="M 274,266 C 332,266 332,126 388,126" fill="none" stroke="#0284C7" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#0284C7"><animateMotion dur="2.8s" begin="-1.2s" repeatCount="indefinite"><mpath href="#c3"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="gov_sp ai_gate">
      <path id="c4" d="M 540,154 L 540,182" fill="none" stroke="#EDE9FE" stroke-width="4"/>
      <path d="M 540,154 L 540,182" fill="none" stroke="#6D54CE" stroke-width="2" stroke-dasharray="5 7" class="flow-dash"/>
    </g>
    <g class="g-flow" data-nodes="gov_sp bi_hub">
      <path id="c5" d="M 692,110 C 748,110 748,150 806,150" fill="none" stroke="#EDE9FE" stroke-width="4.2"/>
      <path d="M 692,110 C 748,110 748,150 806,150" fill="none" stroke="#6D54CE" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#6D54CE"><animateMotion dur="2.4s" begin="-0.4s" repeatCount="indefinite"><mpath href="#c5"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="ai_gate bi_hub">
      <path id="c6" d="M 692,232 C 748,232 748,196 806,196" fill="none" stroke="#FEF3C7" stroke-width="4.2"/>
      <path d="M 692,232 C 748,232 748,196 806,196" fill="none" stroke="#D97706" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#D97706"><animateMotion dur="2.3s" begin="-1.1s" repeatCount="indefinite"><mpath href="#c6"/></animateMotion></circle>
    </g>

    <!-- Column 1 Nodes -->
    <g class="g-node" data-nid="src_sap">
      <rect x="20" y="46" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#BFDBFE" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="28" y="46.5" width="238" height="3.5" rx="1.8" fill="#2F5CA8"/>
      <text x="36" y="72" font-size="12.2" font-weight="800" fill="#0F172A">SAP Costing &amp; Master Data</text>
      <text x="36" y="89" font-size="10" fill="#475569">Standard BOM costs · Repeat pricing</text>
      <text x="36" y="106" font-size="9.5" font-weight="700" fill="#2F5CA8">ERP Single Source Baseline</text>
    </g>
    <g class="g-node" data-nid="src_pdf">
      <rect x="20" y="138" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#A7F3D0" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="28" y="138.5" width="238" height="3.5" rx="1.8" fill="#10B981"/>
      <text x="36" y="164" font-size="12.2" font-weight="800" fill="#0F172A">Supplier Quote PDFs</text>
      <text x="36" y="181" font-size="10" fill="#475569">pdfplumber + pypdf automated intake</text>
      <text x="36" y="198" font-size="9.5" font-weight="700" fill="#059669">Zero manual re-keying</text>
    </g>
    <g class="g-node" data-nid="src_crm">
      <rect x="20" y="230" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#BAE6FD" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="28" y="230.5" width="238" height="3.5" rx="1.8" fill="#0284C7"/>
      <text x="36" y="256" font-size="12.2" font-weight="800" fill="#0F172A">Salesforce CRM &amp; RFQs</text>
      <text x="36" y="273" font-size="10" fill="#475569">Win/loss logs · Turnaround timestamps</text>
      <text x="36" y="290" font-size="9.5" font-weight="700" fill="#0284C7">Global Regions (EMEA/Americas/APAC)</text>
    </g>

    <!-- Column 2 Nodes -->
    <g class="g-node" data-nid="gov_sp">
      <rect x="388" y="64" width="304" height="90" rx="13" fill="#FAF8FF" stroke="#C4B5FD" stroke-width="1.6" filter="url(#sh)"/>
      <rect x="396" y="64.5" width="288" height="4" rx="2" fill="#6D54CE"/>
      <text x="406" y="92" font-size="12.8" font-weight="800" fill="#1E1B4B">ETO SharePoint Governance Layer</text>
      <text x="406" y="111" font-size="10.2" fill="#475569">Naming standards · Schema checks · Ownership</text>
      <text x="406" y="131" font-size="9.8" font-weight="700" fill="#6D54CE">Automated Metadata Tagging &amp; Audit Trail</text>
    </g>
    <g class="g-node" data-nid="ai_gate">
      <rect x="388" y="182" width="304" height="100" rx="13" fill="#FFFBEB" stroke="#FCD34D" stroke-width="1.6" filter="url(#sh)"/>
      <rect x="396" y="182.5" width="288" height="4" rx="2" fill="#D97706"/>
      <text x="406" y="210" font-size="12.8" font-weight="800" fill="#78350F">Controlled AI Triage &amp; Human Gate</text>
      <text x="406" y="229" font-size="10.2" fill="#475569">Flags Cost &gt;+8% · Margin &lt;24% · Lead Slip</text>
      <text x="406" y="249" font-size="9.8" font-weight="700" fill="#B45309">Specialist Approval Required Before Sync</text>
      <text x="406" y="266" font-size="9.3" font-weight="600" fill="#64748B">Interactive Diff Table + Excel Audit Export</text>
    </g>

    <!-- Column 3 Hero Node -->
    <g class="g-node" data-nid="bi_hub">
      <rect x="806" y="94" width="274" height="158" rx="14" fill="#F0FDFA" stroke="#06B6D4" stroke-width="1.8" filter="url(#sh)"/>
      <rect x="814" y="94.5" width="258" height="4.5" rx="2" fill="#0891B2"/>
      <text x="824" y="124" font-size="13.5" font-weight="800" fill="#0F172A">GQS Control Tower &amp; BI</text>
      <text x="824" y="144" font-size="10.3" fill="#334155">• Live Margins, Win/Loss &amp; SLA Runway</text>
      <text x="824" y="162" font-size="10.3" fill="#334155">• Supplier Cost Overrun 80/20 Pareto</text>
      <text x="824" y="180" font-size="10.3" fill="#334155">• Historical Repeat-Part Price Lookup</text>
      <text x="824" y="198" font-size="10.3" fill="#334155">• What-If Alloy Shock &amp; AI Simulator</text>
      <text x="824" y="222" font-size="10.2" font-weight="800" fill="#0E7490">★ 1-Click 4-Slide Executive PPTX Deck</text>
    </g>
  </svg>

  <div class="insp" id="inspBox">
    <span class="insp-badge" id="inspBadge">ARCHITECTURE</span>
    <div>
      <div class="insp-t" id="inspTitle">Interactive GQS Data &amp; AI Enablement Pipeline</div>
      <div class="insp-d" id="inspDesc">Hover over any component above to inspect its governance rules, integration pattern, and commercial value.</div>
    </div>
  </div>
</div>

<script>
(function() {{
  const META = {meta_json};
  const nodes = Array.from(document.querySelectorAll('.g-node'));
  const flows = Array.from(document.querySelectorAll('.g-flow'));
  const bEl = document.getElementById('inspBadge');
  const tEl = document.getElementById('inspTitle');
  const dEl = document.getElementById('inspDesc');

  function setInsp(badge, col, title, desc) {{
    bEl.textContent = badge;
    bEl.style.color = col;
    bEl.style.background = col + '18';
    tEl.textContent = title;
    dEl.textContent = desc;
  }}

  nodes.forEach(n => {{
    const id = n.dataset.nid;
    n.addEventListener('mouseenter', () => {{
      const hitNodes = new Set([id]);
      flows.forEach(f => {{
        const list = (f.dataset.nodes || '').split(' ');
        const hit = list.includes(id);
        f.classList.toggle('dimmed', !hit);
        if (hit) list.forEach(x => hitNodes.add(x));
      }});
      nodes.forEach(n2 => n2.classList.toggle('dimmed', !hitNodes.has(n2.dataset.nid)));
      if (META[id]) setInsp(...META[id]);
    }});
    n.addEventListener('mouseleave', () => {{
      flows.forEach(f => f.classList.remove('dimmed'));
      nodes.forEach(n2 => n2.classList.remove('dimmed'));
      setInsp('ARCHITECTURE', '#2F5CA8', 'Interactive GQS Data & AI Enablement Pipeline', 'Hover over any component above to inspect its governance rules, integration pattern, and commercial value.');
    }});
  }});
}})();
</script>
</body>
</html>"""
