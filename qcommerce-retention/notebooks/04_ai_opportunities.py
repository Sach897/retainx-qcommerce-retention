"""
RetainX · Phase 5 — AI Opportunity Portfolio: Impact-Effort Matrix + GenAI Unit Economics
=========================================================================================
Outputs: data/ai_portfolio.csv, data/genai_unit_econ.csv,
         dashboards/fig_impact_effort.png, dashboards/fig_genai_unit_econ.png
"""
import pandas as pd, numpy as np, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
FIG = ROOT / "dashboards"
NAVY, ORANGE, GREY = "#0f2d52", "#e8762c", "#9aa5b1"
plt.rcParams.update({"figure.dpi": 140, "font.size": 10, "axes.spines.top": False,
                     "axes.spines.right": False, "axes.grid": True, "grid.alpha": 0.25})

# ----------------------------------------------------------------------
# 1. AI OPPORTUNITY LONG LIST — scored with an explicit rubric
#    Impact  (1-10): CM potential x reach x confidence (anchored to targeting matrix)
#    Effort  (1-10): data readiness + build complexity + change mgmt
#    type: ML = predictive/optimization, GenAI = generative
# ----------------------------------------------------------------------
portfolio = pd.DataFrame([
    # name,                                type,   impact, effort, wave, note
    ("Churn-risk scoring engine",          "ML",    9, 3, 1, "Built in Phase 4; productionize weekly scoring"),
    ("CLV engine (12m CM)",                "ML",    8, 3, 1, "Built in Phase 3; feeds all budget allocation"),
    ("Smart reorder nudges (personal-gap timing)", "ML", 8, 3, 1, "Trigger at 1.5x personal avg gap — fixes the silent day 3-25 window"),
    ("Concierge-save program (AI-briefed human outreach)", "GenAI", 7, 3, 1, "GenAI drafts customer brief + talking points for top-right matrix cell"),
    ("Support copilot (summarize, draft, resolve)", "GenAI", 7, 4, 1, "Deflect + speed tickets; churn-after-complaint is a known killer"),
    ("Personalized push/notification copy generation", "GenAI", 6, 3, 1, "Per-segment x per-trigger copy at scale; A/B harness"),
    ("Dynamic offer-value optimization (bandit)", "ML", 9, 6, 2, "Right-size discount per customer; kills blanket coupons"),
    ("GenAI Smart Basket builder ('one-tap weekly basket')", "GenAI", 9, 6, 2, "Reorder + complements + credits budget; habit engine for orders 1-3"),
    ("Conversational commerce (WhatsApp/voice reorder)", "GenAI", 7, 6, 2, "India-specific channel; vernacular voice ordering"),
    ("Complaint auto-summarization to ops root-cause feed", "GenAI", 5, 3, 2, "Weekly themes to dark-store ops; closes the loop"),
    ("In-app meal planner -> basket",      "GenAI", 6, 7, 3, "Engagement halo; measure incrementality before scaling"),
    ("Demand-forecast personalization (store-level substitution rescue)", "ML", 6, 7, 3, "Reduce first-order substitution shock"),
], columns=["initiative", "type", "impact", "effort", "wave", "note"])
portfolio.to_csv(ROOT / "data/ai_portfolio.csv", index=False)

# ----------------------------------------------------------------------
# 2. GENAI UNIT ECONOMICS (the CFO gate) — ₹ per interaction, fully parameterized
#    Token prices: small-tier LLM ~$0.25/M in, $1.25/M out; mid-tier ~$3/M in, $15/M out
#    FX: ₹84/$ (parameter). Overhead x1.4 for retries/guardrails/orchestration.
# ----------------------------------------------------------------------
FX, OVH = 84.0, 1.4
def cost(tin, tout, pin, pout):  # tokens in/out, $ per M tokens
    return (tin/1e6*pin + tout/1e6*pout) * FX * OVH

genai = pd.DataFrame([
    ("Push/notification copy (batch, per msg)", cost(400, 60, 0.25, 1.25), 0.05, "vs human copywriter ~₹2-5/variant at scale"),
    ("Smart Basket suggestion (per session)",   cost(2500, 400, 0.25, 1.25), 0.15, "retrieval + rules do heavy lifting; LLM composes"),
    ("Conversational reorder turn (WhatsApp)",  cost(1800, 250, 0.25, 1.25), 0.12, "3-4 turns per order typical"),
    ("Support copilot (per ticket)",            cost(6000, 800, 3.00, 15.00), 2.60, "vs ₹35-60 human handle-time cost/ticket"),
    ("Concierge-save brief (per customer)",     cost(8000, 1200, 3.00, 15.00), 3.50, "used only for top-right matrix cell (~tens/wk)"),
    ("Complaint theme summarization (per 100 tickets)", cost(60000, 2000, 0.25, 1.25), 2.00, "weekly batch job"),
], columns=["use_case", "llm_cost_inr", "infra_add_inr", "benchmark"])
genai["total_inr_per_interaction"] = (genai["llm_cost_inr"] + genai["infra_add_inr"]).round(2)
genai["llm_cost_inr"] = genai["llm_cost_inr"].round(3)
genai.to_csv(ROOT / "data/genai_unit_econ.csv", index=False)
print(genai.to_string(index=False))

# ----------------------------------------------------------------------
# 3. CHARTS
# ----------------------------------------------------------------------
fig, ax = plt.subplots(figsize=(10, 7))
colors = {1: ORANGE, 2: NAVY, 3: GREY}
for _, r in portfolio.iterrows():
    ax.scatter(r.effort, r.impact, s=260, color=colors[r.wave],
               edgecolor="white", zorder=3,
               marker="o" if r.type == "ML" else "D")
    ax.annotate(r.initiative.split(" (")[0], (r.effort, r.impact),
                textcoords="offset points", xytext=(9, -4), fontsize=7.5)
ax.axvline(5, color="k", lw=0.8, ls="--"); ax.axhline(6.5, color="k", lw=0.8, ls="--")
ax.text(1.2, 9.9, "QUICK WINS (Wave 1)", fontsize=9, color=ORANGE, weight="bold")
ax.text(7.2, 9.9, "BIG BETS (Wave 2)", fontsize=9, color=NAVY, weight="bold")
ax.text(1.2, 4.2, "FILL-INS", fontsize=9, color=GREY, weight="bold")
ax.text(7.2, 4.2, "DEPRIORITIZE / STAGE", fontsize=9, color=GREY, weight="bold")
ax.set_xlim(0.5, 10); ax.set_ylim(3.5, 10.3)
ax.set_xlabel("Effort (data readiness + build + change mgmt)")
ax.set_ylabel("Impact (CM potential x reach x confidence)")
ax.set_title("AI Opportunity Portfolio — Impact vs Effort (circles=ML, diamonds=GenAI; color=wave)")
fig.tight_layout(); fig.savefig(FIG / "fig_impact_effort.png"); plt.close(fig)

fig, ax = plt.subplots(figsize=(9.5, 4.8))
g = genai.sort_values("total_inr_per_interaction")
bars = ax.barh(g["use_case"], g["total_inr_per_interaction"], color=NAVY)
for b, v in zip(bars, g["total_inr_per_interaction"]):
    ax.text(b.get_width() + 0.05, b.get_y() + b.get_height()/2, f"₹{v:.2f}", va="center", fontsize=9)
ax.set_xlabel("₹ per interaction (LLM + infra, incl. 1.4x overhead)")
sc = genai.loc[genai.use_case.str.contains("Support"), "total_inr_per_interaction"].iloc[0]
_ = ax.set_title(f"GenAI Unit Economics — every use case passes the CFO gate\n(support copilot ₹{sc:.1f} vs ₹35-60 human handle cost/ticket)")
fig.tight_layout(); fig.savefig(FIG / "fig_genai_unit_econ.png"); plt.close(fig)
print("charts done")
