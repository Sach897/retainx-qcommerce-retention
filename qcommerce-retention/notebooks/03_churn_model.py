"""
RetainX · Phase 4 — Churn Prediction (supervised) + Behavioral Segmentation (K-Means)
=====================================================================================
DESIGN (leakage-proof):
  Cutoff = max_date - 180 days.
  FEATURES  : computed ONLY from orders <= cutoff.
  LABEL     : churn = 1 if the customer places NO order in (cutoff, cutoff+180d].
  POPULATION: customers with >= 2 orders before cutoff AND at least one order in
              the 180d before cutoff ("scoreable active base" — mirrors weekly
              production scoring; predicting already-dead customers is trivial
              and operationally useless).

Outputs: data/model_scores.parquet, data/phase4_stats.json,
         dashboards/fig_roc_lift.png, fig_feature_importance.png,
         fig_targeting_matrix.png, fig_kmeans_profiles.png
"""
import pandas as pd, numpy as np, json, pathlib, warnings
warnings.filterwarnings("ignore")
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.preprocessing import StandardScaler
from sklearn.pipeline import make_pipeline
from sklearn.metrics import roc_auc_score, average_precision_score, roc_curve
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from xgboost import XGBClassifier

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "dashboards"
NAVY, ORANGE = "#0f2d52", "#e8762c"
plt.rcParams.update({"figure.dpi": 140, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})
RNG = 42

orders = pd.read_parquet(ROOT / "data/customer_orders.parquet")
lines = pd.read_parquet(ROOT / "data/clean_transactions.parquet")

max_date = orders["order_date"].max()
CUTOFF = max_date - pd.Timedelta(days=180)

# ----------------------------------------------------------------------
# 1. POPULATION & LABEL
# ----------------------------------------------------------------------
hist = orders[orders["order_date"] <= CUTOFF].copy()
fut  = orders[orders["order_date"] >  CUTOFF]

pop = (hist.groupby("Customer ID")
       .agg(n_orders=("Invoice", "count"), last=("order_date", "max"))
       .query("n_orders >= 2"))
pop = pop[(CUTOFF - pop["last"]).dt.days <= 180]          # active at scoring time
future_buyers = set(fut["Customer ID"].unique())
pop["churn"] = (~pop.index.isin(future_buyers)).astype(int)

# ----------------------------------------------------------------------
# 2. FEATURE ENGINEERING (all as of CUTOFF — no future information)
# ----------------------------------------------------------------------
h = hist[hist["Customer ID"].isin(pop.index)].sort_values(["Customer ID", "order_date"])

f = h.groupby("Customer ID").agg(
    frequency=("Invoice", "count"),
    monetary=("revenue", "sum"),
    aov=("revenue", "mean"),
    aov_std=("revenue", "std"),
    items_per_order=("items", "mean"),
    lines_per_order=("lines", "mean"),
    first=("order_date", "min"),
    last=("order_date", "max"),
    avg_gap=("gap_days", "mean"),
    std_gap=("gap_days", "std"),
    last_gap=("gap_days", "last"),
)
f["recency_days"] = (CUTOFF - f["last"]).dt.days
f["tenure_days"] = (CUTOFF - f["first"]).dt.days
f["order_rate_pm"] = f["frequency"] / (f["tenure_days"].clip(lower=1) / 30)

# --- Rhythm features (the ones BG/NBD can't see) ---
f["relative_recency"] = f["recency_days"] / f["avg_gap"].clip(lower=1)   # silence vs own rhythm
f["gap_acceleration"] = f["last_gap"] / f["avg_gap"].clip(lower=1)       # is cadence slowing?
f["gap_cv"] = f["std_gap"] / f["avg_gap"].clip(lower=1)                  # rhythm regularity

# --- Momentum features: last 90d vs prior 90d (basket shrinkage / activity decay) ---
w1 = h[h["order_date"] >  CUTOFF - pd.Timedelta(days=90)]
w2 = h[(h["order_date"] <= CUTOFF - pd.Timedelta(days=90)) &
       (h["order_date"] >  CUTOFF - pd.Timedelta(days=180))]
for name, w in [("rev_90d", w1), ("rev_prev90d", w2)]:
    f[name] = w.groupby("Customer ID")["revenue"].sum()
for name, w in [("ord_90d", w1), ("ord_prev90d", w2)]:
    f[name] = w.groupby("Customer ID")["Invoice"].count()
f[["rev_90d","rev_prev90d","ord_90d","ord_prev90d"]] = \
    f[["rev_90d","rev_prev90d","ord_90d","ord_prev90d"]].fillna(0)
f["rev_momentum"] = (f["rev_90d"] - f["rev_prev90d"]) / (f["rev_prev90d"] + 1)
f["ord_momentum"] = (f["ord_90d"] - f["ord_prev90d"]) / (f["ord_prev90d"] + 1)

# --- Breadth features from line items (category narrowing proxy) ---
hl = lines[(lines["InvoiceDate"] <= CUTOFF) & (lines["Customer ID"].isin(pop.index))]
f["distinct_products"] = hl.groupby("Customer ID")["StockCode"].nunique()
f["active_months"] = hl.groupby("Customer ID")["order_month"].nunique()

FEATURES = ["frequency","monetary","aov","aov_std","items_per_order","lines_per_order",
            "recency_days","tenure_days","order_rate_pm","relative_recency",
            "gap_acceleration","gap_cv","rev_90d","ord_90d","rev_momentum","ord_momentum",
            "distinct_products","active_months"]
X = f[FEATURES].fillna(0).replace([np.inf,-np.inf],0)
y = pop.loc[X.index, "churn"]

Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.30, stratify=y, random_state=RNG)

# ----------------------------------------------------------------------
# 3. MODELS: logistic baseline vs XGBoost
# ----------------------------------------------------------------------
logit = make_pipeline(StandardScaler(), LogisticRegression(max_iter=2000, class_weight="balanced"))
logit.fit(Xtr, ytr)
p_log = logit.predict_proba(Xte)[:, 1]

xgb = XGBClassifier(n_estimators=400, max_depth=4, learning_rate=0.05,
                    subsample=0.9, colsample_bytree=0.8, reg_lambda=2.0,
                    scale_pos_weight=float((ytr==0).sum()/(ytr==1).sum()),
                    eval_metric="auc", random_state=RNG)
xgb.fit(Xtr, ytr)
p_xgb = xgb.predict_proba(Xte)[:, 1]

def lift_at(y_true, score, frac=0.10):
    n = int(len(score)*frac)
    idx = np.argsort(-score)[:n]
    return float(np.mean(np.asarray(y_true)[idx]) / np.mean(y_true))

metrics = {
    "population": int(len(X)), "churn_rate": round(float(y.mean()), 3),
    "cutoff": str(CUTOFF.date()),
    "logit": {"auc": round(roc_auc_score(yte, p_log), 3),
              "pr_auc": round(average_precision_score(yte, p_log), 3),
              "lift@10%": round(lift_at(yte, p_log), 2)},
    "xgboost": {"auc": round(roc_auc_score(yte, p_xgb), 3),
                "pr_auc": round(average_precision_score(yte, p_xgb), 3),
                "lift@10%": round(lift_at(yte, p_xgb), 2),
                "lift@20%": round(lift_at(yte, p_xgb, 0.20), 2)},
}

# ----------------------------------------------------------------------
# 4. SCORE FULL BASE + TARGETING MATRIX (churn risk x CLV)
# ----------------------------------------------------------------------
f["churn_prob"] = xgb.predict_proba(X)[:, 1]
master = pd.read_parquet(ROOT / "data/customer_master.parquet").set_index("Customer ID")
f["clv_12m_cm"] = master["clv_12m_cm"].reindex(f.index).fillna(0)

f["risk_band"] = pd.cut(f["churn_prob"], [0,.33,.66,1], labels=["Low","Med","High"])
f["value_band"] = pd.qcut(f["clv_12m_cm"].rank(method="first"), 3, labels=["Low","Med","High"])
tm_n  = f.pivot_table(index="value_band", columns="risk_band", values="frequency", aggfunc="count")
tm_v  = f.pivot_table(index="value_band", columns="risk_band", values="clv_12m_cm", aggfunc="sum")
tm_n = tm_n.reindex(index=["High","Med","Low"]); tm_v = tm_v.reindex(index=["High","Med","Low"])

f.reset_index().rename(columns={"index":"Customer ID"}).to_parquet(ROOT / "data/model_scores.parquet")

# ----------------------------------------------------------------------
# 5. K-MEANS BEHAVIORAL SEGMENTATION (discovery view)
# ----------------------------------------------------------------------
KFEATS = ["frequency","monetary","aov","recency_days","avg_gap","distinct_products",
          "rev_momentum","order_rate_pm"]
Z = StandardScaler().fit_transform(np.log1p(f[KFEATS].fillna(0).replace([np.inf,-np.inf],0).clip(lower=0)))
sil = {k: silhouette_score(Z, KMeans(k, n_init=10, random_state=RNG).fit_predict(Z), sample_size=2000, random_state=RNG)
       for k in range(3, 7)}
best_k = max(sil, key=sil.get)
km = KMeans(best_k, n_init=10, random_state=RNG).fit(Z)
f["kmeans_cluster"] = km.labels_
prof = f.groupby("kmeans_cluster")[KFEATS + ["churn_prob","clv_12m_cm"]].mean().round(2)
prof["n"] = f.groupby("kmeans_cluster").size()

metrics["kmeans"] = {"silhouette_by_k": {str(k): round(v,3) for k,v in sil.items()},
                     "chosen_k": int(best_k)}
with open(ROOT / "data/phase4_stats.json", "w") as fp:
    json.dump({"metrics": metrics,
               "targeting_matrix_counts": json.loads(tm_n.to_json()),
               "targeting_matrix_clv": json.loads(tm_v.round(0).to_json()),
               "kmeans_profiles": json.loads(prof.to_json(orient="index"))}, fp, indent=2)
print(json.dumps(metrics, indent=2))
print("\nTargeting matrix (counts):\n", tm_n)
print("\nTargeting matrix (CLV £):\n", tm_v.round(0))
print("\nK-Means profiles:\n", prof.to_string())

# ----------------------------------------------------------------------
# 6. CHARTS
# ----------------------------------------------------------------------
# 6.1 ROC + lift
fig, axes = plt.subplots(1, 2, figsize=(11, 4.5))
for p, lab, c in [(p_log, f"Logistic (AUC {metrics['logit']['auc']})", "#8aa4c8"),
                  (p_xgb, f"XGBoost (AUC {metrics['xgboost']['auc']})", NAVY)]:
    fpr, tpr, _ = roc_curve(yte, p); axes[0].plot(fpr, tpr, label=lab, color=c, lw=2)
axes[0].plot([0,1],[0,1],"k--",lw=1); axes[0].legend(); axes[0].set_title("ROC — churn model")
axes[0].set_xlabel("FPR"); axes[0].set_ylabel("TPR")
order = np.argsort(-p_xgb); yo = np.asarray(yte)[order]
deciles = [yo[:int(len(yo)*d/10)].mean()/yte.mean() for d in range(1,11)]
axes[1].bar(range(1,11), deciles, color=[ORANGE]+[NAVY]*9)
axes[1].axhline(1, color="k", ls="--", lw=1)
axes[1].set_xlabel("Top-k deciles by predicted risk"); axes[1].set_ylabel("Cumulative lift")
axes[1].set_title(f"Lift — top decile {metrics['xgboost']['lift@10%']}x")
fig.tight_layout(); fig.savefig(FIG/"fig_roc_lift.png"); plt.close(fig)

# 6.2 Feature importance
imp = pd.Series(xgb.feature_importances_, index=FEATURES).sort_values()
fig, ax = plt.subplots(figsize=(8, 5.5))
ax.barh(imp.index, imp.values, color=[ORANGE if i in
        ("relative_recency","gap_acceleration","rev_momentum","ord_momentum") else NAVY for i in imp.index])
ax.set_title("XGBoost feature importance — rhythm & momentum features in orange")
fig.tight_layout(); fig.savefig(FIG/"fig_feature_importance.png"); plt.close(fig)

# 6.3 Targeting matrix heatmap (counts annotated with CLV)
fig, ax = plt.subplots(figsize=(7.5, 5))
im = ax.imshow(tm_v.values, cmap="Oranges")
ax.set_xticks(range(3)); ax.set_xticklabels([f"{c} risk" for c in tm_v.columns])
ax.set_yticks(range(3)); ax.set_yticklabels([f"{i} CLV" for i in tm_v.index])
for i in range(3):
    for j in range(3):
        ax.text(j, i, f"{int(tm_n.values[i,j])} cust\n£{tm_v.values[i,j]/1000:.0f}K CLV",
                ha="center", va="center", fontsize=9,
                color="white" if tm_v.values[i,j] > tm_v.values.max()*0.5 else "#333")
ax.set_title("Targeting Matrix — intervene where risk x value concentrates\n(top-right = save-at-all-costs; bottom-right = let go)")
fig.tight_layout(); fig.savefig(FIG/"fig_targeting_matrix.png"); plt.close(fig)

# 6.4 K-Means profiles (z-score heatmap)
zprof = (prof[KFEATS] - prof[KFEATS].mean()) / prof[KFEATS].std()
fig, ax = plt.subplots(figsize=(9, 4.2))
im = ax.imshow(zprof.values, cmap="RdBu_r", vmin=-2, vmax=2)
ax.set_xticks(range(len(KFEATS))); ax.set_xticklabels(KFEATS, rotation=30, ha="right")
ax.set_yticks(range(len(zprof))); ax.set_yticklabels([f"Cluster {i} (n={prof['n'][i]})" for i in zprof.index])
fig.colorbar(im, ax=ax, shrink=0.8, label="z-score vs cluster mean")
ax.set_title(f"K-Means behavioral clusters (k={best_k}, chosen by silhouette)")
fig.tight_layout(); fig.savefig(FIG/"fig_kmeans_profiles.png"); plt.close(fig)
print("charts done")
