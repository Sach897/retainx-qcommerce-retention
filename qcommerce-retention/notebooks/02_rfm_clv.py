"""
RetainX · Phase 3 — Diagnosis: RFM Segmentation + CLV (BG/NBD + Gamma-Gamma)
============================================================================
Inputs : data/customer_orders.parquet
Outputs: data/customer_master.parquet  (RFM scores, segment, P(alive), 12m CLV)
         data/segment_summary.csv, dashboards/fig_segments.png,
         dashboards/fig_palive_validation.png, dashboards/fig_clv_dist.png
"""
import pandas as pd, numpy as np, json, pathlib, warnings
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from lifetimes import BetaGeoFitter, GammaGammaFitter
from lifetimes.utils import summary_data_from_transaction_data

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "dashboards"
NAVY, ORANGE = "#0f2d52", "#e8762c"
plt.rcParams.update({"figure.dpi": 140, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})

orders = pd.read_parquet(ROOT / "data/customer_orders.parquet")
snap = orders["order_date"].max()

# ----------------------------------------------------------------------
# 1. RFM TABLE
# ----------------------------------------------------------------------
rfm = (orders.groupby("Customer ID")
       .agg(last=("order_date", "max"), first=("order_date", "min"),
            frequency_total=("Invoice", "count"), monetary=("revenue", "sum"),
            aov=("revenue", "mean"), avg_gap=("gap_days", "mean"))
       .reset_index())
rfm["recency_days"] = (snap - rfm["last"]).dt.days
rfm["tenure_days"] = (snap - rfm["first"]).dt.days

# Quintile scores (5 = best). Recency reversed.
rfm["R"] = pd.qcut(rfm["recency_days"], 5, labels=[5, 4, 3, 2, 1]).astype(int)
rfm["F"] = pd.qcut(rfm["frequency_total"].rank(method="first"), 5, labels=[1, 2, 3, 4, 5]).astype(int)
rfm["M"] = pd.qcut(rfm["monetary"], 5, labels=[1, 2, 3, 4, 5]).astype(int)

def segment(row):
    r, f = row["R"], row["F"]
    if r >= 4 and f >= 4: return "Champions"
    if r >= 3 and f >= 4: return "Loyal Customers"
    if r >= 4 and f in (2, 3): return "Potential Loyalists"
    if r >= 4 and f == 1: return "New Customers"
    if r == 3 and f in (2, 3): return "Need Attention"
    if r == 2 and f >= 3: return "At Risk"
    if r == 1 and f >= 4: return "Can't Lose Them"
    if r == 2 and f <= 2: return "About to Sleep"
    return "Hibernating / Lost"

rfm["segment"] = rfm.apply(segment, axis=1)

# ----------------------------------------------------------------------
# 2. BG/NBD + GAMMA-GAMMA CLV
# ----------------------------------------------------------------------
tx = orders.rename(columns={"Customer ID": "cust"})[["cust", "order_date", "revenue"]]
summ = summary_data_from_transaction_data(
    tx, "cust", "order_date", monetary_value_col="revenue",
    observation_period_end=snap, freq="D")

bgf = BetaGeoFitter(penalizer_coef=0.001)
bgf.fit(summ["frequency"], summ["recency"], summ["T"])

# P(alive) today + expected purchases next 90 days
summ["p_alive"] = bgf.conditional_probability_alive(summ["frequency"], summ["recency"], summ["T"])
summ["exp_orders_90d"] = bgf.conditional_expected_number_of_purchases_up_to_time(
    90, summ["frequency"], summ["recency"], summ["T"])

# Gamma-Gamma on repeat customers with positive monetary value
gg_mask = (summ["frequency"] > 0) & (summ["monetary_value"] > 0)
ggf = GammaGammaFitter(penalizer_coef=0.001)
ggf.fit(summ.loc[gg_mask, "frequency"], summ.loc[gg_mask, "monetary_value"])
summ["exp_aov"] = np.nan
summ.loc[gg_mask, "exp_aov"] = ggf.conditional_expected_average_profit(
    summ.loc[gg_mask, "frequency"], summ.loc[gg_mask, "monetary_value"])

# 12-month CLV = E[orders next 365d] x E[AOV] x contribution margin, discounted.
# NOTE: lifetimes' built-in customer_lifetime_value() yields negative values here
# because fitted Gamma-Gamma q < 1 makes the zero-repeat prior mean undefined —
# a documented pitfall. We therefore compute CLV explicitly and, for customers
# with no repeat purchase, use their observed first-order value as E[AOV].
summ["exp_orders_365d"] = bgf.conditional_expected_number_of_purchases_up_to_time(
    365, summ["frequency"], summ["recency"], summ["T"])
first_order_value = tx.sort_values("order_date").groupby("cust")["revenue"].first()
summ["exp_aov_filled"] = summ["exp_aov"].fillna(first_order_value)
DISCOUNT = 0.94   # midpoint annual discount factor (~12% rate)
CM = 0.20         # contribution margin (calibrated to Indian q-commerce in Phase 6)
summ["clv_12m_revenue"] = summ["exp_orders_365d"] * summ["exp_aov_filled"] * DISCOUNT
summ["clv_12m_cm"] = (summ["clv_12m_revenue"] * CM).clip(lower=0)

master = rfm.merge(summ.reset_index().rename(columns={"cust": "Customer ID"}),
                   on="Customer ID", how="left")
master["churn_90d_label"] = (master["recency_days"] > 90).astype(int)
master["value_decile"] = pd.qcut(master["clv_12m_cm"].rank(method="first"), 10,
                                 labels=range(10, 0, -1)).astype(int)
master.to_parquet(ROOT / "data/customer_master.parquet")

# ----------------------------------------------------------------------
# 3. VALIDATE CHURN LABEL vs P(alive)
# ----------------------------------------------------------------------
val = master.dropna(subset=["p_alive"])
palive_churned = val.loc[val["churn_90d_label"] == 1, "p_alive"].mean()
palive_active = val.loc[val["churn_90d_label"] == 0, "p_alive"].mean()
# Rank-based validation: does P(alive) separate the label? (AUC)
from sklearn.metrics import roc_auc_score
auc = roc_auc_score(val["churn_90d_label"], 1 - val["p_alive"])

# ----------------------------------------------------------------------
# 4. SEGMENT SUMMARY (the money table)
# ----------------------------------------------------------------------
seg = (master.groupby("segment")
       .agg(customers=("Customer ID", "count"),
            pct_customers=("Customer ID", lambda s: 100 * len(s) / len(master)),
            revenue=("monetary", "sum"),
            avg_clv12_cm=("clv_12m_cm", "mean"),
            avg_p_alive=("p_alive", "mean"),
            avg_recency=("recency_days", "mean"),
            avg_freq=("frequency_total", "mean"))
       .sort_values("revenue", ascending=False))
seg["pct_revenue"] = 100 * seg["revenue"] / seg["revenue"].sum()
seg.round(2).to_csv(ROOT / "data/segment_summary.csv")

stats = {
    "bgf_params": {k: round(float(v), 3) for k, v in bgf.params_.items()},
    "palive_mean_churned": round(float(palive_churned), 3),
    "palive_mean_active": round(float(palive_active), 3),
    "label_vs_palive_auc": round(float(auc), 3),
    "clv_top_decile_share_pct": round(float(
        master.groupby("value_decile")["clv_12m_cm"].sum().loc[1]
        / master["clv_12m_cm"].sum() * 100), 1),
    "median_clv12_cm": round(float(master["clv_12m_cm"].median()), 2),
}
with open(ROOT / "data/phase3_stats.json", "w") as f:
    json.dump({"stats": stats, "segments": json.loads(seg.round(2).to_json(orient="index"))}, f, indent=2)
print(json.dumps(stats, indent=2))
print(seg.round(1).to_string())

# ----------------------------------------------------------------------
# 5. CHARTS
# ----------------------------------------------------------------------
# 5.1 Segments: customers vs revenue share
fig, ax = plt.subplots(figsize=(10, 5))
x = np.arange(len(seg)); w = 0.38
ax.bar(x - w/2, seg["pct_customers"], w, label="% of customers", color=NAVY)
ax.bar(x + w/2, seg["pct_revenue"], w, label="% of revenue", color=ORANGE)
ax.set_xticks(x); ax.set_xticklabels(seg.index, rotation=30, ha="right")
ax.set_ylabel("%"); ax.legend()
ax.set_title("RFM Segments — customer share vs revenue share (value asymmetry)")
fig.tight_layout(); fig.savefig(FIG / "fig_segments.png"); plt.close(fig)

# 5.2 P(alive) by churn label
fig, ax = plt.subplots(figsize=(8, 4.5))
ax.hist(val.loc[val.churn_90d_label == 0, "p_alive"], bins=40, alpha=0.75, label="Active (label)", color=NAVY)
ax.hist(val.loc[val.churn_90d_label == 1, "p_alive"], bins=40, alpha=0.75, label="Churned (label)", color=ORANGE)
ax.set_xlabel("BG/NBD P(alive)"); ax.set_ylabel("Customers"); ax.legend()
ax.set_title(f"Churn label vs BG/NBD P(alive) — rank agreement AUC = {stats['label_vs_palive_auc']:.2f}")
fig.tight_layout(); fig.savefig(FIG / "fig_palive_validation.png"); plt.close(fig)

# 5.3 CLV distribution by segment (top 6 segments)
top6 = seg.index[:6]
fig, ax = plt.subplots(figsize=(9, 4.8))
data = [master.loc[master.segment == s, "clv_12m_cm"].clip(upper=master["clv_12m_cm"].quantile(0.95)).dropna() for s in top6]
ax.boxplot(data, labels=top6, showfliers=False, patch_artist=True,
           boxprops=dict(facecolor="#cdd9ea"), medianprops=dict(color=ORANGE, lw=2))
ax.set_ylabel("12-month CLV (contribution margin, £)")
ax.set_title("Predicted 12-month CLV by segment — where retention money should go")
plt.setp(ax.get_xticklabels(), rotation=20, ha="right")
fig.tight_layout(); fig.savefig(FIG / "fig_clv_dist.png"); plt.close(fig)
print("charts done")
