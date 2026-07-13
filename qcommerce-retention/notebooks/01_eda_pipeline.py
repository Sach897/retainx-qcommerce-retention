"""
RetainX · Phase 2 — Data Engineering & Exploratory Data Analysis
================================================================
Dataset: Online Retail II (UCI ML Repository, real transactions Dec 2009 – Dec 2011)
Purpose: Build the cleaned customer-transaction base and quantify the retention
         problem: repeat rates, cohort retention decay, inter-order gaps.

Run:  python notebooks/01_eda_pipeline.py
Outputs: data/clean_transactions.parquet, data/customer_orders.parquet,
         data/eda_summary.json, dashboards/fig_*.png
"""
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "dashboards"; FIG.mkdir(exist_ok=True)

# ----------------------------------------------------------------------
# 1. LOAD
# ----------------------------------------------------------------------
df = pd.read_parquet(ROOT / "data/raw_transactions.parquet")
raw_rows = len(df)

# ----------------------------------------------------------------------
# 2. CLEANING (every rule documented — this table goes in the report)
# ----------------------------------------------------------------------
log = {}
log["raw_rows"] = raw_rows

# 2.1 Drop rows without a customer id (guest checkouts — unusable for retention)
df = df.dropna(subset=["Customer ID"]); log["after_customer_id"] = len(df)

# 2.2 Remove cancellations/returns (Invoice starting with 'C') and non-product codes
df = df[~df["Invoice"].str.startswith("C")]
df = df[~df["StockCode"].str.upper().isin(
    ["POST","D","DOT","M","S","AMAZONFEE","B","CRUK","BANK CHARGES","ADJUST","ADJUST2","TEST001","TEST002"])]
log["after_cancellations_fees"] = len(df)

# 2.3 Positive quantity & price only
df = df[(df["Quantity"] > 0) & (df["Price"] > 0)]; log["after_qty_price"] = len(df)

# 2.4 Deduplicate exact repeats (double-scans)
df = df.drop_duplicates(); log["after_dedup"] = len(df)

# 2.5 Derived fields
df["Customer ID"] = df["Customer ID"].astype(int)
df["Revenue"] = df["Quantity"] * df["Price"]
df["InvoiceDate"] = pd.to_datetime(df["InvoiceDate"])
df["order_month"] = df["InvoiceDate"].dt.to_period("M")

df.to_parquet(ROOT / "data/clean_transactions.parquet")

# ----------------------------------------------------------------------
# 3. ORDER-LEVEL TABLE (one row per customer-invoice)
# ----------------------------------------------------------------------
orders = (df.groupby(["Customer ID", "Invoice"])
            .agg(order_date=("InvoiceDate", "min"),
                 revenue=("Revenue", "sum"),
                 items=("Quantity", "sum"),
                 lines=("StockCode", "nunique"))
            .reset_index()
            .sort_values(["Customer ID", "order_date"]))
orders["prev_date"] = orders.groupby("Customer ID")["order_date"].shift(1)
orders["gap_days"] = (orders["order_date"] - orders["prev_date"]).dt.days
orders.to_parquet(ROOT / "data/customer_orders.parquet")

# ----------------------------------------------------------------------
# 4. HEADLINE EDA NUMBERS
# ----------------------------------------------------------------------
n_cust = orders["Customer ID"].nunique()
n_orders = len(orders)
span = (df["InvoiceDate"].min(), df["InvoiceDate"].max())
orders_per_cust = orders.groupby("Customer ID").size()
one_and_done = (orders_per_cust == 1).mean()
aov = orders["revenue"].median()
gap_med = orders["gap_days"].median()
gap_p90 = orders["gap_days"].quantile(0.90)

summary = {
    "cleaning_log": log,
    "customers": int(n_cust),
    "orders": int(n_orders),
    "date_min": str(span[0].date()), "date_max": str(span[1].date()),
    "median_AOV": round(float(aov), 2),
    "mean_orders_per_customer": round(float(orders_per_cust.mean()), 2),
    "one_and_done_pct": round(float(one_and_done) * 100, 1),
    "median_interorder_gap_days": float(gap_med),
    "p90_interorder_gap_days": float(gap_p90),
    "revenue_total": round(float(orders["revenue"].sum()), 0),
    "top10pct_customer_revenue_share": round(float(
        orders.groupby("Customer ID")["revenue"].sum().sort_values(ascending=False)
              .pipe(lambda s: s.head(int(len(s)*0.10)).sum() / s.sum()) * 100), 1),
}

# ----------------------------------------------------------------------
# 5. COHORT RETENTION MATRIX (monthly acquisition cohorts)
# ----------------------------------------------------------------------
first = orders.groupby("Customer ID")["order_date"].min().dt.to_period("M").rename("cohort")
o = orders.join(first, on="Customer ID")
o["month_index"] = (o["order_date"].dt.to_period("M") - o["cohort"]).apply(lambda p: p.n)
cohort = (o.groupby(["cohort", "month_index"])["Customer ID"].nunique().unstack(fill_value=0))
cohort_pct = cohort.div(cohort[0], axis=0) * 100
cohort_pct.round(1).to_csv(ROOT / "data/cohort_retention_matrix.csv")

summary["retention_m1_avg"] = round(float(cohort_pct.iloc[:-1, 1].mean()), 1)
summary["retention_m3_avg"] = round(float(cohort_pct.iloc[:-3, 3].mean()), 1)
summary["retention_m6_avg"] = round(float(cohort_pct.iloc[:-6, 6].mean()), 1)
summary["retention_m12_avg"] = round(float(cohort_pct.iloc[:-12, 12].mean()), 1)

with open(ROOT / "data/eda_summary.json", "w") as f:
    json.dump(summary, f, indent=2)
print(json.dumps(summary, indent=2))

# ----------------------------------------------------------------------
# 6. CHARTS (report-grade, consistent style)
# ----------------------------------------------------------------------
plt.rcParams.update({"figure.dpi": 140, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})
NAVY, ORANGE = "#0f2d52", "#e8762c"

# 6.1 Cohort retention heatmap
fig, ax = plt.subplots(figsize=(11, 7))
m = cohort_pct.iloc[:, :13]
im = ax.imshow(m.values, aspect="auto", cmap="Blues", vmin=0, vmax=60)
ax.set_xticks(range(13)); ax.set_xticklabels(range(13))
ax.set_yticks(range(len(m))); ax.set_yticklabels([str(i) for i in m.index], fontsize=7)
for i in range(len(m)):
    for j in range(13):
        v = m.values[i, j]
        if j <= i + 12 and not np.isnan(v) and (j==0 or v>0):
            ax.text(j, i, f"{v:.0f}", ha="center", va="center", fontsize=6,
                    color="white" if v > 35 else "#333")
ax.set_xlabel("Months since acquisition"); ax.set_ylabel("Acquisition cohort")
ax.set_title("Cohort Retention Matrix (%) — the retention cliff is in Month 1")
fig.colorbar(im, ax=ax, shrink=0.8, label="% of cohort active")
fig.tight_layout(); fig.savefig(FIG / "fig_cohort_heatmap.png"); plt.close(fig)

# 6.2 Average retention decay curve
avg_curve = [cohort_pct.iloc[:len(cohort_pct)-k or None, k].mean() if k>0 else 100 for k in range(13)]
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(range(13), avg_curve, marker="o", color=NAVY, lw=2)
ax.axhline(avg_curve[3], color=ORANGE, ls="--", lw=1)
ax.annotate(f"M3 retention ≈ {avg_curve[3]:.0f}%", (3, avg_curve[3]), xytext=(5, avg_curve[3]+8),
            arrowprops=dict(arrowstyle="->", color=ORANGE), color=ORANGE)
ax.set_xlabel("Months since first order"); ax.set_ylabel("% of cohort still ordering")
ax.set_title("Average Retention Decay — most value is lost in the first 90 days")
fig.tight_layout(); fig.savefig(FIG / "fig_retention_curve.png"); plt.close(fig)

# 6.3 Orders-per-customer distribution (one-and-done problem)
fig, ax = plt.subplots(figsize=(8, 4.5))
vc = orders_per_cust.clip(upper=15).value_counts().sort_index()
labels = [str(i) for i in vc.index[:-1]] + ["15+"]
colors = [ORANGE if i == 1 else NAVY for i in vc.index]
ax.bar(labels, vc.values, color=colors)
ax.set_xlabel("Lifetime orders per customer"); ax.set_ylabel("Customers")
ax.set_title(f"'One-and-done' problem: {one_and_done*100:.0f}% of customers never order twice")
fig.tight_layout(); fig.savefig(FIG / "fig_orders_per_customer.png"); plt.close(fig)

# 6.4 Inter-order gap distribution (basis of the churn label)
fig, ax = plt.subplots(figsize=(8, 4.5))
g = orders["gap_days"].dropna()
ax.hist(g.clip(upper=200), bins=60, color=NAVY)
ax.axvline(gap_med, color=ORANGE, ls="-", lw=1.5, label=f"median = {gap_med:.0f}d")
ax.axvline(gap_p90, color="red", ls="--", lw=1.5, label=f"p90 = {gap_p90:.0f}d → churn threshold")
ax.legend(); ax.set_xlabel("Days between consecutive orders"); ax.set_ylabel("Order pairs")
ax.set_title("Inter-Order Gap Distribution — empirical basis for the churn definition")
fig.tight_layout(); fig.savefig(FIG / "fig_interorder_gap.png"); plt.close(fig)

# 6.5 Revenue concentration (Pareto)
rev = orders.groupby("Customer ID")["revenue"].sum().sort_values(ascending=False)
cum = rev.cumsum() / rev.sum() * 100
x = np.arange(1, len(cum)+1) / len(cum) * 100
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.plot(x, cum.values, color=NAVY, lw=2)
ax.axvline(10, color=ORANGE, ls="--"); ax.axhline(summary["top10pct_customer_revenue_share"], color=ORANGE, ls="--")
ax.annotate(f"Top 10% of customers = {summary['top10pct_customer_revenue_share']:.0f}% of revenue",
            (12, summary["top10pct_customer_revenue_share"]-8), color=ORANGE)
ax.set_xlabel("% of customers (ranked by value)"); ax.set_ylabel("Cumulative % of revenue")
ax.set_title("Revenue Concentration — why retention must be CLV-weighted")
fig.tight_layout(); fig.savefig(FIG / "fig_pareto.png"); plt.close(fig)

print("\nCharts saved:", sorted(p.name for p in FIG.glob("fig_*.png")))
