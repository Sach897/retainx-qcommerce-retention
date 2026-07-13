# Dataset Decision Memo
### RetainX Engagement · Document 03

## Decision required
Select the real public dataset that best simulates Indian q-commerce customer behavior for retention analytics, CLV modeling, and churn prediction. **No synthetic/invented data.**

## Options evaluated

| Criterion (weight) | **Instacart** (3M orders, 200K users) | **Online Retail II** (UCI, 1M rows, 5.9K customers) | RetailRocket | Dunnhumby "Complete Journey" | Brazilian E-Commerce (Olist) |
|---|---|---|---|---|---|
| Grocery/repeat-purchase behavior (30%) | ★★★★★ groceries, reorder flags, days_since_prior_order | ★★★ giftware wholesale, but genuine repeat buyers | ★★ browsing events, weak repeat signal | ★★★★★ 2 yrs household grocery panel | ★★ mostly one-shot purchases (bad for retention) |
| Direct downloadability / reproducibility (20%) | ★★★ Kaggle auth needed | ★★★★★ direct UCI download | ★★★ Kaggle | ★★★ registration | ★★★ Kaggle |
| Temporal signal for churn/CLV (25%) | ★★★★ relative day gaps per user | ★★★★ true invoice dates over 2 years | ★★★ | ★★★★★ | ★★★ |
| Scale for ML (15%) | ★★★★★ | ★★★ | ★★★★ | ★★★ | ★★★ |
| Q-commerce basket realism (10%) | ★★★★★ | ★★ | ★★ | ★★★★ | ★ |

## Decision: **Two-dataset strategy** (this is what a real engagement would do)

1. **Primary — Instacart Market Basket Analysis (Kaggle).** The closest public analogue to q-commerce: real grocery orders, reorder behavior, `days_since_prior_order`, hour/day-of-week, 50K products across aisles/departments. Powers basket analysis, frequency modeling, reorder-propensity features, and churn labeling via inter-order gaps.
2. **Companion — Online Retail II (UCI, direct download).** True calendar timestamps and monetary values over 2 years → required for **BG/NBD + Gamma-Gamma CLV** (Instacart has no prices) and calendar-based cohort curves. Guarantees full pipeline reproducibility with zero authentication.

**Indian calibration layer:** neither dataset carries Indian economics, so AOV, contribution margin, CAC, and promo costs are parameterized from Indian public disclosures (see Doc 02, §3). The *methods* are validated on real behavior; the *money* is calibrated to India. This limitation is stated openly in the final report — hiding it would fail diligence.

## Churn definition (non-contractual setting)
No subscription = no cancellation event. Industry-standard approach adopted:
> A customer is labeled churned if their inter-order gap exceeds the 90th percentile of their own frequency segment's gap distribution (fallback: > 60 days for high-frequency, > 90 days overall).
This probabilistic definition is validated in Phase 3 against BG/NBD "probability alive."
