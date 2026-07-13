# Phase 2 Findings — Data Engineering & EDA
### RetainX Engagement · Document 04 · (All numbers computed from real data — reproducible via `notebooks/01_eda_pipeline.py` and `sql/retention_diagnostics.sql`)

## 1. Data Foundation

**Source:** Online Retail II (UCI), real transactions Dec 2009 – Dec 2011 (behavioral base; Indian economics calibrated per Doc 03).

**Cleaning waterfall (audit trail):**

| Step | Rows | Removed | Rule |
|---|---|---|---|
| Raw | 1,067,371 | — | — |
| Registered customers only | 824,364 | 243,007 | Guest checkouts have no retention identity |
| Remove cancellations & fee lines | 802,966 | 21,398 | Invoice 'C*' + non-product StockCodes (POST, M, BANK CHARGES…) |
| Positive qty & price | 802,904 | 62 | Data-entry errors |
| Deduplicate | 776,844 | 26,060 | Exact duplicate scans |

**Final analytical base:** 776,844 line items → **36,600 orders** from **5,853 customers** over 24 months. Median AOV £302.7 (wholesale-skewed; monetary values are re-based to Indian AOV ₹450–710 in the financial model — behavior, not currency, is what transfers).

## 2. The Retention Problem, Quantified (the "burning platform" slide)

| Finding | Number | So-what |
|---|---|---|
| One-and-done customers | **27.7%** never place a 2nd order | First-repeat conversion is the cheapest CLV lever |
| Repeat funnel (order 2/3/5/10) | **72.3% / 56.2% / 36.6% / 16.4%** | Steepest drop is order 1→3: the "habit formation window" |
| Month-1 cohort retention | **~21%** avg (heatmap: `fig_cohort_heatmap.png`) | The retention cliff is immediate, not gradual |
| Month-3 / M6 / M12 retention | **~22% / 18% / 18%** | Curve flattens after M3 → survivors of the first 90 days become loyalists. All value leakage is front-loaded — matching q-commerce industry pattern (~50–65% 90-day lapse) |
| Currently churned (90-day rule) | **50.7% of customers**, holding 19.3% of lifetime revenue | Half the base is already gone; but 80.7% of revenue sits with actives — protect it |
| Revenue concentration | **Top 10% of customers = 63.9% of revenue** | Untargeted promos are mathematically wasteful; retention must be CLV-weighted |
| Median / p90 inter-order gap | **25 days / 135 days** | Empirical basis for churn threshold (90d sits between them) and for early-warning triggers (recency > 2× personal avg gap) |
| **Value at risk right now** | **45 top-decile customers, £649K lifetime revenue, silent ~92 days on average** | This is the priority intervention list — the churn model (Phase 4) generalizes exactly this logic |

## 3. Three insights that drive the rest of the engagement

1. **The battle is won or lost in the first 90 days.** Retention decays ~79 points in month 1 then flattens; a customer who reaches order #3 has a >65% chance of reaching order #5. → TO-BE design (Phase 5) centers on an *onboarding-to-habit* journey (orders 1–3), not generic loyalty.
2. **Value-weighted churn ≠ headcount churn.** 50.7% of customers churned but took only 19.3% of revenue with them — most churners were low-value anyway. Blasting win-back coupons at all of them is why retention ROI is <1. → The model must rank by **CLV × churn probability**, not churn probability alone.
3. **Personal rhythm beats global thresholds.** Median gap is 25 days but the distribution is long-tailed; a monthly buyer silent for 60 days is at risk while a quarterly buyer isn't. → Feature engineering (Phase 4) uses *relative recency* (recency ÷ personal avg gap) as a core predictor.

## 4. Artifacts produced in this phase

| Artifact | Path |
|---|---|
| Cleaned line-item table | `data/clean_transactions.parquet` |
| Customer-order table (with gaps) | `data/customer_orders.parquet` |
| Cohort retention matrix (CSV) | `data/cohort_retention_matrix.csv` |
| EDA summary (JSON, machine-readable) | `data/eda_summary.json` |
| Python pipeline | `notebooks/01_eda_pipeline.py` (+ notebook version) |
| SQL diagnostics (5 queries, validated) | `sql/retention_diagnostics.sql` |
| Report-grade charts (5) | `dashboards/fig_*.png` |

## 5. Data Dictionary

**clean_transactions.parquet** (776,844 rows)

| Column | Type | Description |
|---|---|---|
| Invoice | string | Order identifier (cancellations already removed) |
| StockCode / Description | string | Product SKU / name |
| Quantity, Price | int, float | Units and unit price (both > 0) |
| InvoiceDate | timestamp | Transaction time |
| Customer ID | int | Retention identity (5,853 unique) |
| Country | string | Shipping country |
| Revenue | float | Quantity × Price |
| order_month | period | Calendar month key |

**customer_orders.parquet** (36,600 rows — one per customer-invoice)

| Column | Type | Description |
|---|---|---|
| order_date | timestamp | First scan time of the invoice |
| revenue / items / lines | float/int/int | Order value, units, distinct SKUs |
| prev_date, gap_days | timestamp, float | Previous order & inter-order gap → churn/recency features |
