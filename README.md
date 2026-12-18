# Commercial Supply Chain, Pricing Analytics & AI Enablement Portfolio

**Author:** Alexander Cardenas — Supply Chain, Data Governance & AI Enablement Specialist (Finland)

> **Privacy Notice:** This repository uses **100% synthetic commercial data** generated programmatically at runtime. Zero proprietary, client, or employer data is included.

## What This Application Demonstrates

1. **Interactive GQS Architecture Roadmap:** Animated SVG pipeline illustrating end-to-end data flow from SAP Costing, Supplier Quote PDFs, and Salesforce CRM through ETO SharePoint governance and a Human-in-the-Loop AI gate into Executive BI.
2. **GQS Pricing & Turnaround SLA Control Tower:** Real-time margins, regional command scorecards, AI turnaround runway, 80/20 supplier cost-variance Pareto, searchable historical repeat-equipment pricing reference, sidebar What-If simulator, and **1-click 4-slide Executive PowerPoint (`.pptx`) export**.
3. **Automated Supplier Quote PDF Parser & Control Gate:** Generates 3 synthetic vendor quote PDFs on demand (or accepts user uploads), extracts structured commercial fields using `pdfplumber`, reconciles against SAP baselines, flags cost spikes (`>= +8%`) and margin floor breaches (`< 24%`), and exports an audited multi-tab Excel workbook (`.xlsx`).
4. **AI Use-Case Prioritization & ETO SharePoint Governance:** Business Value vs. Effort prioritization matrix paired with a live ETO SharePoint filename regex validator (`[Region]_[Equip]_[RFQ-ID]_[Rev]_[Status].[ext]`).

## Run Locally

```bash
python -m venv .venv
# Windows:
.\.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

## Deploy Free on Streamlit Community Cloud

1. Push this folder to a public GitHub repository.
2. Open [share.streamlit.io](https://share.streamlit.io) and sign in with GitHub.
3. Click **Create app**, select this repository, set main file path to `app.py`, and deploy.
