# Phase 4 — Churn Prediction & Behavioral Segmentation
### RetainX Engagement · Document 06 · Reproducible via `notebooks/03_churn_model.py`

---

## 1. Model Design (the part interviewers probe hardest)

**Leakage-proof temporal split.** Cutoff = 2011-06-12 (max date − 180d). Every feature is computed only from orders ≤ cutoff; the label is whether the customer ordered in the following 180 days. Random row splits on customer-level data leak future information — this design is the difference between a Kaggle exercise and a production-credible model.

**Scoreable population.** 2,207 customers with ≥2 historical orders *and* activity in the 180d before cutoff. Rationale: scoring already-dead customers inflates AUC while being operationally useless; production scoring targets the active base weekly. Base churn rate in this population: **23.6%**.

**Features (18).** Three families:
- *State:* frequency, monetary, AOV (+std), items/lines per order, recency, tenure, order rate, distinct products, active months
- *Rhythm* (personal-cadence signals BG/NBD can't express): **relative_recency** (silence ÷ own avg gap), **gap_acceleration** (last gap ÷ avg gap), gap CV
- *Momentum:* revenue & orders last-90d vs prior-90d (basket shrinkage / activity decay)

## 2. Results

| Model | AUC | PR-AUC (base 0.236) | Lift @10% | Lift @20% |
|---|---|---|---|---|
| Logistic (balanced, scaled) | 0.770 | 0.476 | **2.37x** | — |
| **XGBoost** (depth 4, 400 trees) | **0.778** | **0.504** | 2.24x | 2.02x |

**Honest read (put this in the appendix, defend it proudly):**
- XGBoost wins on AUC/PR-AUC; logistic actually edges it on top-decile lift. On 2,207 customers the gap is within noise — **recommendation: deploy logistic for interpretability & DPDP explainability, keep XGBoost as challenger** in a champion–challenger setup. At q-commerce scale (millions of customers, hundreds of features incl. app events), the tree model's advantage widens — state this as the scaling hypothesis.
- Target was AUC ≥0.80 (Charter O5); achieved 0.778 on a deliberately hard population (already-active customers only). The gap closes with event-level features (sessions, search, support tickets) unavailable in a transactions-only public dataset — this becomes a **data-capability recommendation** for the client, not an excuse.

**Feature importance** (`fig_feature_importance.png`): recency and the rhythm/momentum family dominate — churn is visible as *cadence decay* weeks before the 90-day line, validating the Phase 3 "fade-out" diagnosis and the weekly-scoring design.

## 3. Targeting Matrix — where intervention money goes (`fig_targeting_matrix.png`)

Risk (model probability, 3 bands) × Value (12m CLV, terciles), scored on the full active base:

| | Low risk | Med risk | High risk | Play |
|---|---|---|---|---|
| **High CLV** | 712 cust · £961K | 15 · £9K | **9 · £17K** | Low-risk: *protect, zero discounts*. Med/High-risk: **concierge save** — human outreach, service recovery, tailored (not blanket) offer. Highest ₹-per-customer budget in the company |
| **Med CLV** | 575 · £145K | 93 · £20K | 67 · £14K | Automated personalized nudges timed to personal gap; capped offer value |
| **Low CLV** | 191 · £18K | 174 · £15K | 371 · £23K | **No paid intervention.** Organic lifecycle emails only. This cell is where today's blast coupons burn money |

Two structural insights: (1) the biggest number on the board is *high-CLV low-risk* (£961K) — retention strategy is first a **protection** program, second a rescue program; (2) high-risk cells skew low-CLV — most churners aren't worth saving at coupon cost, which is why churn-probability-only targeting (industry default) destroys value.

## 4. K-Means Behavioral Clusters (discovery lens, k=3 by silhouette)

| Cluster | n | Profile (means) | Persona | Implication |
|---|---|---|---|---|
| 1 | 669 | 19.2 orders, £11.0K spend, 33d gap, churn-prob 0.08, CLV £1,356 | **Power Loyalists** | Overlaps RFM Champions — confirms rule-based segments with unsupervised evidence |
| 0 | 818 | 5.1 orders, 85d gap, weak momentum, churn-prob 0.40 | **Fading Regulars** | The intervention sweet spot — habit exists but is decaying |
| 2 | 720 | 4.4 orders, 128d gap, spiky momentum, churn-prob 0.40 | **Erratic Occasionals** | Event-driven buyers; calendar/occasion triggers beat frequency nudges |

Why both RFM *and* K-Means: K-Means discovers structure without assumptions (defensible in a data-science review); RFM rules are explainable to a CRM operator (defensible in an ops review). They converge on the same top segment — that convergence is itself a finding.

## 5. Model Card (governance — DPDP-ready)

| Item | Value |
|---|---|
| Intended use | Weekly ranking of active customers by churn risk to allocate retention interventions |
| Not for | Credit, pricing discrimination, or any consequential individual decision |
| Training data | 24 months real transactions (UCI Online Retail II); no PII beyond pseudonymous ID |
| Fairness note | No demographic features used; monitor offer allocation across cities/tiers at deployment |
| Retraining | Monthly full refit; weekly scoring; drift monitor on feature distributions (PSI > 0.2 alert) |
| Human oversight | High-CLV/high-risk "concierge save" list is human-reviewed before outreach |

## 6. Hand-off to Phase 5
The model tells us *who* and *when*. Phase 5 designs *what*: the AI/GenAI intervention layer (smart nudges, assistant, dynamic offers) mapped onto this targeting matrix, plus the TO-BE journey and architecture.
