# Phase 6 — The Value Case: Financials, Risk, KPIs & Change Plan
### RetainX Engagement · Document 08 · Model: `financial_model/retainx_financial_model.xlsx` (116 formulas, recalculated, 0 errors)

---

## 1. Model architecture (how to defend it)

Driver-based, fully formula-linked (no hardcoded results), calibrated to Indian q-commerce economics from Doc 02: 1.5 mn new customers/yr, ₹550 AOV, 3.2 orders/month, 18% contribution margin, ₹120 Cr/yr current blanket-promo spend, 6 mn support tickets/yr. Every assumption sits in one blue cell on the Assumptions tab with its source note — change any input and the entire case recomputes.

**Three benefit streams, each tied to an earlier phase:**
- **B1 — Retention uplift CM (≈60% of steady-state value):** +10pp 90-day retention (Charter O1) × 1.5 mn new customers × ₹3,802 annual CM per retained customer (= 3.2 × 12 × ₹550 × 18%). This is the Phase 2 cohort cliff, monetized.
- **B2 — Promo reallocation savings:** 25% of the ₹120 Cr blanket-coupon budget stops flowing to the low-CLV cells of the Phase 4 targeting matrix.
- **B3 — Support deflection:** 30% of tickets deflected at ₹6.1 GenAI cost vs ₹45 human cost (Phase 5 unit economics).

**Costs:** ₹18 Cr Wave-1 build + ₹8 Cr Wave-2 build; ₹37 Cr/yr steady run (platform ₹6, retention squad ₹8, GenAI tokens ₹3, incremental *targeted* offers ₹20). Benefits ramp 30% → 70% → 100% over Y1–Y3.

## 2. Headline results (computed, not asserted)

| Metric | Value |
|---|---|
| 5-year NPV @ 12% | **₹121.7 Cr** |
| ROI (5y benefits ÷ 5y costs) | **2.0x** |
| Payback | **~17 months** |
| Year 1 | Net **−₹10.7 Cr** (deliberate investment year — say this before the CFO does) |
| Steady-state net benefit (Y3+) | **₹57 Cr/yr** |
| Benefit mix check | Retention CM = 60.6% of Y3 benefits — the case is *not* propped up by cost-cutting |

**Sensitivity (NPV grid, retention-lift 4–14pp × CM 14–20%):** worst corner (+4pp lift, 14% CM) still yields **+₹14 Cr NPV**; best corner ₹209 Cr. *The case survives its own worst corner* — that sentence is your CFO-meeting closer. (IRR computes >100% because the Y1 outflow is small relative to the stream; treat NPV and payback as the decision metrics and say why.)

## 3. Risk Register (9 risks, L×I scored — live tab in the workbook)

Top three by score: **(1) Churn-lift assumption over-stated (15)** — mitigated structurally by the always-on 10% holdout that converts the assumption into a measurement within one quarter; **(2) CRM org resistance (12)** — the Kotter plan below plus CM-based incentives; **(3) Competitor promo war resets baselines (12)** — the holdout again: it isolates program effect from market noise. Notice the pattern: *the holdout is the single control that de-risks the two biggest risks.* Regulatory (DPDP), GenAI hallucination, LLM cost, drift, and talent risks each carry named mitigations and owners in the register.

## 4. Change Management (Kotter 8-Step, compressed)

1. **Urgency:** the Phase-2 burning platform — ~21% M1 retention, 0.7x retention ROI — presented to leadership as CM, not MAU.
2. **Coalition:** CGO (sponsor) + CFO (model co-owner) + CRM Head (co-designer, not victim) + Head of DS.
3. **Vision:** "Every retention rupee earns ≥2x, provably" — one sentence, CM-denominated.
4. **Communicate:** weekly one-page holdout readout; the number does the persuading.
5. **Empower:** retire open-rate KPIs; CRM team gets the targeting matrix as *their* tool with override logging (not override prohibition).
6. **Short-term wins:** Wave-1 concierge saves — a named list of high-CLV customers rescued in the first 90 days is the most narratable win in the program.
7. **Consolidate:** fold bandit + Smart Basket (Wave 2) in only after Wave-1 holdout reads positive.
8. **Anchor:** retention P&L owner appointed; CM+ MAC on the exec dashboard — fixing the Phase-3 root cause (no owner, wrong denomination).

## 5. KPI Framework (live tab in the workbook)

A four-level tree under the North Star (**CM-positive Monthly Active Customers**): L1 outcomes (90-day retention 38→48%, top-decile churn ≤12%, retention ROI ≥2.0x), L2 drivers (order-2 conversion, frequency, incremental CM per nudge, blanket-coupon share <20%), L3 health (model AUC, drift PSI, GenAI unit cost, consent opt-in), and **guardrails** (order volume of de-funded segments ≥92 index; complaint rate ≤100 index) — guardrails are what make aggressive reallocation safe to attempt.

## 6. The Business Case in five sentences (memorize this)

India's ₹95,000 Cr quick-commerce market has commoditized speed; the next profit frontier is retention, where a ₹400–800 CAC against ₹10–30 per-order contribution makes early churn structurally value-destructive. Our diagnosis of 500K+ real transactions shows the value leaks in the first 90 days and concentrates in a small customer minority — top 10% = 64% of revenue — while promo spend is allocated uniformly. RetainX deploys a churn model (AUC 0.78, 2.2x top-decile lift) and CLV engine to route CM-capped interventions — including five unit-economics-gated GenAI services — through a risk × value targeting matrix with an always-on holdout. The program costs ₹26 Cr to build and ₹37 Cr/yr to run, returns ₹94 Cr/yr in steady-state benefits, pays back in ~17 months, and carries ₹122 Cr five-year NPV that remains positive at its worst sensitivity corner. Decision requested: fund Wave 1 (₹18 Cr) with a 90-day holdout-measured checkpoint before Wave 2 release.
