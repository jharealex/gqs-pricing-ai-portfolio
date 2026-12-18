"""
Interactive Animated SVG GQS Architecture Roadmap & ETO SharePoint Naming Validator.

Demonstrates end-to-end commercial data governance across Global GQS Hubs
(Espoo, FI · York, PA · Sorocaba, BR · Vadodara, IN):
  01. Multi-Source Commercial Ingestion (SAP Costing, Supplier PDFs, Salesforce CRM)
  02. ETO SharePoint Governance, Cleaning & Controlled AI Agent Human Gate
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
        issues.append(
            f"Expected 5 underscore-separated segments ([Region]_[Equip]_[RFQ-ID]_[Rev]_[Status]), found {len(tokens)}."
        )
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
    """Build an interactive, animated Nordic Industrial Precision SVG roadmap for GQS Enablement."""
    node_meta = {
        "src_sap": (
            "SOURCE · ERP", "#2F5CA8",
            "SAP S/4HANA Costing & Master Data",
            "Standardized Grinding Services BOM costs, historical repeat-part rates, and supplier frame-agreement baselines.",
        ),
        "src_pdf": (
            "SOURCE · UNSTRUCTURED", "#059669",
            "Supplier Quote PDFs & Spec Sheets",
            "Incoming vendor PDF quotations parsed via Python/pdfplumber into structured commercial fields with zero manual re-keying.",
        ),
        "src_crm": (
            "SOURCE · CRM", "#0284C7",
            "Salesforce CRM Opportunities",
            "Global RFQ intake across Espoo, York PA, Sorocaba & Vadodara hubs — tracking win/loss reasons and turnaround timestamps.",
        ),
        "gov_sp": (
            "GOVERNANCE · SHAREPOINT", "#6D54CE",
            "ETO SharePoint Single Source of Truth",
            "Enforces [Region]_[Equip]_[RFQ-ID]_[Rev]_[Status] taxonomy, role-based access, quarantine rejects, and audit versioning.",
        ),
        "ai_gate": (
            "CONTROLLED AI · HUMAN GATE", "#D97706",
            "AI Quote-Triage Agent & Human Approval Gate",
            "Runs SAP & Win-Loss tool checks, optimizes EV pricing scenarios, flags >+8% cost spikes or <24% margins, and holds exceptions for human sign-off.",
        ),
        "bi_hub": (
            "DELIVERABLE · ANALYTICS", "#0891B2",
            "GQS Commercial Control Tower & Power BI",
            "Executive margins, Win/Loss trends, SLA runway, 80/20 supplier Pareto, What-If simulator, Adoption tracking, and 1-click PPTX deck.",
        ),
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
    font-family: 'Plus Jakarta Sans', 'Segoe UI', -apple-system, BlinkMacSystemFont, Inter, sans-serif;
    color: #0F172A;
    overflow: hidden;
  }}
  .arch-wrap {{
    border-radius: 16px;
    border: 1px solid #E2E8F0;
    background:
      radial-gradient(ellipse 40% 45% at 8% 8%, rgba(8,145,178,0.06), transparent 70%),
      radial-gradient(ellipse 40% 45% at 92% 12%, rgba(217,119,6,0.06), transparent 70%),
      linear-gradient(180deg, #FFFFFF 0%, #F8FAFC 100%);
    padding: 14px 16px 12px 16px;
    box-shadow: 0 4px 20px -10px rgba(15, 23, 42, 0.10);
  }}
  .arch-top {{
    display: flex;
    justify-content: space-between;
    align-items: center;
    margin-bottom: 8px;
    flex-wrap: wrap;
    gap: 8px;
  }}
  .arch-title {{ font-size: 13.5px; font-weight: 800; color: #0F172A; letter-spacing: -0.2px; }}
  .arch-sub {{ font-size: 11px; color: #64748B; font-weight: 500; }}
  .arch-tag {{
    font-size: 10.5px; font-weight: 700; color: #0E7490;
    background: #ECFEFF; border: 1px solid #A5F3FC;
    padding: 3px 10px; border-radius: 999px;
    display: inline-flex; align-items: center; gap: 6px;
  }}
  .pulse-dot {{
    width: 7px; height: 7px; border-radius: 50%; background: #10B981;
    box-shadow: 0 0 0 3px rgba(16,185,129,0.22);
  }}
  @keyframes dashFlow {{ to {{ stroke-dashoffset: -32; }} }}
  .flow-dash {{ animation: dashFlow 1.3s linear infinite; }}
  .g-node {{ cursor: pointer; transition: opacity 0.2s ease, transform 0.2s ease; transform-box: fill-box; transform-origin: center; }}
  .g-node:hover {{ transform: translateY(-2.5px); }}
  .g-flow {{ transition: opacity 0.2s ease; }}
  .dimmed {{ opacity: 0.18 !important; }}
  .insp {{
    margin-top: 8px;
    padding: 10px 14px;
    border-radius: 11px;
    background: #FFFFFF;
    border: 1px solid #E2E8F0;
    display: flex;
    align-items: center;
    gap: 11px;
  }}
  .insp-badge {{
    font-size: 9.5px; font-weight: 800; padding: 4px 10px;
    border-radius: 999px; background: #ECFEFF; color: #0E7490; white-space: nowrap;
  }}
  .insp-t {{ font-size: 12px; font-weight: 800; color: #0F172A; }}
  .insp-d {{ font-size: 11px; color: #475569; margin-top: 1px; line-height: 1.35; }}
</style>
</head>
<body>
<div class="arch-wrap">
  <div class="arch-top">
    <div>
      <div class="arch-title">End-to-End GQS Data Foundation, Governance &amp; Controlled AI Architecture</div>
      <div class="arch-sub">Hover over any component to inspect lineage, guardrails &amp; global hub handoffs (Espoo · York · Sorocaba · Vadodara)</div>
    </div>
    <span class="arch-tag"><span class="pulse-dot"></span>Live Pipeline · 100% Synthetic Data</span>
  </div>

  <svg viewBox="0 0 1100 326" width="100%" height="auto" style="display:block;overflow:visible;">
    <defs>
      <filter id="sh" x="-8%" y="-12%" width="116%" height="136%">
        <feDropShadow dx="0" dy="4" stdDeviation="4.5" flood-color="#0F172A" flood-opacity="0.06"/>
      </filter>
    </defs>

    <!-- Column Pills -->
    <rect x="26" y="6" width="242" height="22" rx="11" fill="#F1F5F9" stroke="#CBD5E1"/>
    <text x="147" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#334155">01 · MULTI-SOURCE COMMERCIAL DATA</text>

    <rect x="388" y="6" width="304" height="22" rx="11" fill="#FFFBEB" stroke="#FCD34D"/>
    <text x="540" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#B45309">02 · GOVERNANCE &amp; CONTROLLED AI AGENT</text>

    <rect x="806" y="6" width="274" height="22" rx="11" fill="#ECFEFF" stroke="#A5F3FC"/>
    <text x="943" y="20.5" text-anchor="middle" font-size="9.5" font-weight="800" fill="#0E7490">03 · EXECUTIVE DECISION &amp; ADOPTION</text>

    <!-- Animated S-Curve Cables -->
    <g class="g-flow" data-nodes="src_sap gov_sp">
      <path id="c1" d="M 274,82 C 330,82 330,104 388,104" fill="none" stroke="#DBEAFE" stroke-width="4"/>
      <path d="M 274,82 C 330,82 330,104 388,104" fill="none" stroke="#2F5CA8" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#2F5CA8"><animateMotion dur="2.5s" repeatCount="indefinite"><mpath href="#c1"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="src_pdf ai_gate">
      <path id="c2" d="M 274,174 C 330,174 330,224 388,224" fill="none" stroke="#D1FAE5" stroke-width="4"/>
      <path d="M 274,174 C 330,174 330,224 388,224" fill="none" stroke="#10B981" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#10B981"><animateMotion dur="2.2s" begin="-0.7s" repeatCount="indefinite"><mpath href="#c2"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="src_crm gov_sp">
      <path id="c3" d="M 274,266 C 332,266 332,126 388,126" fill="none" stroke="#E0F2FE" stroke-width="4"/>
      <path d="M 274,266 C 332,266 332,126 388,126" fill="none" stroke="#0284C7" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#0284C7"><animateMotion dur="2.8s" begin="-1.2s" repeatCount="indefinite"><mpath href="#c3"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="gov_sp ai_gate">
      <path id="c4" d="M 540,154 L 540,182" fill="none" stroke="#EDE9FE" stroke-width="4"/>
      <path d="M 540,154 L 540,182" fill="none" stroke="#6D54CE" stroke-width="2" stroke-dasharray="5 7" class="flow-dash"/>
    </g>
    <g class="g-flow" data-nodes="gov_sp bi_hub">
      <path id="c5" d="M 692,110 C 748,110 748,150 806,150" fill="none" stroke="#EDE9FE" stroke-width="4"/>
      <path d="M 692,110 C 748,110 748,150 806,150" fill="none" stroke="#6D54CE" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#6D54CE"><animateMotion dur="2.4s" begin="-0.4s" repeatCount="indefinite"><mpath href="#c5"/></animateMotion></circle>
    </g>
    <g class="g-flow" data-nodes="ai_gate bi_hub">
      <path id="c6" d="M 692,232 C 748,232 748,196 806,196" fill="none" stroke="#FEF3C7" stroke-width="4"/>
      <path d="M 692,232 C 748,232 748,196 806,196" fill="none" stroke="#D97706" stroke-width="2" stroke-dasharray="6 10" class="flow-dash"/>
      <circle r="3.4" fill="#D97706"><animateMotion dur="2.3s" begin="-1.1s" repeatCount="indefinite"><mpath href="#c6"/></animateMotion></circle>
    </g>

    <!-- Column 1 Nodes -->
    <g class="g-node" data-nid="src_sap">
      <rect x="20" y="46" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2" filter="url(#sh)"/>
      <rect x="28" y="46.5" width="238" height="3.5" rx="1.8" fill="#2F5CA8"/>
      <text x="36" y="72" font-size="12.2" font-weight="800" fill="#0F172A">SAP Costing &amp; Master Data</text>
      <text x="36" y="89" font-size="10" fill="#475569">Standard BOM costs · Repeat pricing</text>
      <text x="36" y="106" font-size="9.5" font-weight="700" fill="#2F5CA8">ERP Single Source Baseline</text>
    </g>
    <g class="g-node" data-nid="src_pdf">
      <rect x="20" y="138" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2" filter="url(#sh)"/>
      <rect x="28" y="138.5" width="238" height="3.5" rx="1.8" fill="#10B981"/>
      <text x="36" y="164" font-size="12.2" font-weight="800" fill="#0F172A">Supplier Quote PDFs</text>
      <text x="36" y="181" font-size="10" fill="#475569">pdfplumber + pypdf automated intake</text>
      <text x="36" y="198" font-size="9.5" font-weight="700" fill="#059669">Zero manual re-keying</text>
    </g>
    <g class="g-node" data-nid="src_crm">
      <rect x="20" y="230" width="254" height="72" rx="12" fill="#FFFFFF" stroke="#CBD5E1" stroke-width="1.2" filter="url(#sh)"/>
      <rect x="28" y="230.5" width="238" height="3.5" rx="1.8" fill="#0284C7"/>
      <text x="36" y="256" font-size="12.2" font-weight="800" fill="#0F172A">Salesforce CRM &amp; RFQs</text>
      <text x="36" y="273" font-size="10" fill="#475569">Win/loss logs · Turnaround SLAs</text>
      <text x="36" y="290" font-size="9.5" font-weight="700" fill="#0284C7">Espoo · York · Sorocaba · Vadodara</text>
    </g>

    <!-- Column 2 Nodes -->
    <g class="g-node" data-nid="gov_sp">
      <rect x="388" y="64" width="304" height="90" rx="13" fill="#FFFFFF" stroke="#C4B5FD" stroke-width="1.4" filter="url(#sh)"/>
      <rect x="396" y="64.5" width="288" height="4" rx="2" fill="#6D54CE"/>
      <text x="406" y="92" font-size="12.8" font-weight="800" fill="#0F172A">ETO SharePoint Governance Layer</text>
      <text x="406" y="111" font-size="10.2" fill="#475569">Naming standards · Schema checks · Ownership</text>
      <text x="406" y="131" font-size="9.8" font-weight="700" fill="#6D54CE">Automated Metadata Tagging &amp; Quarantine</text>
    </g>
    <g class="g-node" data-nid="ai_gate">
      <rect x="388" y="182" width="304" height="100" rx="13" fill="#FFFDF7" stroke="#F59E0B" stroke-width="1.5" filter="url(#sh)"/>
      <rect x="396" y="182.5" width="288" height="4" rx="2" fill="#D97706"/>
      <text x="406" y="210" font-size="12.8" font-weight="800" fill="#0F172A">Controlled AI Triage &amp; Human Gate</text>
      <text x="406" y="229" font-size="10.2" fill="#475569">Cost &gt;+8% · Margin &lt;24% · EV Price Copilot</text>
      <text x="406" y="249" font-size="9.8" font-weight="700" fill="#B45309">Specialist Approval Required Before Sync</text>
      <text x="406" y="266" font-size="9.3" font-weight="600" fill="#64748B">Live Tool Trace + Supplier Email &amp; Audit Excel</text>
    </g>

    <!-- Column 3 Hero Node -->
    <g class="g-node" data-nid="bi_hub">
      <rect x="806" y="88" width="274" height="170" rx="14" fill="#FFFFFF" stroke="#0891B2" stroke-width="1.6" filter="url(#sh)"/>
      <rect x="814" y="88.5" width="258" height="4.5" rx="2" fill="#0891B2"/>
      <text x="824" y="118" font-size="13.5" font-weight="800" fill="#0F172A">GQS Control Tower &amp; BI</text>
      <text x="824" y="138" font-size="10.3" fill="#334155">• Live Margins, Win/Loss &amp; SLA Runway</text>
      <text x="824" y="156" font-size="10.3" fill="#334155">• Supplier Cost Overrun 80/20 Pareto</text>
      <text x="824" y="174" font-size="10.3" fill="#334155">• Data Quality Exception Triage Bench</text>
      <text x="824" y="192" font-size="10.3" fill="#334155">• Global Hub Adoption &amp; What-If Sim</text>
      <text x="824" y="218" font-size="10.2" font-weight="800" fill="#0E7490">★ 1-Click Dynamic 4-Slide PPTX Deck</text>
      <text x="824" y="238" font-size="9.5" font-weight="600" fill="#64748B">Power BI · SharePoint · SAP · AI Ready</text>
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
      setInsp('ARCHITECTURE', '#0E7490', 'Interactive GQS Data & AI Enablement Pipeline', 'Hover over any component above to inspect its governance rules, integration pattern, and commercial value.');
    }});
  }});
}})();
</script>
</body>
</html>"""
