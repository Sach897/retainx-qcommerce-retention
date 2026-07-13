# Project Charter
## AI-Powered Digital Transformation Framework for Customer Retention in Quick Commerce
### Engagement Codename: RetainX

| | |
|---|---|
| **Client** | "QuickBasket" (composite client archetype — economics calibrated to Blinkit / Zepto / Swiggy Instamart / BB Now public disclosures, so the framework is reusable across all of them) |
| **Engagement type** | Strategy + Applied Data Science + Digital Transformation |
| **Sponsor** | Chief Growth Officer |
| **Duration** | 12 weeks |
| **Consulting team** | 1 Senior Manager, 1 Data Scientist, 1 Strategy Analyst |

---

## 1. Situation — why this engagement exists

India's quick-commerce (q-commerce) market ended 2025 at roughly **$11.5B GMV (~₹95,500 Cr)** with 6,000+ dark stores and six scaled players in an intensifying share war. Growth has been bought with discounts and dark-store capex; the next competitive frontier is **not acquisition — it is retention economics**:

- CAC in q-commerce runs **₹400–800 per acquired customer** (blended paid + promo), while contribution per order is thin (₹10–30 on a ₹450–700 AOV even for leaders).
- A customer must therefore complete **15–40 orders** just to repay their own acquisition — meaning any customer who churns before month 4–6 is *structurally value-destructive*.
- Industry trackers consistently show **~50–65% of new q-commerce users lapse within 90 days**; retention past month 3 is the single strongest predictor of dark-store-level profitability.
- With Amazon Now and Flipkart Minutes each scaling past 500 dark stores, switching costs are near zero and promo-driven "mercenary" customers arbitrage across apps.

**The client's board question:** *"We know who our customers are. We do not know which ones are about to leave, what they are worth, or what intervention would keep them — and every retention rupee is currently spent as an untargeted discount."*

## 2. Complication (the SCQ "C")

1. **Undifferentiated retention spend.** Coupons are blasted uniformly; high-CLV loyalists get discounts they didn't need, while at-risk mid-value customers get nothing tailored.
2. **No churn early-warning system.** Churn is discovered 60–90 days after behavioral signals appeared (inter-order gap widening, basket shrinkage, category narrowing).
3. **CLV is not an operating metric.** Decisions are made on GMV and orders, not lifetime contribution margin — so the org optimizes for volume, not value.
4. **AI adoption is fragmented.** Pockets of ML in demand forecasting; nothing customer-facing that changes retention behavior.

## 3. Key Question

> **How can QuickBasket use data, ML, and Generative AI to identify at-risk high-value customers early and intervene profitably — lifting 90-day retention and CLV without increasing blended discount cost?**

## 4. Business Objectives (SMART)

| # | Objective | Baseline | Target | Horizon |
|---|-----------|----------|--------|---------|
| O1 | 90-day new-customer retention | ~38% | 48% (+10 pts) | 12 months |
| O2 | Churn among top-2-decile CLV customers | ~18%/qtr | ≤12%/qtr | 12 months |
| O3 | Retention-marketing ROI (incremental CM / promo spend) | ~0.7x | ≥2.0x | 12 months |
| O4 | Monthly order frequency (retained base) | 3.2 | 4.0 | 18 months |
| O5 | Churn-model performance | none | AUC ≥ 0.80; top-decile lift ≥ 3x | Phase 4 |

**North Star Metric:** *Contribution-margin-positive monthly active customers (CM+ MAC)* — customers whose trailing-90-day contribution margin exceeds their trailing-90-day promo + servicing cost.

## 5. Scope

**In scope:** Consumer retention across app/web; segmentation, CLV, churn prediction; retention intervention design (incl. GenAI); financial case; implementation roadmap; change management.
**Out of scope:** Dark-store network design, rider logistics optimization, B2B/vendor commerce, new-market entry.

## 6. Stakeholder Analysis (Power–Interest Grid)

| Stakeholder | Power | Interest | Stance | Engagement strategy |
|---|---|---|---|---|
| Chief Growth Officer (sponsor) | High | High | Champion | Weekly steerco; owns targets O1–O4 |
| CFO | High | Medium | Skeptic (promo burn fatigue) | Anchor everything in CM & payback; co-own financial model |
| CMO / Head of CRM | High | High | Supportive but territorial | Position ML as augmenting CRM team, not replacing judgment |
| Head of Data Science | Medium | High | Ally | Co-build models; hand over feature store & retraining plan |
| CTO / Engineering | Medium | Medium | Neutral (capacity constrained) | Phase rollout to fit sprint capacity; API-first design |
| Dark-store / City Ops heads | Medium | Low | Indifferent | Show retention → order density → store-level EBITDA link |
| Customer Support head | Low | High | Enthusiastic (GenAI copilot) | Early pilot owner; source of complaint data |
| Legal / DPO | Medium | Low→High | Gatekeeper (DPDP Act 2023) | Consent architecture & PII review at design stage |
| Board / Investors | High | Medium | Outcome-focused | Quarterly value-realization readout |

## 7. Engagement Approach (Accenture-style)

**Diagnose → Design → Pilot → Scale**, run as four workstreams:
1. **Value Diagnostics** — EDA, RFM/CLV, cohort retention, root cause (Phases 2–3)
2. **Intelligence Build** — churn model, segmentation, feature store (Phase 4)
3. **Experience & AI Design** — TO-BE journeys, GenAI interventions, dashboard (Phase 5)
4. **Value Case & Mobilization** — financial model, roadmap, change plan (Phases 6–7)

## 8. Success Criteria for the Engagement Itself

- Every recommendation traceable to a number in the data or a cited market fact.
- Financial model survives a CFO stress test (sensitivity on churn-lift and promo-cost assumptions).
- Framework is client-agnostic: swap the dataset, keep the pipeline.
- An Accenture MD would sign the deck.

## 9. Key Risks (detailed risk register in Phase 6)

| Risk | L | I | Mitigation |
|---|---|---|---|
| Public dataset ≠ Indian q-commerce behavior exactly | H | M | Use dataset for *method validity*; calibrate economics to Indian public disclosures; state limitations explicitly |
| Churn label ambiguity (no contract to cancel) | M | H | Define churn probabilistically (inter-order gap > p90 of segment) — industry-standard for non-contractual settings |
| DPDP Act 2023 consent constraints on personalization | M | M | Consent-tiered personalization design in TO-BE architecture |
| GenAI cost per interaction erodes ROI | M | M | Unit-economics gate: every GenAI use case modeled at ₹/interaction |
