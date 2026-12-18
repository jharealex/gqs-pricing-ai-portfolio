# Commercial Supply Chain, Pricing Analytics & Controlled AI Enablement Portfolio

**Author:** Alexander Cardenas — Supply Chain Data, Pricing Analytics & AI Enablement Specialist (Finland)

> **Privacy Notice:** This repository uses **100% synthetic commercial data** generated programmatically at runtime. Zero proprietary, client, or employer data is included.

## What This Application Demonstrates

Designed around real-world **Global Pricing, Proposals & Quotation Support (GQS)** workflows for Grinding Services ETO & Repeat Equipment across four global hubs (**Espoo, York PA, Sorocaba, and Vadodara**):

1. **Interactive GQS Architecture Roadmap:** Animated SVG pipeline tracing data lineage from SAP Costing, Supplier Quote PDFs, and Salesforce CRM through ETO SharePoint governance and a Controlled AI Human Gate into Executive BI.
2. **GQS Pricing, Margin & Win/Loss Control Tower:**
   - Elevated Bento 2.0 KPI cards with inline SVG trend sparklines & semantic delta badges
   - Signature Soft-Glass Margin & Outcome Cockpit + **Quarterly Win/Loss Trend & Loss-Driver diagnostics**
   - AI Turnaround SLA Runway, 80/20 Supplier Cost Pareto, and Repeat-Equipment Pricing Lookup
   - Interactive **Multi-Source Data Consolidation & Exception Triage Workbench**
   - Live Sidebar What-If Simulator (Alloy Cost Shock, AI Turnaround Cut, Target Margin) synced directly to a **1-click dynamic 4-slide Executive PowerPoint (`.pptx`) export**
3. **Automated Multi-Hub RFQ PDF Parser & Control Gate:** Generates 4 synthetic vendor quote PDFs (Espoo, York PA, Sorocaba, Vadodara) on demand or parses uploaded PDFs via `pdfplumber`, reconciles against SAP baselines, flags cost spikes (`>= +8%`) and margin floor breaches (`< 24%`), and exports a color-coded audited Excel workbook (`.xlsx`).
4. **Live Controlled AI Quote & Margin Triage Agent (Zero-API-Key):** Demonstrates multi-tool reasoning traces (`SAP`, `Salesforce Win/Loss SQL`, `ETO SharePoint Validator`, `Guardrail Policy`), Expected-Value (EV) repricing optimization scenarios, and auto-drafted supplier pushback emails & decision briefs locked behind explicit Human-in-the-Loop controls.
5. **Governance, AI Prioritization & Global Hub Adoption:** Business Value vs. Effort AI Priority Matrix, live ETO SharePoint regex naming validator, 4-Hub adoption telemetry, and a 30-60-90 Day Enablement Roadmap.

## Project Structure

```text
├── .streamlit/
│   └── config.toml                # Nordic Industrial Precision light theme
├── core/
│   ├── ai_agent.py                # Deterministic GQS AI Quote Triage & EV Repricing Agent
│   ├── governance_roadmap.py      # Animated SVG architecture & ETO SharePoint regex validator
│   ├── gqs_charts.py              # Soft-Glass Plotly charts, Win/Loss trend, Adoption & SVG sparklines
│   ├── pptx_exporter.py           # Dynamic 1-click 4-slide executive PowerPoint generator
│   ├── rfq_engine.py              # pdfplumber/pypdf extractor, SAP gate & Audit Excel builder
│   └── synthetic_data.py          # 4-Hub synthetic dataset, adoption telemetry & 4 ReportLab PDFs
├── app.py                         # Main Streamlit Bento 2.0 Control Tower
├── requirements.txt
└── README.md
