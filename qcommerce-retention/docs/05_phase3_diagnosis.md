# Phase 3 — Diagnosis: Segmentation, CLV, Root Cause & AS-IS State
### RetainX Engagement · Document 05 · All numbers reproducible via `notebooks/02_rfm_clv.py`

---

## 1. RFM Segmentation — 9 personas with playbooks

Computed on 5,853 customers (R/F/M quintile scoring → rule-based segments). Full table: `data/segment_summary.csv`.

| Segment | % Cust | % Rev | Avg 12m CLV (CM) | P(alive) | Persona & Play |
|---|---|---|---|---|---|
| **Champions** | 25.2% | **69.2%** | £783 | 0.99 | The franchise. *Protect, never discount* — early access, service priority, ask for referrals |
| **Loyal Customers** | 8.7% | 9.5% | £286 | 0.93 | Regulars slightly off cadence — nudge frequency (bundle/subscription offer) |
| **Potential Loyalists** | 12.2% | 4.8% | £297 | 0.97 | Recent, 2–3 orders, high predicted CLV — **the habit-formation window; the #1 growth segment** |
| **At Risk** | 9.5% | 6.8% | £117 | 0.66 | Were frequent, now silent ~300d — targeted win-back with capped offer value |
| **Can't Lose Them** | 1.5% | 1.5% | £36 | 0.28 | Former heavy buyers, nearly gone — high-touch outreach; salvage or learn (exit interviews) |
| **Need Attention** | 7.8% | 2.7% | £115 | 0.86 | Middling on everything — cross-category recommendations |
| **New Customers** | 2.9% | 0.3% | £160 | 0.97 | 1 order, fresh — onboarding journey to order #2 within their category's median gap |
| **About to Sleep** | 10.6% | 1.5% | £44 | 0.85 | Low value drifting out — cheap automated nudges only |
| **Hibernating / Lost** | 21.6% | 3.7% | £42 | — | **Do not spend here.** 22% of the base worth 3.7% of revenue — this is where today's untargeted coupons die |

**The asymmetry in one line:** the top two segments are 34% of customers and 79% of revenue; the bottom two are 32% of customers and 5% of revenue — yet uniform promo spend treats them identically. (Chart: `fig_segments.png`.)

## 2. CLV Model (BG/NBD + Gamma-Gamma)

- Fitted BG/NBD on the full 24-month transaction stream (params r=0.67, α=63.7, a=0.074, b=1.23). The very small dropout parameter (a) says this base "dies" slowly and quietly — churn here is a *fade-out, not an event*, which is exactly q-commerce behavior.
- Gamma-Gamma fitted on repeat buyers; for zero-repeat customers the library's built-in CLV yields negative values (documented q<1 pitfall) — **we compute CLV explicitly** as E[orders 365d] × E[AOV] × 0.94 discount × 20% CM, flooring at 0. Median 12-month CLV (CM basis): **£92**; top decile holds **61.5%** of all predicted CLV.
- **Churn-label validation:** mean P(alive) is 0.844 for labeled churners vs 0.975 for actives — directionally consistent — but rank separation is weak (AUC 0.57). **Consulting conclusion:** the probabilistic baseline is not operationally sufficient → justifies the supervised churn model (Phase 4) using behavioral features BG/NBD cannot see (gap acceleration, basket shrinkage, category narrowing). We keep the 90-day behavioral label as ground truth.

## 3. Root Cause Analysis — "Why is early-lifecycle churn ~79% by Month 1?"

### 3.1 Fishbone (Ishikawa) — causes grouped by bone

| Bone | Root causes (evidence) |
|---|---|
| **Product/Experience** | First-order experience variance (stockouts, substitutions); no personalized second-order reason (27.7% never reorder) |
| **Pricing/Promo** | Acquisition via deep discount attracts mercenaries; price shock on order #2 at full price; uniform coupons (top 10% = 63.9% of revenue get the same offer as bottom half) |
| **Process** | Churn detected only after 60–90d silence (no early-warning trigger despite median gap being 25d); win-back initiated after habit already broken |
| **People/Org** | CRM team KPI'd on campaign volume & open rates, not incremental CM; no single owner of the retention P&L |
| **Data/Tech** | No CLV in operating dashboards; customer signals fragmented (app events, orders, support tickets in 3 systems); no feature store |
| **Measurement** | Retention reported as aggregate MAU, masking the M1 cliff (~21% cohort retention) and the value-weighted picture (churners = 50.7% of heads, 19.3% of revenue) |

### 3.2 Five Whys (the critical chain)

1. Why do most customers churn in the first 90 days? → They never form a repeat habit (order 1→3 funnel collapses 100→72→56%).
2. Why no habit? → The second order has no differentiated trigger — same app, full price, no personal relevance.
3. Why no personal trigger? → CRM sends uniform campaigns; there is no per-customer timing/offer intelligence.
4. Why no intelligence? → CLV and churn-risk are not computed as operating metrics; data is siloed; no model in production.
5. Why not computed? → **Retention has no P&L owner and no target denominated in contribution margin** — the org optimizes GMV.

**Root cause statement:** *Churn is an organizational measurement problem before it is a customer problem — the absence of CLV-denominated ownership means signals that exist in the data (personal gap drift, basket shrinkage) trigger no action until the customer is already gone.*

## 4. AS-IS Customer Journey Map (mermaid source: `docs/maps/as_is_journey.mmd`)

| Stage | Customer action | Touchpoint | Emotion | Pain point | Backstage gap |
|---|---|---|---|---|---|
| Discover | Sees ₹200-off install ad | Paid social | Curious | Value = discount, not brand | CAC booked, no cohort tag for offer-depth |
| First order | Orders essentials in 10 min | App, dark store, rider | Delighted | Substitution/stockout risk | No "first-order protection" SLA |
| Post-order | Gets generic rating prompt | Push/SMS | Neutral | Nothing personal | Order signals not scored |
| Second-order window (days 3–25) | Compares apps; promos elsewhere | — (silence!) | Indifferent | Full price shock; no reason to return | **No trigger exists in the median-gap window** |
| Drift (days 25–90) | Orders on competitor | Competitor app | Gone | — | Signal visible (gap > personal avg) but unused |
| "Win-back" (day 90+) | Gets blast coupon | Email/SMS | Annoyed/ignores | Too late, untargeted | Sent to Hibernating & Champions alike |

## 5. AS-IS Retention Process Map (mermaid source: `docs/maps/as_is_process.mmd`)

Monthly batch: Marketing pulls MAU report → picks "lapsed >90d" list → uniform coupon blast → open-rate reported → repeat. No CLV weighting, no holdout groups, no incrementality measurement, no learning loop. **Retention-marketing ROI ≈ 0.7x (spend exceeds incremental CM) — the process destroys value while reporting "success" via open rates.**

## 6. So-what → Phase 4/5 design requirements

1. Supervised churn model scored **weekly**, features built on *personal rhythm* (relative recency, gap acceleration) — because fade-out churn needs early detection, not event detection.
2. Intervention ranking = **churn probability × 12m CLV (CM)** with offer cost caps per value decile.
3. The habit-formation window (orders 1→3, days 0–25) becomes a designed journey, not silence.
4. A retention P&L owner and CM-denominated KPI tree (Phase 6) fix the root cause, not just the symptom.
