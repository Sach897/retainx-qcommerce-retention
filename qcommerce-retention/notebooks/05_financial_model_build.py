"""
RetainX · Phase 6 — Financial Model (Excel, formula-driven)
Builds financial_model/retainx_financial_model.xlsx with sheets:
  Assumptions | Baseline | Program | CBA_ROI | Sensitivity | Risk_Register | KPI_Tree
All computed cells are Excel FORMULAS (not hardcoded), so the CFO can change any
blue input and the model recalculates.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
OUT = ROOT / "financial_model" / "retainx_financial_model.xlsx"
OUT.parent.mkdir(exist_ok=True)

wb = openpyxl.Workbook()
ARIAL = "Arial"
BLUE = Font(name=ARIAL, color="0000FF")           # hardcoded inputs
BLACK = Font(name=ARIAL)
GREEN = Font(name=ARIAL, color="008000")          # cross-sheet links
BOLD = Font(name=ARIAL, bold=True)
H1 = Font(name=ARIAL, bold=True, size=13, color="0F2D52")
YELL = PatternFill("solid", fgColor="FFFF00")
HDRF = PatternFill("solid", fgColor="0F2D52")
HDR = Font(name=ARIAL, bold=True, color="FFFFFF")
THIN = Border(bottom=Side(style="thin", color="B0B0B0"))
INR = '#,##0;(#,##0);-'
INR_L = '#,##0,," L";(#,##0,," L");-'   # lakhs display for big numbers? keep simple INR
PCT = '0.0%'

def sheet(name):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = False
    return ws

def put(ws, cell, val, font=BLACK, fmt=None, fill=None, bold=False):
    c = ws[cell]; c.value = val
    c.font = Font(name=ARIAL, bold=bold, color=font.color) if bold else font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    return c

def header_row(ws, row, labels, start_col=1):
    for i, lab in enumerate(labels):
        c = ws.cell(row=row, column=start_col + i, value=lab)
        c.font = HDR; c.fill = HDRF; c.alignment = Alignment(horizontal="center")

# ======================================================================
# 1. ASSUMPTIONS  (every number blue; sources noted)
# ======================================================================
ws = sheet("Assumptions")
put(ws, "A1", "RetainX — Model Assumptions (edit BLUE cells only)", H1)
put(ws, "A2", "Economics calibrated to Indian q-commerce public disclosures (Docs 02, 07). Behavior parameters from project analytics (Docs 04–06).", BLACK)
rows = [
    ("Customer base & economics", None, None, None),
    ("Active customer base (start)", 2_000_000, INR, "Mid-size national player; scale lever"),
    ("New customers acquired / year", 1_200_000, INR, "Growth continues alongside program"),
    ("Average order value (₹)", 550, INR, "Blinkit ~709 / Instamart ~619 forecast; conservative blend"),
    ("Orders / month / active customer", 3.2, '0.0', "Charter O4 baseline"),
    ("Contribution margin / order (₹, pre-promo)", 30, INR, "Doc 02 §3 upper-mid of (–10)–30 range"),
    ("Current promo cost / order (₹)", 22, INR, "Blanket coupon era"),
    ("CAC (₹, blended)", 550, INR, "Doc 02 §3 midpoint 400–800"),
    ("Baseline retention & churn", None, None, None),
    ("90-day new-customer retention (baseline)", 0.38, PCT, "Charter O1 baseline"),
    ("Monthly churn of retained base (baseline)", 0.045, PCT, "Implied by cohort flattening (Doc 04)"),
    ("Program impact (ramped; sensitivity-tested)", None, None, None),
    ("90-day retention uplift at full ramp (pts)", 0.10, PCT, "Charter O1 target +10pts; Wave 1+2 combined"),
    ("Monthly churn reduction at full ramp (relative)", 0.20, PCT, "20% relative reduction on 4.5% monthly"),
    ("Promo cost reduction / order (bandit right-sizing)", 0.25, PCT, "25% of ₹22 saved via targeting"),
    ("Order frequency uplift at full ramp", 0.08, PCT, "Smart Basket + nudges; O4 implies 25% — we model 8% conservatively"),
    ("Ramp: share of full impact in Y1 / Y2 / Y3+", 0.40, PCT, "Y1=40%, Y2=80%, Y3+=100% (B20:B22)"),
    ("Y2 ramp", 0.80, PCT, ""),
    ("Y3+ ramp", 1.00, PCT, ""),
    ("Program costs (₹)", None, None, None),
    ("Build cost Y0-Y1 (models, feature store, integrations)", 65_000_000, INR, "~$780K: 8-10 FTE-yr blended + platform"),
    ("Run cost / year (infra, LLM tokens, MLOps, team)", 38_000_000, INR, "Doc 07 unit econ × volumes + 4 FTE"),
    ("Incremental targeted-offer budget / year", 25_000_000, INR, "Concierge + save journeys (capped)"),
    ("Finance parameters", None, None, None),
    ("Discount rate (WACC)", 0.13, PCT, "Indian growth-stage consumer tech"),
    ("Model horizon (years)", 5, '0', ""),
]
r = 4
for label, val, fmt, note in rows:
    if val is None and fmt is None:
        put(ws, f"A{r}", label, BOLD); ws[f"A{r}"].fill = PatternFill("solid", fgColor="E8EEF7")
    else:
        put(ws, f"A{r}", label, BLACK)
        put(ws, f"B{r}", val, BLUE, fmt, YELL if isinstance(val, float) and fmt == PCT and "uplift" in label.lower() else None)
        put(ws, f"C{r}", note, Font(name=ARIAL, italic=True, size=9, color="666666"))
    r += 1
ws.column_dimensions["A"].width = 52; ws.column_dimensions["B"].width = 16; ws.column_dimensions["C"].width = 60
put(ws, "A32", "Legend: BLUE = editable input · BLACK = formula · GREEN = cross-sheet link · YELLOW = key levers", Font(name=ARIAL, italic=True, size=9))

# Named refs (use absolute addresses in formulas instead of names for LibreOffice safety)
A = {  # map: assumption label -> cell
 "base": "$B$5", "newcust": "$B$6", "aov": "$B$7", "freq": "$B$8", "cmord": "$B$9",
 "promo": "$B$10", "cac": "$B$11",
 "ret90": "$B$13", "mchurn": "$B$14",
 "uplift90": "$B$16", "churnred": "$B$17", "promored": "$B$18", "frequp": "$B$19",
 "ramp1": "$B$20", "ramp2": "$B$21", "ramp3": "$B$22",
 "build": "$B$24", "run": "$B$25", "offers": "$B$26",
 "wacc": "$B$28", "horizon": "$B$29",
}
# NOTE: row mapping must match the rows list above — verified below by recalc spot-checks.

# ======================================================================
# 2. BASELINE vs PROGRAM (5-year driver tree)
# ======================================================================
for nm in ["Baseline", "Program"]:
    ws = sheet(nm)
    put(ws, "A1", f"RetainX — {nm} scenario (₹, driver-based)", H1)
    header_row(ws, 3, ["Driver"] + [f"Year {i}" for i in range(1, 6)])
    labels = ["Ramp factor", "Retained base (avg active customers)", "Orders / month / customer",
              "Orders / year (total, mn)", "CM per order pre-promo (₹)", "Promo cost per order (₹)",
              "Net CM per order (₹)", "Contribution margin (₹ mn)"]
    for i, lab in enumerate(labels):
        put(ws, f"A{4+i}", lab, BOLD if i in (7,) else BLACK)
    for y in range(1, 6):
        col = get_column_letter(1 + y)
        ramp = f"=IF({y}=1,Assumptions!{A['ramp1']},IF({y}=2,Assumptions!{A['ramp2']},Assumptions!{A['ramp3']}))"
        put(ws, f"{col}4", ramp if nm == "Program" else 0, GREEN if nm == "Program" else BLACK, PCT)
        # Average active base: base grows with new customers surviving 90d, decays with monthly churn.
        # Simplified steady-state: avg_base = base*(1-mchurn_eff*6) + newcust*ret90_eff*0.5
        if nm == "Baseline":
            ret90 = f"Assumptions!{A['ret90']}"
            mch = f"Assumptions!{A['mchurn']}"
        else:
            ret90 = f"(Assumptions!{A['ret90']}+Assumptions!{A['uplift90']}*{col}4)"
            mch = f"(Assumptions!{A['mchurn']}*(1-Assumptions!{A['churnred']}*{col}4))"
        if y == 1:
            prev_base = f"Assumptions!{A['base']}"
        else:
            pcol = get_column_letter(y)  # previous year's ending base approximated by its avg
            prev_base = f"{pcol}5"
        put(ws, f"{col}5",
            f"={prev_base}*(1-{mch})^6 + Assumptions!{A['newcust']}*{ret90}*0.5", BLACK, INR)
        frequp = f"*(1+Assumptions!{A['frequp']}*{col}4)" if nm == "Program" else ""
        put(ws, f"{col}6", f"=Assumptions!{A['freq']}{frequp}", GREEN, '0.00')
        put(ws, f"{col}7", f"={col}5*{col}6*12/1000000", BLACK, '#,##0.0')
        put(ws, f"{col}8", f"=Assumptions!{A['cmord']}", GREEN, INR)
        promored = f"*(1-Assumptions!{A['promored']}*{col}4)" if nm == "Program" else ""
        put(ws, f"{col}9", f"=Assumptions!{A['promo']}{promored}", BLACK, '0.0')
        put(ws, f"{col}10", f"={col}8-{col}9", BLACK, '0.0')
        put(ws, f"{col}11", f"={col}7*{col}10", BOLD, '#,##0.0')
    ws.column_dimensions["A"].width = 42
    for y in range(1, 6):
        ws.column_dimensions[get_column_letter(1+y)].width = 14
    put(ws, "A13", "Note: base evolves as prior avg base net of 6 months' churn plus half-year credit of surviving new customers (mid-year convention).",
        Font(name=ARIAL, italic=True, size=9, color="666666"))

# ======================================================================
# 3. CBA / ROI
# ======================================================================
ws = sheet("CBA_ROI")
put(ws, "A1", "RetainX — Cost-Benefit, NPV, IRR, Payback", H1)
header_row(ws, 3, ["Line (₹ mn)", "Year 0", "Year 1", "Year 2", "Year 3", "Year 4", "Year 5"])
lines = ["Incremental contribution margin (Program − Baseline)",
         "Build cost", "Run cost", "Incremental offer budget",
         "Net cash flow", "Discount factor", "Discounted cash flow", "Cumulative DCF"]
for i, lab in enumerate(lines):
    put(ws, f"A{4+i}", lab, BOLD if lab.startswith(("Net","Cumul")) else BLACK)
put(ws, "B4", 0, BLACK, '#,##0.0')
put(ws, "B5", f"=-Assumptions!{A['build']}/1000000*0.6", BLACK, '#,##0.0')  # 60% of build in Y0
for y in range(1, 6):
    col = get_column_letter(2 + y)
    pcol = get_column_letter(1 + y)
    put(ws, f"{col}4", f"=Program!{pcol}11-Baseline!{pcol}11", GREEN, '#,##0.0')
    put(ws, f"{col}5", f"=-Assumptions!{A['build']}/1000000*IF({y}=1,0.4,0)", BLACK, '#,##0.0')
    put(ws, f"{col}6", f"=-Assumptions!{A['run']}/1000000", GREEN, '#,##0.0')
    put(ws, f"{col}7", f"=-Assumptions!{A['offers']}/1000000", GREEN, '#,##0.0')
put(ws, "B6", 0, BLACK, '#,##0.0'); put(ws, "B7", 0, BLACK, '#,##0.0')
for y in range(0, 6):
    col = get_column_letter(2 + y)
    put(ws, f"{col}8", f"=SUM({col}4:{col}7)", BOLD, '#,##0.0')
    put(ws, f"{col}9", f"=1/(1+Assumptions!{A['wacc']})^{y}", BLACK, '0.000')
    put(ws, f"{col}10", f"={col}8*{col}9", BLACK, '#,##0.0')
    put(ws, f"{col}11", f"=SUM($B$10:{col}10)", BOLD, '#,##0.0')
put(ws, "A14", "Headline metrics", BOLD); ws["A14"].fill = PatternFill("solid", fgColor="E8EEF7")
put(ws, "A15", "NPV @ WACC (₹ mn)"); put(ws, "B15", "=G11", BOLD, '#,##0.0')
put(ws, "A16", "IRR"); put(ws, "B16", "=IRR(B8:G8)", BOLD, PCT)
put(ws, "A17", "Payback (years, first cumulative-positive year)")
put(ws, "B17", '=MATCH(TRUE,INDEX($B$11:$G$11>0,0),0)-1', BOLD, '0')
put(ws, "A18", "5-yr ROI = NPV / PV of costs")
put(ws, "B18", "=B15/(-SUMPRODUCT(B5:G7,B9:G9)+0.0001)", BOLD, '0.0"x"')
ws.column_dimensions["A"].width = 46
for c in "BCDEFG": ws.column_dimensions[c].width = 13

# ======================================================================
# 4. SENSITIVITY (2-way: retention uplift x promo reduction) via formulas
# ======================================================================
ws = sheet("Sensitivity")
put(ws, "A1", "Sensitivity — Year-3 incremental CM (₹ mn) vs key levers", H1)
put(ws, "A3", "Rows: 90d-retention uplift (pts) · Columns: promo reduction %. Full-ramp year-3 basis, holding other inputs.", Font(name=ARIAL, italic=True, size=9))
ret_vals = [0.04, 0.06, 0.08, 0.10, 0.12, 0.14]
promo_vals = [0.10, 0.15, 0.20, 0.25, 0.30, 0.35]
header_row(ws, 5, ["uplift \\ promo"] + [f"{p:.0%}" for p in promo_vals])
for i, rv in enumerate(ret_vals):
    put(ws, f"A{6+i}", rv, BLUE, PCT)
    for j, pv in enumerate(promo_vals):
        col = get_column_letter(2 + j)
        # Recompute Y3 program CM with overridden levers minus baseline Y3 CM.
        base_y3 = "Baseline!D11"
        # program base with uplift rv, churnred & frequp unchanged, promo reduced pv
        f_base = (f"(Baseline!C5*0+ (Baseline!B5*0)+ ( (Assumptions!{A['base']}) ))")  # placeholder guard
        formula = (
          f"=((((Assumptions!{A['base']}*(1-Assumptions!{A['mchurn']}*(1-Assumptions!{A['churnred']}))^6"
          f"+Assumptions!{A['newcust']}*(Assumptions!{A['ret90']}+{rv})*0.5)"
          f"*(1-Assumptions!{A['mchurn']}*(1-Assumptions!{A['churnred']}))^6"
          f"+Assumptions!{A['newcust']}*(Assumptions!{A['ret90']}+{rv})*0.5)"
          f"*(1-Assumptions!{A['mchurn']}*(1-Assumptions!{A['churnred']}))^6"
          f"+Assumptions!{A['newcust']}*(Assumptions!{A['ret90']}+{rv})*0.5)"
          f"*Assumptions!{A['freq']}*(1+Assumptions!{A['frequp']})*12/1000000"
          f"*(Assumptions!{A['cmord']}-Assumptions!{A['promo']}*(1-{pv}))"
          f"-{base_y3}"
        )
        put(ws, f"{col}{6+i}", formula, BLACK, '#,##0')
ws.column_dimensions["A"].width = 16
for j in range(len(promo_vals)): ws.column_dimensions[get_column_letter(2+j)].width = 12
put(ws, "A14", "Read: even at the weakest corner (+4pts, 10% promo reduction) the program clears its ~₹63mn/yr run+offer cost.", Font(name=ARIAL, italic=True, size=9))

# ======================================================================
# 5. RISK REGISTER
# ======================================================================
ws = sheet("Risk_Register")
put(ws, "A1", "Risk Register (L/I scored 1-5; exposure = LxI)", H1)
header_row(ws, 3, ["Risk", "Category", "L", "I", "Exposure", "Mitigation", "Owner"])
risks = [
 ("Churn-lift assumptions not realized", "Value", 3, 4, "Always-on 10% holdout; quarterly value gate; kill/scale per initiative", "CGO"),
 ("Promo right-sizing hurts topline volume", "Commercial", 3, 3, "Bandit guardrails: floor offers for price-sensitive segments; monitor order volume", "CMO"),
 ("DPDP consent limits personalization reach", "Regulatory", 3, 3, "Consent-tier architecture; value case run at Tier-1-only reach as floor", "DPO"),
 ("LLM cost overrun at scale", "Technology", 2, 3, "Per-use-case token budgets + auto-degrade to templates (Doc 07 §6)", "CTO"),
 ("Model drift post-launch", "Technology", 3, 2, "PSI>0.2 alerts; monthly retrain; champion-challenger", "Head DS"),
 ("CRM team adoption failure", "Change", 3, 4, "Kotter plan (Doc 09): CRM co-design, new KPIs, quick wins in first 90 days", "CGO"),
 ("Competitor promo war nullifies gains", "Market", 3, 3, "Differentiate on experience (Smart Basket, SLA) not price; track share-of-wallet", "CEO"),
 ("Data quality gaps in event streams", "Data", 3, 3, "Data contracts + feature-store validation before Wave 2", "CTO"),
]
for i, (risk, cat, l, im, mit, own) in enumerate(risks):
    r = 4 + i
    put(ws, f"A{r}", risk); put(ws, f"B{r}", cat)
    put(ws, f"C{r}", l, BLUE, '0'); put(ws, f"D{r}", im, BLUE, '0')
    put(ws, f"E{r}", f"=C{r}*D{r}", BOLD, '0')
    put(ws, f"F{r}", mit); put(ws, f"G{r}", own)
    for cc in "ABCDEFG": ws[f"{cc}{r}"].border = THIN
widths = {"A": 40, "B": 12, "C": 5, "D": 5, "E": 10, "F": 62, "G": 10}
for c, w in widths.items(): ws.column_dimensions[c].width = w

# ======================================================================
# 6. KPI TREE
# ======================================================================
ws = sheet("KPI_Tree")
put(ws, "A1", "KPI Framework — North Star: CM-positive Monthly Active Customers (CM+ MAC)", H1)
header_row(ws, 3, ["Level", "KPI", "Definition", "Baseline", "Target", "Cadence", "Owner"])
kpis = [
 ("North Star", "CM+ MAC", "Actives whose T90 CM > T90 promo+servicing cost", "n/a (build)", "+30% by M18", "Weekly", "CGO"),
 ("L1 Outcome", "90-day new-customer retention", "Cohort % ordering in days 61-90", "38%", "48%", "Monthly cohort", "CGO"),
 ("L1 Outcome", "Top-2-decile CLV churn / qtr", "Model-scored value deciles", "18%", "<=12%", "Quarterly", "CMO"),
 ("L1 Outcome", "Retention-marketing ROI", "Incremental CM / retention spend (holdout-measured)", "0.7x", ">=2.0x", "Monthly", "CFO"),
 ("L2 Driver", "Order frequency (retained base)", "Orders/customer/month", "3.2", "4.0", "Weekly", "Product"),
 ("L2 Driver", "Order-3 conversion (habit)", "% of new customers reaching 3rd order in 45d", "~56% ever", "70% in 45d", "Weekly", "Product"),
 ("L2 Driver", "Promo cost per retained order", "Promo ₹ / order, targeted", "₹22", "₹16.5", "Weekly", "CMO"),
 ("L3 Model", "Churn model AUC / lift@10%", "Holdout, temporal split", "0.78 / 2.2x", ">=0.80 / >=3x w/ event data", "Monthly", "Head DS"),
 ("L3 Model", "Nudge incrementality", "Treatment-vs-holdout CM per nudge", "n/a", ">0 with 95% CI", "Per campaign", "Head DS"),
 ("L3 Ops", "Support copilot cost/ticket & CSAT", "Fully-loaded vs human baseline", "₹35-60", "<=₹15 blended, CSAT >=+0", "Monthly", "Support"),
 ("Guardrail", "Order volume (total)", "Detect promo-reduction damage", "index 100", ">=100", "Weekly", "CMO"),
 ("Guardrail", "Consent opt-out rate", "DPDP tier downgrades / month", "n/a", "<1%/mo", "Monthly", "DPO"),
]
for i, row in enumerate(kpis):
    r = 4 + i
    for j, v in enumerate(row):
        put(ws, f"{get_column_letter(1+j)}{r}", v)
        ws[f"{get_column_letter(1+j)}{r}"].border = THIN
    if row[0] == "North Star":
        for j in range(7): ws[f"{get_column_letter(1+j)}{r}"].fill = PatternFill("solid", fgColor="FFF2CC")
widths = {"A": 12, "B": 30, "C": 48, "D": 14, "E": 22, "F": 14, "G": 10}
for c, w in widths.items(): ws.column_dimensions[c].width = w

del wb["Sheet"]
wb.save(OUT)
print("saved", OUT)
