# Phase 5 — AI & GenAI Strategy, TO-BE Design
### RetainX Engagement · Document 07 · Portfolio data: `data/ai_portfolio.csv`, `data/genai_unit_econ.csv`

---

## 1. Design Principle

Every AI initiative must attach to a cell of the Phase-4 targeting matrix and clear two gates:
1. **CM gate** — projected incremental contribution margin > fully-loaded run cost (modeled in Phase 6).
2. **Unit-economics gate** — ₹/interaction computed *before* build, not after (Fig `fig_genai_unit_econ.png`).

GenAI is included only where generation is the bottleneck (copy, conversation, synthesis) — not where a rules engine or classical ML already suffices. This discipline is the answer to "isn't GenAI just bolted on?"

## 2. Opportunity Portfolio (12 initiatives, scored) — `fig_impact_effort.png`

**Wave 1 — Quick Wins (months 0–4): "monetize the models we already built"**

| Initiative | Type | Matrix cell served | Mechanism |
|---|---|---|---|
| Churn-risk scoring engine (productionize Phase 4) | ML | All | Weekly scores → CRM |
| CLV engine (productionize Phase 3) | ML | All | Budget allocation by value band |
| **Smart reorder nudges** | ML | Med-CLV Med/High-risk; New | Trigger at 1.5× *personal* avg gap — fills the silent day-3–25 window with the right timing, not a blast |
| **Concierge-save program** | GenAI | High-CLV High-risk (the 9-customer cell, scaled) | GenAI drafts a one-page customer brief + talking points; human makes the call. ₹8.4/brief |
| Support copilot | GenAI | All (churn-after-complaint killer) | Summarize ticket, draft resolution, suggest goodwill action. ₹6.1/ticket vs ₹35–60 human handle cost |
| Personalized notification copy | GenAI | All automated cells | Per-segment × per-trigger copy variants with A/B harness. ₹0.07/message |

**Wave 2 — Big Bets (months 4–10): "change the customer experience"**

| Initiative | Type | Mechanism |
|---|---|---|
| **Dynamic offer-value optimization** | ML (contextual bandit) | Right-size discount per customer (₹0 for Champions, capped for At-Risk); kills the blanket coupon — largest single CM lever |
| **GenAI Smart Basket** ("one-tap weekly basket") | GenAI | Predicted reorder + complements composed conversationally; the habit engine for orders 1→3. ₹0.28/session |
| Conversational reorder (WhatsApp/vernacular voice) | GenAI | India-specific channel; reorder without opening the app. ₹0.21/turn |
| Complaint theme summarization → ops feed | GenAI | Weekly root-cause themes to dark-store ops; closes the experience loop |

**Wave 3 — Staged (10+ months):** meal-planner-to-basket; store-level substitution-rescue forecasting. High effort, incrementality unproven — pilot behind a measurement gate.

## 3. TO-BE Customer Journey (mermaid: `docs/maps/to_be_journey.mmd`)

The single biggest AS-IS gap was **silence in days 3–25**. TO-BE fills it:

| Stage | TO-BE intervention | Owner system |
|---|---|---|
| First order | First-Order Protection SLA: no silent substitutions; instant goodwill credit on any miss | Ops + Support copilot |
| Day 2–3 | Personalized "your next basket" (Smart Basket seed from order #1) | GenAI basket engine |
| Personal-gap window | Reorder nudge at 1.5× personal median gap, offer-free first, offer-capped if risk rises | Nudge engine + bandit |
| Order 3 milestone | Habit reward (non-discount: free delivery month / early slot access) | Loyalty |
| Risk drift detected | Model flags → automated save journey (Med CLV) or concierge brief (High CLV) | Churn engine + GenAI |
| Genuine lapse (low CLV) | Organic lifecycle emails only — **no paid win-back** | CRM |

## 4. TO-BE Retention Process (mermaid: `docs/maps/to_be_process.mmd`)

Weekly loop replacing the monthly blast: score active base → rank by **churn-prob × CLV** → route to intervention lane by matrix cell → *always with a 10% holdout* → measure incremental CM (not open rates) → retrain monthly. The holdout is non-negotiable: it is what makes ROI a measurement instead of a claim.

## 5. Target Architecture (mermaid: `docs/maps/target_architecture.mmd`)

Five layers: (1) **Sources** — orders, app events, support, campaign logs; (2) **Lakehouse + weekly Feature Store** (the 18 Phase-4 features productionized); (3) **Model layer** — churn, CLV, bandit, with registry + drift monitoring (PSI>0.2 alert); (4) **Decision layer** — targeting-matrix rules engine + budget caps + DPDP consent filter; (5) **Activation** — push/WhatsApp/in-app/support-desk + GenAI generation services, all logging back to (1). Consent tiering (DPDP Act 2023): Tier-0 transactional only → Tier-1 lifecycle nudges → Tier-2 full personalization; every activation checks the consent tier before firing.

## 6. GenAI Guardrails (goes in the risk register)
- Grounding: baskets/offers composed only from retrieved catalog + eligibility rules; LLM never invents a price or SKU.
- Caps: hard offer-value ceilings per value band enforced *outside* the model.
- Tone/brand check + banned-topics filter on generated copy; human review for concierge briefs.
- Cost circuit-breaker: per-use-case monthly token budget with auto-degrade to templates.

## 7. What Phase 6 must now prove
Wave-1+2 portfolio → incremental CM model: churn-lift assumptions per initiative, costs (build + run + offers), NPV/ROI/payback with sensitivity. The strategy above is only as good as the CFO case it survives.
