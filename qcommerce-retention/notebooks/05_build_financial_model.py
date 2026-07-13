"""
RetainX · Phase 6 — Financial Model builder (openpyxl)
Sheets: Assumptions | Benefits | Costs | Model | Sensitivity | Risk Register | KPI Framework
Conventions: Arial; blue = hardcoded input; black = formula; green = cross-sheet link;
             yellow fill = key assumptions to review. All results are formulas.
Units: ₹ Crore (1 Cr = 10M) unless stated.
"""
import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.utils import get_column_letter

BLUE = Font(name="Arial", color="0000FF")
BLACK = Font(name="Arial")
GREEN = Font(name="Arial", color="008000")
BOLD = Font(name="Arial", bold=True)
H1 = Font(name="Arial", bold=True, size=13, color="0F2D52")
YEL = PatternFill("solid", fgColor="FFFF00")
HDR = PatternFill("solid", fgColor="0F2D52")
HDRF = Font(name="Arial", bold=True, color="FFFFFF")
THIN = Border(bottom=Side(style="thin", color="B0B7C0"))
INR = '#,##0.0;(#,##0.0);-'
PCT = '0.0%'
NUM = '#,##0;(#,##0);-'

wb = openpyxl.Workbook()

def sheet(name):
    ws = wb.create_sheet(name)
    ws.sheet_view.showGridLines = True
    return ws

def put(ws, cell, val, font=BLACK, fmt=None, fill=None, bold=False):
    c = ws[cell]; c.value = val
    c.font = Font(name="Arial", bold=True) if bold else font
    if fmt: c.number_format = fmt
    if fill: c.fill = fill
    return c

# ======================================================================
# 1. ASSUMPTIONS
# ======================================================================
ws = sheet("Assumptions")
put(ws, "A1", "RetainX — Assumptions (₹ Crore unless stated) · blue = input, yellow = review with CFO", H1)
rows = [
    # label, cell value, fmt, note
    ("Business scale", None, None, ""),
    ("New customers acquired per year (mn)", 1.5, '0.0', "Calibrated to a mid-scale q-commerce player (~Instamart/Zepto tier)"),
    ("Active customer base (mn)", 2.0, '0.0', "Trailing-90d actives"),
    ("Average order value (₹)", 550, '#,##0', "Between Instamart ₹619 and blended tier-1/2; akoi/analyst 2026 forecasts"),
    ("Orders per active customer per month", 3.2, '0.0', "Charter baseline O4"),
    ("Contribution margin (% of AOV)", 0.18, PCT, "Doc 02 §3 unit economics (14–18% range, upper end for leader-adjacent)"),
    ("Baseline 90-day retention", 0.38, PCT, "Charter O1 baseline"),
    ("Current retention promo spend / yr", 120.0, INR, "Blanket coupons; to be reallocated"),
    ("Support tickets per year (mn)", 6.0, '0.0', "~0.25 tickets/order-month at scale"),
    ("Human cost per ticket (₹)", 45, '#,##0', "Blended handle cost"),
    ("Value drivers (program effect at full ramp)", None, None, ""),
    ("Retention lift (pp of 90-day retention)", 0.10, PCT, "Charter O1 target +10pp; sensitivity tests 4–14pp"),
    ("Annual CM per retained customer (₹) — formula", None, None, "= orders/mo x 12 x AOV x CM%"),
    ("Promo spend reallocated to zero/low-value cells", 0.25, PCT, "Matrix bottom rows stop receiving paid offers"),
    ("Ticket deflection via support copilot", 0.30, PCT, "Industry pilots 25–40%"),
    ("GenAI cost per deflected ticket (₹)", 6.1, '0.0', "Doc 07 unit economics"),
    ("Ramp & finance", None, None, ""),
    ("Benefit ramp Y1", 0.30, PCT, "Wave 1 only"),
    ("Benefit ramp Y2", 0.70, PCT, "Wave 2 live"),
    ("Benefit ramp Y3+", 1.00, PCT, "Full portfolio"),
    ("Discount rate (WACC proxy)", 0.12, PCT, "Indian growth-stage norm"),
    ("Costs", None, None, ""),
    ("Build cost Y1 (platform+models+GenAI svc)", 18.0, INR, "Feature store, decisioning, 4 GenAI services"),
    ("Build cost Y2 (Wave 2)", 8.0, INR, "Bandit + Smart Basket + conversational"),
    ("Run: platform & tooling / yr", 6.0, INR, ""),
    ("Run: retention squad (8-10 FTE) / yr", 8.0, INR, "DS, MLE, CRM ops, PM"),
    ("Run: GenAI tokens & infra / yr", 3.0, INR, "Volume x Doc 07 unit costs + headroom"),
    ("Incremental targeted offer budget / yr", 20.0, INR, "Capped offers, matrix mid cells only"),
]
r = 2
ASM = {}
for label, val, fmt, note in rows:
    if val is None and fmt is None:
        put(ws, f"A{r}", label, bold=True); ws[f"A{r}"].fill = PatternFill("solid", fgColor="E8EEF7")
    else:
        put(ws, f"A{r}", label)
        put(ws, f"B{r}", val, BLUE, fmt, YEL if "lift" in label.lower() or "Contribution margin" in label else None)
        put(ws, f"C{r}", note, Font(name="Arial", italic=True, color="666666"))
        ASM[label] = f"Assumptions!$B${r}"
    r += 1
# formula: annual CM per retained customer
row_cm = None
for k, ref in ASM.items():
    pass
# locate rows
def ref(label): return ASM[label]
# annual CM per retained customer formula cell
for rr in range(2, r):
    if ws[f"A{rr}"].value == "Annual CM per retained customer (₹) — formula":
        ws[f"B{rr}"] = (f"={ref('Orders per active customer per month')}*12*"
                        f"{ref('Average order value (₹)')}*{ref('Contribution margin (% of AOV)')}")
        ws[f"B{rr}"].font = BLACK; ws[f"B{rr}"].number_format = '#,##0'
        ASM["Annual CM per retained customer (₹) — formula"] = f"Assumptions!$B${rr}"
ws.column_dimensions["A"].width = 46; ws.column_dimensions["B"].width = 12; ws.column_dimensions["C"].width = 62

# ======================================================================
# 2. BENEFITS (Y1-Y5, ₹ Cr)
# ======================================================================
ws = sheet("Benefits")
put(ws, "A1", "Incremental Benefits (₹ Cr) — driver-based", H1)
years = ["Y1","Y2","Y3","Y4","Y5"]
for j, y in enumerate(years):
    put(ws, f"{get_column_letter(2+j)}3", y, HDRF, None, HDR)
put(ws, "A3", "Line", HDRF, None, HDR)
# ramp row
put(ws, "A4", "Benefit ramp %")
ws["B4"] = f"={ref('Benefit ramp Y1')}"; ws["C4"] = f"={ref('Benefit ramp Y2')}"
for col in ["D","E","F"]: ws[f"{col}4"] = f"={ref('Benefit ramp Y3+')}"
for col in "BCDEF": ws[f"{col}4"].number_format = PCT; ws[f"{col}4"].font = GREEN
# B1 retention CM
put(ws, "A5", "B1 · Retention uplift CM  (= new cust mn x lift pp x annual CM/cust x ramp / 1e7 x 1e6)")
for j in range(5):
    col = get_column_letter(2+j)
    # mn customers *1e6 * lift * ₹/cust => ₹ ; /1e7 => Cr
    ws[f"{col}5"] = (f"={ref('New customers acquired per year (mn)')}*1000000*"
                     f"{ref('Retention lift (pp of 90-day retention)')}*"
                     f"{ref('Annual CM per retained customer (₹) — formula')}*{col}4/10000000")
    ws[f"{col}5"].number_format = INR
put(ws, "A6", "B2 · Promo reallocation savings (= promo spend x % reallocated x ramp)")
for j in range(5):
    col = get_column_letter(2+j)
    ws[f"{col}6"] = (f"={ref('Current retention promo spend / yr')}*"
                     f"{ref('Promo spend reallocated to zero/low-value cells')}*{col}4")
    ws[f"{col}6"].number_format = INR
put(ws, "A7", "B3 · Support deflection savings (= tickets mn x deflection x (human−GenAI ₹) /1e7 x1e6)")
for j in range(5):
    col = get_column_letter(2+j)
    ws[f"{col}7"] = (f"={ref('Support tickets per year (mn)')}*1000000*"
                     f"{ref('Ticket deflection via support copilot')}*"
                     f"({ref('Human cost per ticket (₹)')}-{ref('GenAI cost per deflected ticket (₹)')})*{col}4/10000000")
    ws[f"{col}7"].number_format = INR
put(ws, "A8", "Total benefits", bold=True)
for j in range(5):
    col = get_column_letter(2+j)
    ws[f"{col}8"] = f"=SUM({col}5:{col}7)"; ws[f"{col}8"].number_format = INR
    ws[f"{col}8"].font = BOLD; ws[f"{col}8"].border = THIN
ws.column_dimensions["A"].width = 78
for c in "BCDEF": ws.column_dimensions[c].width = 11

# ======================================================================
# 3. COSTS (Y1-Y5, ₹ Cr)
# ======================================================================
ws = sheet("Costs")
put(ws, "A1", "Program Costs (₹ Cr)", H1)
for j, y in enumerate(years):
    put(ws, f"{get_column_letter(2+j)}3", y, HDRF, None, HDR)
put(ws, "A3", "Line", HDRF, None, HDR)
put(ws, "A4", "Build (capex-like)")
ws["B4"] = f"={ref('Build cost Y1 (platform+models+GenAI svc)')}"
ws["C4"] = f"={ref('Build cost Y2 (Wave 2)')}"
for col in ["D","E","F"]: ws[f"{col}4"] = 0
put(ws, "A5", "Run: platform & tooling")
put(ws, "A6", "Run: retention squad")
put(ws, "A7", "Run: GenAI tokens & infra")
put(ws, "A8", "Incremental targeted offers")
runrefs = ['Run: platform & tooling / yr','Run: retention squad (8-10 FTE) / yr',
           'Run: GenAI tokens & infra / yr','Incremental targeted offer budget / yr']
for i, lab in enumerate(runrefs):
    for j in range(5):
        col = get_column_letter(2+j)
        # scale run costs with ramp for offers & tokens; flat for platform & squad
        if "offer" in lab or "GenAI" in lab:
            ws[f"{col}{5+i}"] = f"={ref(lab)}*Benefits!{col}$4"
        else:
            ws[f"{col}{5+i}"] = f"={ref(lab)}"
put(ws, "A9", "Total costs", bold=True)
for j in range(5):
    col = get_column_letter(2+j)
    ws[f"{col}9"] = f"=SUM({col}4:{col}8)"; ws[f"{col}9"].font = BOLD; ws[f"{col}9"].border = THIN
for rr in range(4, 10):
    for c in "BCDEF": ws[f"{c}{rr}"].number_format = INR
ws.column_dimensions["A"].width = 34
for c in "BCDEF": ws.column_dimensions[c].width = 11

# ======================================================================
# 4. MODEL (NPV / IRR / ROI / Payback)
# ======================================================================
ws = sheet("Model")
put(ws, "A1", "Value Case (₹ Cr)", H1)
for j, y in enumerate(years):
    put(ws, f"{get_column_letter(2+j)}3", y, HDRF, None, HDR)
put(ws, "A3", "Line", HDRF, None, HDR)
put(ws, "A4", "Total benefits")
put(ws, "A5", "Total costs")
put(ws, "A6", "Net benefit", bold=True)
put(ws, "A7", "Cumulative net benefit")
put(ws, "A8", "Discounted net benefit")
for j in range(5):
    col = get_column_letter(2+j)
    ws[f"{col}4"] = f"=Benefits!{col}8"; ws[f"{col}4"].font = GREEN
    ws[f"{col}5"] = f"=Costs!{col}9"; ws[f"{col}5"].font = GREEN
    ws[f"{col}6"] = f"={col}4-{col}5"; ws[f"{col}6"].font = BOLD
    ws[f"{col}7"] = f"={'B7' if j==0 else get_column_letter(1+j)+'7+'}{'' if j==0 else ''}" if False else None
    ws[f"{col}8"] = f"={col}6/(1+{ref('Discount rate (WACC proxy)')})^{j+1}"
ws["B7"] = "=B6"
for j in range(1, 5):
    col, prev = get_column_letter(2+j), get_column_letter(1+j)
    ws[f"{col}7"] = f"={prev}7+{col}6"
for rr in range(4, 9):
    for c in "BCDEF": ws[f"{c}{rr}"].number_format = INR

put(ws, "A10", "Headline metrics", bold=True); ws["A10"].fill = PatternFill("solid", fgColor="E8EEF7")
put(ws, "A11", "NPV (5y, ₹ Cr)"); ws["B11"] = "=SUM(B8:F8)"; ws["B11"].number_format = INR; ws["B11"].font = BOLD
put(ws, "A12", "IRR (on net benefit stream)"); ws["B12"] = "=IFERROR(IRR(B6:F6),\"n/m\")"; ws["B12"].number_format = PCT
put(ws, "A13", "ROI (5y benefits / 5y costs)"); ws["B13"] = "=SUM(B4:F4)/SUM(B5:F5)"; ws["B13"].number_format = '0.0"x"'
put(ws, "A14", "Payback (months, linear within year)")
ws["B14"] = ('=IF(B7>0,12*B5/B4*0,0)+IF(B7>0,12*(B6-B7)/B6+12*B7/B6*0+12*(1-(B7/B6))*0,0)')
# simpler robust payback: first year cumulative >0, interpolate
ws["B14"] = ('=IF(B7>0, 12*(1-(B7/B6)),'
             ' IF(C7>0, 12+12*(1-(C7/C6)),'
             ' IF(D7>0, 24+12*(1-(D7/D6)),'
             ' IF(E7>0, 36+12*(1-(E7/E6)), "beyond Y5"))))')
ws["B14"].number_format = '0'
put(ws, "A15", "Benefit mix check: retention CM share of Y3 benefits")
ws["B15"] = "=Benefits!D5/Benefits!D8"; ws["B15"].number_format = PCT
ws.column_dimensions["A"].width = 40
for c in "BCDEF": ws.column_dimensions[c].width = 11

# ======================================================================
# 5. SENSITIVITY — NPV grid: retention lift (rows) x CM% (cols)
# ======================================================================
ws = sheet("Sensitivity")
put(ws, "A1", "NPV Sensitivity (₹ Cr) — retention lift (pp) vs contribution margin", H1)
lifts = [0.04, 0.06, 0.08, 0.10, 0.12, 0.14]
cms  = [0.14, 0.16, 0.18, 0.20]
put(ws, "A3", "lift \\ CM", HDRF, None, HDR)
for j, cm in enumerate(cms):
    c = ws.cell(row=3, column=2+j, value=cm); c.number_format = PCT; c.font = BLUE; c.fill = HDR; c.font = HDRF
    ws.cell(row=3, column=2+j).value = cm
    ws.cell(row=3, column=2+j).number_format = PCT
for i, lf in enumerate(lifts):
    c = ws.cell(row=4+i, column=1, value=lf); c.number_format = PCT; c.font = BLUE
    for j, cm in enumerate(cms):
        col = get_column_letter(2+j); rowx = 4+i
        # Rebuild NPV chain parametrically: B1 uses lift & CM from headers; B2,B3 unchanged;
        # costs unchanged. Sum over 5 years with ramps and discounting.
        parts = []
        for k, ycol in enumerate("BCDEF"):
            ramp = f"Benefits!{ycol}$4"
            b1 = (f"{ref('New customers acquired per year (mn)')}*1000000*$A{rowx}*"
                  f"({ref('Orders per active customer per month')}*12*{ref('Average order value (₹)')}*{col}$3)"
                  f"*{ramp}/10000000")
            b23 = f"(Benefits!{ycol}6+Benefits!{ycol}7)"
            cost = f"Costs!{ycol}9"
            parts.append(f"(({b1}+{b23}-{cost})/(1+{ref('Discount rate (WACC proxy)')})^{k+1})")
        ws[f"{col}{rowx}"] = "=" + "+".join(parts)
        ws[f"{col}{rowx}"].number_format = NUM
put(ws, "A11", "Read: base case is lift=10pp, CM=18%. Negative cells (if any) mark the walk-away frontier.",
    Font(name="Arial", italic=True, color="666666"))
ws.column_dimensions["A"].width = 12
for j in range(len(cms)): ws.column_dimensions[get_column_letter(2+j)].width = 11

# ======================================================================
# 6. RISK REGISTER
# ======================================================================
ws = sheet("Risk Register")
put(ws, "A1", "Risk Register (L, I on 1–5; Score = L x I; formulas)", H1)
hdrs = ["#","Risk","Category","L","I","Score","Mitigation","Owner"]
for j, h in enumerate(hdrs):
    put(ws, f"{get_column_letter(1+j)}3", h, HDRF, None, HDR)
risks = [
    ("Churn-lift assumption over-stated","Value",3,5,"Always-on 10% holdout; quarterly re-baseline; sensitivity floor at +4pp","CGO"),
    ("Promo reallocation triggers volume dip","Value",3,3,"Stage reallocation 5%→25%; watch order-frequency guardrail metric","CMO"),
    ("Model drift / data pipeline breaks","Tech",3,3,"PSI>0.2 alert; monthly retrain; feature-store SLAs","Head of DS"),
    ("DPDP consent limits personalization reach","Regulatory",3,4,"Consent-tier design; value prop for opt-in; Tier-1 fallback journeys","DPO"),
    ("GenAI hallucination in customer-facing copy","Tech/Brand",2,4,"Grounded generation; banned-topic filter; human review for concierge","CTO"),
    ("LLM cost escalation","Financial",2,3,"Per-use-case token budgets; auto-degrade to templates; small-model default","CFO"),
    ("Org resistance: CRM team bypasses matrix rules","Change",4,3,"Kotter plan (Doc 08 §4); CM-based incentives; co-design with CRM","CGO"),
    ("Competitor promo war resets baselines","Market",4,3,"Holdout isolates program effect from market noise","Strategy"),
    ("Talent gap: MLE/LLM engineers","Delivery",3,3,"Partner build-operate-transfer; hire 2 anchors first","CTO"),
]
for i, (risk, cat, L, I, mit, own) in enumerate(risks):
    rr = 4+i
    put(ws, f"A{rr}", i+1)
    put(ws, f"B{rr}", risk); put(ws, f"C{rr}", cat)
    put(ws, f"D{rr}", L, BLUE); put(ws, f"E{rr}", I, BLUE)
    ws[f"F{rr}"] = f"=D{rr}*E{rr}"; ws[f"F{rr}"].font = BOLD
    put(ws, f"G{rr}", mit); put(ws, f"H{rr}", own)
widths = [4,44,12,4,4,7,64,10]
for j, w in enumerate(widths): ws.column_dimensions[get_column_letter(1+j)].width = w

# ======================================================================
# 7. KPI FRAMEWORK
# ======================================================================
ws = sheet("KPI Framework")
put(ws, "A1", "KPI Tree — North Star: CM-positive Monthly Active Customers (CM+ MAC)", H1)
hdrs = ["Level","KPI","Baseline","Target (12m)","Cadence","Owner"]
for j, h in enumerate(hdrs):
    put(ws, f"{get_column_letter(1+j)}3", h, HDRF, None, HDR)
kpis = [
    ("North Star","CM-positive Monthly Active Customers","est. 0.9 mn","1.25 mn","Monthly","CGO"),
    ("L1 Outcome","90-day new-customer retention","38%","48%","Monthly cohort","CGO"),
    ("L1 Outcome","Quarterly churn, top-2 CLV deciles","18%","<=12%","Quarterly","CMO"),
    ("L1 Outcome","Retention-marketing ROI (incr. CM / promo)","0.7x",">=2.0x","Monthly, holdout-based","CFO"),
    ("L2 Driver","Order-2 conversion within personal median gap","~55%","70%","Weekly","CRM Head"),
    ("L2 Driver","Order frequency, retained base (per month)","3.2","4.0","Monthly","CMO"),
    ("L2 Driver","Nudge incremental CM per send (vs holdout)","n/a","positive & rising","Weekly","CRM Head"),
    ("L2 Driver","Blanket-coupon share of promo spend","~80%","<20%","Monthly","CFO"),
    ("L3 Health","Churn model AUC (rolling)","0.78",">=0.80 w/ event data","Monthly","Head of DS"),
    ("L3 Health","Feature drift (max PSI)","n/a","<0.2","Weekly","Head of DS"),
    ("L3 Health","GenAI cost per interaction by use case","Doc 07 table","within budget","Monthly","CTO"),
    ("L3 Health","Consent Tier-2 opt-in rate","n/a",">60% of actives","Monthly","DPO"),
    ("Guardrail","Order volume of reallocated segments","index 100",">= 92","Weekly","CMO"),
    ("Guardrail","Complaint rate after AI interventions","index 100","<= 100","Weekly","Support Head"),
]
for i, row in enumerate(kpis):
    for j, v in enumerate(row):
        put(ws, f"{get_column_letter(1+j)}{4+i}", v, BLUE if j in (2,3) else BLACK)
widths = [12,48,14,18,20,12]
for j, w in enumerate(widths): ws.column_dimensions[get_column_letter(1+j)].width = w

del wb["Sheet"]
out = "/home/claude/qcommerce-retention/financial_model/retainx_financial_model.xlsx"
wb.save(out)
print("saved", out)
