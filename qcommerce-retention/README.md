# RetainX: AI-Powered Digital Transformation Framework for Customer Retention in India's Quick Commerce Industry

**Type:** End-to-end consulting engagement (Accenture Strategy & Consulting style)
**Author:** [Your Name], IIT Hyderabad
**Duration:** [Month–Month 2026]
**Client archetype:** Indian quick-commerce platform ("QuickBasket" — a composite of Blinkit / Zepto / Swiggy Instamart / BB Now scale economics)

---

## The one-line pitch (for your resume)

> Built a reusable AI-powered customer retention framework for India's ₹95,000 Cr quick-commerce industry — churn prediction (ML), RFM/CLV segmentation, and GenAI intervention design on 500K+ real transactions — projecting 18–25% churn reduction and a 12-month payback, packaged as a full consulting engagement (report, financial model, dashboard, exec deck).

---

## Repository structure

```
qcommerce-retention/
├── docs/                      # Consulting documents (charter, industry analysis, RCA, roadmap)
│   ├── 01_project_charter.md
│   ├── 02_industry_analysis.md
│   ├── 03_dataset_decision_memo.md
│   └── ...
├── notebooks/                 # Python: EDA, RFM/CLV, churn model, segmentation
├── sql/                       # SQL analysis scripts (retention cohorts, funnel, basket)
├── data/                      # Raw + processed data (real public datasets only)
├── dashboards/                # Power BI design spec + interactive HTML dashboard
├── financial_model/           # Excel: cost-benefit, ROI, NPV, payback, sensitivity
├── deliverables/              # Final report (.docx), exec deck (.pptx), one-pager
└── README.md
```

## Engagement phases

| # | Phase | Status |
|---|-------|--------|
| 1 | Foundation: charter, industry analysis, dataset decision | ✅ Complete |
| 2 | Data engineering & EDA (Python + SQL) | ✅ Complete |
| 3 | Diagnosis: RFM, CLV, cohort retention, root cause, AS-IS maps | ✅ Complete |
| 4 | ML: churn prediction, segmentation, feature engineering | ✅ Complete |
| 5 | AI & GenAI opportunity strategy, TO-BE design | ✅ Complete |
| 6 | Financial model, ROI/NPV, risk, KPI framework | ✅ Complete |
| 7 | Packaging: report, exec deck, dashboard, GitHub | ✅ Complete |

## Tools

Python (pandas, scikit-learn, lifetimes, XGBoost) · SQL (DuckDB/PostgreSQL syntax) · Power BI (design spec + DAX) · Excel · Figma/Miro (journey & process maps) · GitHub

## Frameworks applied

Accenture Digital Transformation lens · Porter's Five Forces · McKinsey 7S · Value Chain · Customer Journey Mapping · Service Blueprint · AS-IS/TO-BE process mapping · RFM · CLV (BG/NBD + Gamma-Gamma) · AARRR · North Star Metric · Impact-Effort Matrix · CBA/ROI/NPV/Payback · Risk Matrix · Kotter 8-Step Change Model


## Final deliverables

| Deliverable | Path |
|---|---|
| Consulting report (33 pp, 14 exhibits, TOC) | `deliverables/RetainX_Consulting_Report.docx` |
| Executive deck (24 slides) | `deliverables/RetainX_Executive_Deck.pptx` |
| Interactive dashboard (self-contained HTML + Power BI spec) | `dashboards/retainx_dashboard.html` |
| Financial model (7 tabs, 116 live formulas) | `financial_model/retainx_financial_model.xlsx` |
| Analysis code (4 pipelines, .py + .ipynb) | `notebooks/` |
| SQL diagnostics (5 validated queries) | `sql/retention_diagnostics.sql` |
| Journey / process / architecture diagrams (mermaid) | `docs/maps/*.mmd` |

## Reproduce everything

```bash
pip install -r requirements.txt
# 1. fetch data: UCI Online Retail II -> data/ (script in notebooks/01)
python notebooks/01_eda_pipeline.py        # cleaning, cohorts, EDA charts
python notebooks/02_rfm_clv.py             # RFM, BG/NBD + Gamma-Gamma CLV
python notebooks/03_churn_model.py         # churn model, targeting matrix, K-Means
python notebooks/04_ai_opportunities.py    # AI portfolio, GenAI unit economics
python notebooks/05_build_financial_model.py  # Excel value case
```

## Headline results (all computed)

M1 cohort retention ~21% · 27.7% one-and-done · top 10% customers = 63.9% of revenue · churn model AUC 0.778, 2.2x lift · ₹121.7 Cr 5-yr NPV · 2.0x ROI · ~17-month payback · worst sensitivity corner still +₹14 Cr.
