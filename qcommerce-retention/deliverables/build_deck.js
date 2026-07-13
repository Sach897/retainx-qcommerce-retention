// RetainX — Executive Deck generator (pptxgenjs)
// Palette: NAVY 0F2D52 dominant, ORANGE E8762C accent, white bg, slate grays.
const pptxgen = require("pptxgenjs");
const p = new pptxgen();
p.layout = "LAYOUT_WIDE"; // 13.33 x 7.5
const NAVY = "0F2D52", ORANGE = "E8762C", INK = "1A2733", GREY = "5B6770", LIGHT = "EEF2F7", GOOD = "2E7D32";
const F = "Calibri";
const FIG = "../dashboards/";

function slideBase(title, kicker) {
  const s = p.addSlide();
  if (kicker) s.addText(kicker.toUpperCase(), { x: 0.6, y: 0.32, w: 12, h: 0.3, fontFace: F, fontSize: 11, color: ORANGE, bold: true, charSpacing: 2, margin: 0 });
  s.addText(title, { x: 0.6, y: 0.58, w: 12.1, h: 0.75, fontFace: F, fontSize: 27, color: NAVY, bold: true, margin: 0 });
  s.addText("RetainX · AI-Powered Retention for Quick Commerce", { x: 0.6, y: 7.12, w: 8, h: 0.3, fontFace: F, fontSize: 9, color: GREY, margin: 0 });
  s.slideNumber = { x: 12.6, y: 7.1, fontFace: F, fontSize: 9, color: GREY };
  return s;
}
function bullets(s, items, opt) {
  const runs = items.map((t, i) => ({ text: t, options: { bullet: { code: "2022", indent: 12 }, breakLine: true, paraSpaceAfter: opt.gap ?? 8 } }));
  s.addText(runs, { x: opt.x, y: opt.y, w: opt.w, h: opt.h, fontFace: F, fontSize: opt.size ?? 14, color: opt.color ?? INK, margin: 0, valign: "top" });
}
function bigNum(s, x, y, w, num, label, color) {
  s.addText(num, { x, y, w, h: 0.85, fontFace: F, fontSize: 40, bold: true, color: color ?? NAVY, align: "center", margin: 0 });
  s.addText(label, { x, y: y + 0.85, w, h: 0.75, fontFace: F, fontSize: 12.5, color: GREY, align: "center", margin: 0 });
}
function img(s, file, x, y, w, ar) { s.addImage({ path: FIG + file, x, y, w, h: w / ar }); }
function card(s, x, y, w, h, title, body, accent) {
  s.addShape("roundRect", { x, y, w, h, rectRadius: 0.06, fill: { color: LIGHT }, line: { color: "D5DDE7", width: 0.75 } });
  s.addText(title, { x: x + 0.18, y: y + 0.12, w: w - 0.36, h: 0.35, fontFace: F, fontSize: 13.5, bold: true, color: accent ?? NAVY, margin: 0 });
  s.addText(body, { x: x + 0.18, y: y + 0.5, w: w - 0.36, h: h - 0.62, fontFace: F, fontSize: 11.5, color: INK, margin: 0, valign: "top" });
}

// ---------------- 1 · Title ----------------
{
  const s = p.addSlide();
  s.background = { color: NAVY };
  s.addText("RetainX", { x: 0.9, y: 2.1, w: 11.5, h: 1.1, fontFace: F, fontSize: 60, bold: true, color: "FFFFFF", margin: 0 });
  s.addText("An AI-Powered Digital Transformation Framework for Customer Retention\nin India's Quick-Commerce Industry", { x: 0.9, y: 3.3, w: 11.5, h: 1.1, fontFace: F, fontSize: 21, color: "D7E1EE", margin: 0 });
  s.addText("Full consulting engagement · Client archetype: “QuickBasket” (composite of Blinkit / Zepto / Instamart / BB Now economics)", { x: 0.9, y: 4.7, w: 11.5, h: 0.4, fontFace: F, fontSize: 13, color: ORANGE, margin: 0 });
  s.addText("Strategy & Applied AI · July 2026 · Built on 500K+ real transactions · Every number reproducible from code", { x: 0.9, y: 6.6, w: 11.5, h: 0.4, fontFace: F, fontSize: 11, color: "9FB2C8", margin: 0 });
}

// ---------------- 2 · Executive summary ----------------
{
  const s = slideBase("The case in five sentences", "Executive summary");
  const items = [
    ["Speed is commoditized; retention is the profit frontier.", "₹95,000 Cr market, 6 players, CAC ₹400–800 vs CM ₹10–30/order → 15–40 orders just to repay acquisition."],
    ["The leak is early and concentrated.", "Cohort retention ~21% by Month 1; top 10% of customers hold 63.9% of revenue — yet promo spend is uniform."],
    ["We built the intelligence.", "Churn model AUC 0.78 with 2.2x top-decile lift + CLV engine route CM-capped interventions through a risk × value matrix."],
    ["GenAI passed the CFO gate.", "Five services, each unit-economics-priced first: ₹0.07/message to ₹8.4/concierge brief."],
    ["The economics hold.", "₹122 Cr 5-yr NPV, 2.0x ROI, ~17-month payback — NPV-positive even at the worst sensitivity corner."],
  ];
  items.forEach((it, i) => {
    s.addText(String(i + 1), { x: 0.7, y: 1.55 + i * 1.08, w: 0.55, h: 0.55, fontFace: F, fontSize: 22, bold: true, color: ORANGE, margin: 0 });
    s.addText([{ text: it[0] + "  ", options: { bold: true, color: NAVY } }, { text: it[1], options: { color: INK } }],
      { x: 1.35, y: 1.5 + i * 1.08, w: 11.3, h: 1.0, fontFace: F, fontSize: 14.5, margin: 0, valign: "top" });
  });
}

// ---------------- 3 · Market context ----------------
{
  const s = slideBase("India quick commerce, 2026: scale without profit", "Situation");
  bigNum(s, 0.6, 1.7, 3.0, "$11.5B", "GMV, end-2025 (Datum/Reuters)");
  bigNum(s, 3.75, 1.7, 3.0, "7.8M", "orders per day (Redseer)");
  bigNum(s, 6.9, 1.7, 3.0, "6,000+", "dark stores (Bernstein)");
  bigNum(s, 10.05, 1.7, 3.0, "40–45%", "forward growth p.a.");
  card(s, 0.6, 3.6, 6.05, 3.1, "Share war, six deep pockets",
    "Blinkit ~46% · Instamart ~24% · Zepto ~22% · Amazon Now + Flipkart Minutes + BB Now ~8–10% and scaling (~1,000+ new dark stores between the entrants in 2026).\n\nSwitching cost ≈ zero: 3+ apps per user, promo arbitrage is rational customer behavior.");
  card(s, 6.9, 3.6, 6.05, 3.1, "So what",
    "When speed, assortment and price converge, differentiation shifts to personalization, subscription lock-in and CLV-managed promo efficiency.\n\nThat is exactly the territory of this engagement.", ORANGE);
}

// ---------------- 4 · Retention math ----------------
{
  const s = slideBase("Why retention is THE profit lever — arithmetic, not opinion", "Situation");
  const rows = [
    [{ text: "Per-order economics", options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } }, { text: "₹ / order", options: { bold: true, color: "FFFFFF", fill: { color: NAVY }, align: "right" } }],
    ["Average order value", "450 – 710"],
    ["Gross margin (product + take rate)", "65 – 120"],
    ["Delivery + dark-store allocation", "(55 – 80)"],
    ["Promo / discount", "(15 – 40)"],
    [{ text: "Contribution margin", options: { bold: true } }, { text: "(10) – +30", options: { bold: true, color: ORANGE, align: "right" } }],
  ].map(r => r.map(c => typeof c === "string" ? { text: c, options: { align: c.match(/\d/) ? "right" : "left" } } : c));
  s.addTable(rows, { x: 0.6, y: 1.7, w: 5.9, colW: [4.1, 1.8], fontFace: F, fontSize: 13, color: INK, border: { type: "solid", color: "D5DDE7", pt: 0.75 }, fill: { color: "FFFFFF" }, rowH: 0.42, margin: 0.06 });
  s.addText([
    { text: "CAC ₹400–800", options: { bold: true, color: NAVY } },
    { text: "  ÷  CM ₹10–30/order\n", options: {} },
    { text: "= 15–40 orders to repay acquisition\n\n", options: { bold: true, fontSize: 20, color: ORANGE } },
    { text: "At 3–4 orders/month that is 4–10+ months of sustained activity. With 50–65% of new users lapsing within 90 days, ", options: {} },
    { text: "the majority of acquired customers never repay their own CAC.", options: { bold: true } },
    { text: "\n\nEvery retained customer is CAC-free: a 1-point retention gain flows almost entirely to contribution margin.", options: { color: GREY, italic: true } },
  ], { x: 7.0, y: 1.8, w: 5.7, h: 4.6, fontFace: F, fontSize: 14.5, color: INK, margin: 0, valign: "top" });
}

// ---------------- 5 · Problem & objectives ----------------
{
  const s = slideBase("The board question, made answerable", "Problem statement");
  s.addText("“We know who our customers are. We do not know which ones are about to leave, what they are worth, or what intervention would keep them — every retention rupee is spent as an untargeted discount.”",
    { x: 0.6, y: 1.55, w: 12.1, h: 0.95, fontFace: F, fontSize: 16, italic: true, color: NAVY, margin: 0 });
  const rows = [
    ["Objective", "Baseline", "Target (12m)"].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } })),
    ["90-day new-customer retention", "38%", "48%  (+10pp)"],
    ["Quarterly churn, top-2 CLV deciles", "18%", "≤ 12%"],
    ["Retention-marketing ROI (incremental CM ÷ promo)", "0.7x", "≥ 2.0x"],
    ["Monthly order frequency, retained base", "3.2", "4.0 (18m)"],
    ["Churn-model performance", "—", "AUC ≥ 0.80 · lift ≥ 3x"],
  ];
  s.addTable(rows, { x: 0.6, y: 2.75, w: 9.6, colW: [5.6, 1.8, 2.2], fontFace: F, fontSize: 13.5, color: INK, border: { type: "solid", color: "D5DDE7", pt: 0.75 }, rowH: 0.5, margin: 0.06 });
  card(s, 10.5, 2.75, 2.45, 3.0, "North Star", "CM-positive Monthly Active Customers — customers whose 90-day contribution margin exceeds their promo + servicing cost.", ORANGE);
}

// ---------------- 6 · Approach ----------------
{
  const s = slideBase("Diagnose → Design → Pilot → Scale, in four workstreams", "Approach");
  const ws = [
    ["1 · Value Diagnostics", "EDA on 1.07M raw rows · cohort retention · RFM · CLV (BG/NBD + Gamma-Gamma) · root cause"],
    ["2 · Intelligence Build", "Leakage-proof churn model · 18-feature store · K-Means discovery segmentation"],
    ["3 · Experience & AI Design", "Targeting matrix · 12-initiative AI portfolio · 5 GenAI services with unit economics · TO-BE journeys & architecture"],
    ["4 · Value Case & Mobilization", "Driver-based 5-yr financial model (116 formulas) · risk register · KPI tree · Kotter change plan"],
  ];
  ws.forEach((w, i) => card(s, 0.6 + (i % 2) * 6.3, 1.7 + Math.floor(i / 2) * 2.6, 6.05, 2.35, w[0], w[1]));
  s.addText("Discipline: every recommendation traceable to a number in the data or a cited market fact.", { x: 0.6, y: 6.75, w: 12, h: 0.35, fontFace: F, fontSize: 12, italic: true, color: GREY, margin: 0 });
}

// ---------------- 7 · Data foundation ----------------
{
  const s = slideBase("Data foundation: real transactions, audited cleaning", "Diagnosis · data");
  const rows = [
    ["Cleaning step", "Rows", "Rule"].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } })),
    ["Raw (UCI Online Retail II, Dec-09 → Dec-11)", "1,067,371", "—"],
    ["Registered customers only", "824,364", "Guest checkouts have no retention identity"],
    ["Remove cancellations & fee lines", "802,966", "Invoice ‘C*’, POST / BANK CHARGES / etc."],
    ["Positive qty & price · dedup", "776,844", "Entry errors, double scans"],
  ];
  s.addTable(rows, { x: 0.6, y: 1.7, w: 9.4, colW: [4.6, 1.6, 3.2], fontFace: F, fontSize: 12.5, color: INK, border: { type: "solid", color: "D5DDE7", pt: 0.75 }, rowH: 0.48, margin: 0.06 });
  bigNum(s, 10.3, 1.8, 2.6, "5,853", "customers");
  bigNum(s, 10.3, 3.5, 2.6, "36,600", "orders · 24 months");
  s.addText([{ text: "Two-dataset strategy: ", options: { bold: true, color: NAVY } },
    { text: "behavior validated on real grocery-style repeat purchasing; economics calibrated to Indian q-commerce disclosures (AOV ₹550, CM 18%, CAC ₹400–800). The method transfers; the money is local. Limitation stated openly — hiding it fails diligence.", options: {} }],
    { x: 0.6, y: 4.6, w: 9.4, h: 1.6, fontFace: F, fontSize: 13, color: INK, margin: 0, valign: "top" });
}

// ---------------- 8 · Cohort cliff ----------------
{
  const s = slideBase("The burning platform: the retention cliff is Month 1", "Diagnosis · findings");
  img(s, "fig_cohort_heatmap.png", 0.6, 1.55, 7.6, 1.571);
  bullets(s, [
    "Cohort retention falls to ~21% by Month 1, ~22% at M3 — then flattens: survivors of the first 90 days become loyalists.",
    "All value leakage is front-loaded — mirroring the industry's 50–65% 90-day lapse.",
    "Implication: fight the war in orders 1→3, not in generic loyalty.",
  ], { x: 8.5, y: 1.9, w: 4.3, h: 4.6, size: 13.5, gap: 12 });
}

// ---------------- 9 · Repeat funnel ----------------
{
  const s = slideBase("27.7% never order twice; the funnel collapses by order 3", "Diagnosis · findings");
  img(s, "fig_orders_per_customer.png", 0.6, 1.7, 7.0, 1.778);
  const f = [["Reach order 2", "72.3%"], ["Reach order 3", "56.2%"], ["Reach order 5", "36.6%"], ["Reach order 10", "16.4%"]];
  f.forEach((r, i) => {
    s.addText(r[1], { x: 8.2, y: 1.75 + i * 1.05, w: 1.8, h: 0.5, fontFace: F, fontSize: 24, bold: true, color: i === 1 ? ORANGE : NAVY, margin: 0 });
    s.addText(r[0], { x: 10.1, y: 1.85 + i * 1.05, w: 2.6, h: 0.5, fontFace: F, fontSize: 13, color: GREY, margin: 0 });
  });
  s.addText("Steepest drop 1→3: the habit-formation window.", { x: 8.2, y: 6.1, w: 4.6, h: 0.6, fontFace: F, fontSize: 13, italic: true, color: NAVY, margin: 0 });
}

// ---------------- 10 · Concentration ----------------
{
  const s = slideBase("Top 10% of customers = 63.9% of revenue — retention must be CLV-weighted", "Diagnosis · findings");
  img(s, "fig_pareto.png", 0.6, 1.6, 7.4, 1.778);
  bullets(s, [
    "Churned customers = 50.7% of heads but only 19.3% of lifetime revenue — headcount churn and value churn are different problems.",
    "80.7% of revenue sits with the active base: retention is first a protection program, second a rescue program.",
    "Uniform coupons are therefore mathematically wasteful — the value case starts here.",
  ], { x: 8.3, y: 1.9, w: 4.5, h: 4.6, size: 13.5, gap: 12 });
}

// ---------------- 11 · Segments ----------------
{
  const s = slideBase("Nine personas, one asymmetry: 34% of customers carry 79% of revenue", "Diagnosis · segmentation");
  img(s, "fig_segments.png", 0.6, 1.6, 7.9, 2.0);
  bullets(s, [
    "Champions (25% of base, 69% of revenue): protect — never discount.",
    "Potential Loyalists: the #1 growth segment — habit window, high predicted CLV.",
    "Hibernating/Lost (22% of base, 3.7% of revenue): where today's blast coupons die. Stop paid spend here.",
  ], { x: 8.75, y: 1.9, w: 4.05, h: 4.6, size: 13, gap: 12 });
}

// ---------------- 12 · CLV ----------------
{
  const s = slideBase("CLV engine: BG/NBD + Gamma-Gamma, computed honestly", "Diagnosis · CLV");
  img(s, "fig_clv_dist.png", 0.6, 1.6, 7.6, 1.875);
  bullets(s, [
    "Median 12-month CLV £92 (CM basis); top decile holds 61.5% of predicted value.",
    "Dropout parameter a=0.074 → churn is a fade-out, not an event — reshaping intervention design.",
    "Caught & fixed a real library pitfall (negative CLV when Gamma-Gamma q<1) by computing CLV explicitly.",
  ], { x: 8.5, y: 1.9, w: 4.3, h: 4.8, size: 13, gap: 12 });
}

// ---------------- 13 · Root cause ----------------
{
  const s = slideBase("Five whys: churn is an organizational measurement problem first", "Diagnosis · root cause");
  const whys = [
    "Most customers churn in 90 days → they never form a repeat habit (funnel 100→72→56%).",
    "No habit → the second order has no differentiated trigger: full price, nothing personal.",
    "No trigger → CRM sends uniform campaigns; no per-customer timing or offer intelligence.",
    "No intelligence → CLV and churn-risk aren't operating metrics; data is siloed; no model in production.",
    "Not computed → retention has no P&L owner and no CM-denominated target — the org optimizes GMV.",
  ];
  whys.forEach((w, i) => {
    s.addText("WHY " + (i + 1), { x: 0.7, y: 1.65 + i * 0.98, w: 1.1, h: 0.5, fontFace: F, fontSize: 14, bold: true, color: i === 4 ? ORANGE : NAVY, margin: 0 });
    s.addText(w, { x: 1.95, y: 1.62 + i * 0.98, w: 10.7, h: 0.9, fontFace: F, fontSize: 13.5, color: i === 4 ? NAVY : INK, bold: i === 4, margin: 0, valign: "top" });
  });
  s.addText("Fix the owner and the denomination, and the signals already in the data start triggering action.", { x: 0.7, y: 6.6, w: 12, h: 0.4, fontFace: F, fontSize: 12.5, italic: true, color: GREY, margin: 0 });
}

// ---------------- 14 · Churn model ----------------
{
  const s = slideBase("Churn model: leakage-proof by design, honest by choice", "Intelligence · ML");
  img(s, "fig_roc_lift.png", 0.6, 1.65, 8.4, 2.444);
  bullets(s, [
    "Temporal split: features strictly pre-cutoff, labels from the next 180 days — no leakage.",
    "Scoreable-active population only (2,207): predicting the already-dead inflates AUC and helps no one.",
    "XGBoost AUC 0.778 · PR-AUC 0.504 vs 0.236 base · lift 2.2x — logistic nearly matches → champion (explainable) / challenger (scalable).",
  ], { x: 0.6, y: 5.35, w: 12.1, h: 1.8, size: 13, gap: 6 });
}

// ---------------- 15 · Drivers ----------------
{
  const s = slideBase("What drives churn: rhythm and momentum, not demographics", "Intelligence · ML");
  img(s, "fig_feature_importance.png", 0.6, 1.55, 6.9, 1.455);
  bullets(s, [
    "Relative recency (silence ÷ own average gap) and gap acceleration rank at the top — churn is visible as cadence decay weeks before the 90-day line.",
    "Validates weekly scoring: fade-out churn needs early detection, not event detection.",
    "A monthly buyer silent 60 days is at risk; a quarterly buyer isn't — personal rhythm beats global thresholds.",
  ], { x: 7.9, y: 1.9, w: 4.9, h: 4.8, size: 13.5, gap: 12 });
}

// ---------------- 16 · Targeting matrix ----------------
{
  const s = slideBase("The targeting matrix: intervene where risk × value concentrates", "Intelligence · targeting");
  img(s, "fig_targeting_matrix.png", 0.6, 1.55, 6.6, 1.5);
  bullets(s, [
    "Biggest number on the board is high-CLV / low-risk (£961K): retention is first a protection program.",
    "High-CLV / high-risk cell → concierge save: GenAI-briefed human outreach.",
    "High-risk cells skew low-CLV → churn-probability-only targeting (industry default) provably burns money.",
    "Low-CLV rows: organic lifecycle only — no paid offers.",
  ], { x: 7.5, y: 1.9, w: 5.3, h: 4.9, size: 13, gap: 11 });
}

// ---------------- 17 · AI portfolio ----------------
{
  const s = slideBase("Twelve initiatives, three waves — sequenced by impact vs effort", "AI strategy");
  img(s, "fig_impact_effort.png", 0.6, 1.5, 7.4, 1.429);
  bullets(s, [
    "Wave 1 (0–4m): monetize what's built — churn/CLV engines, personal-gap nudges, concierge saves, support copilot.",
    "Wave 2 (4–10m): change the experience — offer-value bandit (largest CM lever) + GenAI Smart Basket (habit engine).",
    "Wave 3: staged behind an incrementality gate — knowing what NOT to build yet is the senior judgment.",
  ], { x: 8.25, y: 1.9, w: 4.55, h: 4.9, size: 13, gap: 12 });
}

// ---------------- 18 · GenAI unit econ ----------------
{
  const s = slideBase("GenAI passes the CFO gate — priced per interaction, before build", "AI strategy · GenAI");
  img(s, "fig_genai_unit_econ.png", 0.6, 1.7, 8.6, 1.979);
  bullets(s, [
    "Support copilot ₹6.1/ticket vs ₹35–60 human handle cost.",
    "Concierge brief ₹8.4 against £-thousands of CLV at risk.",
    "Guardrails: grounded generation (no invented prices/SKUs), offer caps enforced outside the model, per-use-case token budgets with auto-degrade.",
  ], { x: 9.4, y: 1.9, w: 3.4, h: 4.9, size: 12.5, gap: 12 });
}

// ---------------- 19 · TO-BE journey ----------------
{
  const s = slideBase("TO-BE journey: the silent days 3–25 become the designed moment", "TO-BE design");
  const steps = [
    ["First order", "Protection SLA — no silent substitutions; instant goodwill on any miss"],
    ["Day 2–3", "Smart Basket seed from order #1 (GenAI)"],
    ["Personal-gap window", "Reorder nudge at 1.5× own median gap — offer-free first"],
    ["Order 3", "Non-discount habit reward (free-delivery month, early slots)"],
    ["Risk drift", "Model flags early → automated save (Med CLV) or concierge (High CLV)"],
    ["Genuine lapse, low CLV", "Organic lifecycle only — no paid win-back"],
  ];
  steps.forEach((st, i) => {
    const x = 0.6 + (i % 3) * 4.2, y = 1.8 + Math.floor(i / 3) * 2.5;
    card(s, x, y, 3.95, 2.2, st[0], st[1], i === 2 ? ORANGE : NAVY);
  });
  s.addText("Every lane runs against an always-on 10% holdout — ROI becomes a measurement, not a claim.", { x: 0.6, y: 6.8, w: 12, h: 0.4, fontFace: F, fontSize: 12.5, italic: true, color: GREY, margin: 0 });
}

// ---------------- 20 · Financial case ----------------
{
  const s = slideBase("The value case: ₹122 Cr NPV, 2.0x ROI, ~17-month payback", "Financials");
  s.addChart(p.ChartType.bar, [
    { name: "Benefits", labels: ["Y1", "Y2", "Y3", "Y4", "Y5"], values: [28.2, 65.8, 94.0, 94.0, 94.0] },
    { name: "Costs", labels: ["Y1", "Y2", "Y3", "Y4", "Y5"], values: [38.9, 38.1, 37.0, 37.0, 37.0] },
  ], {
    x: 0.6, y: 1.7, w: 7.2, h: 4.9,
    barDir: "col", chartColors: [NAVY, "C9D3E0"],
    showTitle: true, title: "Benefits vs costs (₹ Cr)", titleFontSize: 13, titleColor: NAVY,
    showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 9, dataLabelColor: GREY,
    catAxisLabelColor: GREY, valAxisLabelColor: GREY,
    valGridLine: { color: "E4E9F0", size: 0.5 }, catGridLine: { style: "none" },
    showLegend: true, legendPos: "b", legendColor: GREY, fontFace: F,
  });
  bigNum(s, 8.3, 1.8, 2.2, "₹121.7 Cr", "5-yr NPV @12%", GOOD);
  bigNum(s, 10.6, 1.8, 2.2, "2.0x", "5-yr ROI", GOOD);
  bigNum(s, 8.3, 3.6, 2.2, "17 mo", "payback", NAVY);
  bigNum(s, 10.6, 3.6, 2.2, "₹57 Cr", "steady-state net / yr", NAVY);
  s.addText("Y1 is net −₹10.7 Cr by design — the investment year. 60.6% of Y3 benefits are retention CM growth, not cost-cutting.", { x: 8.3, y: 5.5, w: 4.5, h: 1.1, fontFace: F, fontSize: 12, color: INK, margin: 0, valign: "top" });
}

// ---------------- 21 · Sensitivity & risk ----------------
{
  const s = slideBase("The case survives its own worst corner", "Financials · risk");
  const rows = [
    ["NPV grid (₹ Cr)", "CM 14%", "CM 16%", "CM 18%", "CM 20%"].map(t => ({ text: t, options: { bold: true, color: "FFFFFF", fill: { color: NAVY } } })),
    ["Lift +4pp", "14", "24", "33", "43"],
    ["Lift +8pp", "63", "76", "89", "103"],
    [{ text: "Lift +10pp (base)", options: { bold: true } }, "87", "104", { text: "122", options: { bold: true, color: "FFFFFF", fill: { color: ORANGE } } }, "132"],
    ["Lift +14pp", "136", "158", "180", "209"],
  ];
  s.addTable(rows, { x: 0.6, y: 1.75, w: 6.4, colW: [2.0, 1.1, 1.1, 1.1, 1.1], fontFace: F, fontSize: 12.5, color: INK, align: "center", border: { type: "solid", color: "D5DDE7", pt: 0.75 }, rowH: 0.48, margin: 0.04 });
  s.addText("Worst corner (+4pp, 14% CM) is still +₹14 Cr NPV.", { x: 0.6, y: 4.6, w: 6.4, h: 0.4, fontFace: F, fontSize: 13, bold: true, color: GOOD, margin: 0 });
  card(s, 7.4, 1.75, 5.4, 4.7, "Top risks (L×I) & the one control that matters",
    "1 · Churn-lift over-stated (15) → the always-on holdout converts the assumption into a measurement within a quarter.\n\n2 · CRM org resistance (12) → Kotter plan, CM-based incentives, matrix as the team's own tool.\n\n3 · Competitor promo war resets baselines (12) → the holdout again: it isolates program effect from market noise.\n\nDPDP consent, GenAI hallucination, LLM cost, drift and talent each carry named mitigations and owners in the register.");
}

// ---------------- 22 · Roadmap ----------------
{
  const s = slideBase("Implementation roadmap: prove, then scale", "Mobilization");
  const waves = [
    ["WAVE 1 · Months 0–4 · ₹18 Cr", "Feature store + weekly scoring · personal-gap nudges · concierge saves · support copilot · generated copy · holdout live from day one", ORANGE],
    ["CHECKPOINT · Day 90", "Holdout-measured incremental CM must read positive before Wave 2 release — the funding gate.", NAVY],
    ["WAVE 2 · Months 4–10 · ₹8 Cr", "Offer-value bandit · GenAI Smart Basket · conversational reorder (WhatsApp/vernacular) · complaint-theme ops feed", ORANGE],
    ["WAVE 3 · Months 10+", "Meal-planner-to-basket · substitution-rescue forecasting — each behind its own incrementality gate", NAVY],
  ];
  waves.forEach((w, i) => {
    card(s, 0.6, 1.65 + i * 1.32, 12.15, 1.15, w[0], w[1], w[2]);
  });
}

// ---------------- 23 · Governance ----------------
{
  const s = slideBase("Governance: a KPI tree with guardrails, and an owner", "Mobilization");
  card(s, 0.6, 1.7, 6.0, 5.0, "KPI tree (workbook tab, live)",
    "North Star: CM-positive Monthly Active Customers\n\nL1 outcomes: 90-day retention 38→48% · top-decile churn ≤12% · retention ROI ≥2.0x\n\nL2 drivers: order-2 conversion 55→70% · frequency 3.2→4.0 · blanket-coupon share <20%\n\nL3 health: model AUC ≥0.80 · PSI <0.2 · GenAI unit cost in budget · consent opt-in >60%\n\nGuardrails: de-funded segments' volume ≥92 index · complaint rate ≤100 — guardrails make aggressive reallocation safe.");
  card(s, 6.85, 1.7, 6.1, 5.0, "Change plan (Kotter, compressed)",
    "Urgency: the M1 cliff and 0.7x ROI, told in CM.\nCoalition: CGO + CFO (model co-owner) + CRM Head (co-designer) + DS.\nVision: “every retention rupee earns ≥2x, provably.”\nWins: named high-CLV customers rescued in the first 90 days.\nAnchor: a retention P&L owner and CM+ MAC on the exec dashboard — this fixes the Phase-3 root cause, not just the symptom.");
}

// ---------------- 24 · The ask ----------------
{
  const s = p.addSlide();
  s.background = { color: NAVY };
  s.addText("Decision requested", { x: 0.9, y: 1.0, w: 11.5, h: 0.7, fontFace: F, fontSize: 34, bold: true, color: "FFFFFF", margin: 0 });
  const asks = [
    "Fund Wave 1: ₹18 Cr — feature store, weekly churn/CLV scoring, nudges, concierge saves, support copilot.",
    "Appoint a retention P&L owner reporting to the CGO, targeted on CM-positive MAC.",
    "Approve the always-on 10% holdout as the program's measurement standard.",
    "Reconvene at Day 90: Wave 2 (₹8 Cr) releases only on a positive holdout-measured read.",
  ];
  asks.forEach((a, i) => {
    s.addText(String(i + 1), { x: 0.95, y: 2.2 + i * 1.0, w: 0.6, h: 0.6, fontFace: F, fontSize: 24, bold: true, color: ORANGE, margin: 0 });
    s.addText(a, { x: 1.7, y: 2.22 + i * 1.0, w: 10.8, h: 0.9, fontFace: F, fontSize: 16.5, color: "EAF0F7", margin: 0, valign: "top" });
  });
  s.addText("₹122 Cr NPV · 2.0x ROI · 17-month payback · NPV-positive at the worst sensitivity corner", { x: 0.9, y: 6.5, w: 11.5, h: 0.5, fontFace: F, fontSize: 14, bold: true, color: ORANGE, margin: 0 });
}

p.writeFile({ fileName: "RetainX_Executive_Deck.pptx" }).then(() => console.log("deck written"));
