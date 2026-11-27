"""Live facts for the BiRAGAS Financial Projections vCO deck.

Every figure is read from the two source workbooks at build time. Nothing is
remembered: if a sheet, row or expected value is missing, the build aborts.
"""
import openpyxl

BASE = "/Users/mohamadammarayass/Desktop/Ayass _ Strategic Planning/BiRAGAS_Bill_Investor_11.25.2026_(Ca)"
MODEL = f"{BASE}/Old/BiRAGAS Financial Projections v3.xlsx"
NUMBERS = f"{BASE}/Sending_11.25.2026/BiRAGAS_Explained_for_Investors_Numbers.xlsx"

YEARS = ["2027", "2028", "2029", "2030", "2031"]


def _rows(sheet):
    out = {}
    for r in sheet.iter_rows(values_only=True):
        if r and isinstance(r[0], str):
            out[r[0].strip()] = list(r[1:])
    return out


def _pl(sheet):
    """Read a P&L sheet into {line item: [5 values]}, header row asserted."""
    rows = _rows(sheet)
    hdr = [str(v) for v in rows["Line item"][:5]]
    assert hdr == YEARS, (sheet.title, hdr)
    return {k: v[:5] for k, v in rows.items()}


m = openpyxl.load_workbook(MODEL, data_only=True)
n = openpyxl.load_workbook(NUMBERS, data_only=True)

PL = {"base": _pl(m["P&L Base"]), "bull": _pl(m["P&L Bull"]), "bear": _pl(m["P&L Bear"])}

# --- cross-check the model against the investor workbook, cell for cell -------
nb = _rows(n["01_Revenue_build"])
hdr = [str(v) for v in nb["Revenue stream, $M"][:5]]
assert hdr == YEARS, hdr
PAIRS = [
    ("Software subscriptions", "SaaS revenue"),
    ("Co-development with pharma", "Co-dev revenue"),
    ("Companion diagnostic royalties", "CDx royalty revenue"),
    ("Laboratory tests", "LDT diagnostic revenue"),
    ("Consumer and wellness", "Consumer Wellness revenue"),
    ("Total revenue", "Total revenue"),
    ("Gross profit", "Gross profit"),
    ("Operating profit (EBITDA)", "EBITDA"),
    ("Operating margin", "· EBITDA margin %"),
]
for a, b in PAIRS:
    # the investor workbook prints money to 2 dp; compare at the printed precision
    x = [round(float(v), 2) for v in nb[a][:5]]
    y = [round(float(v), 2) for v in PL["base"][b]]
    assert x == y, (a, x, y)

ns = _rows(n["02_Scenarios"])
for label, scen, line in [
    ("Best case revenue", "bull", "Total revenue"),
    ("Base case revenue", "base", "Total revenue"),
    ("Worst case revenue", "bear", "Total revenue"),
    ("Best case operating profit", "bull", "EBITDA"),
    ("Base case operating profit", "base", "EBITDA"),
    ("Worst case operating profit", "bear", "EBITDA"),
]:
    x = [round(float(v), 3) for v in ns[label][:5]]
    y = [round(float(v), 3) for v in PL[scen][line]]
    assert x == y, (label, x, y)

# --- derived -----------------------------------------------------------------
REV = {s: PL[s]["Total revenue"] for s in PL}
EBITDA = {s: PL[s]["EBITDA"] for s in PL}
GM = {s: PL[s]["· Gross margin %"] for s in PL}
EM = {s: PL[s]["· EBITDA margin %"] for s in PL}
GP = {s: PL[s]["Gross profit"] for s in PL}
OPEX = {s: [-v for v in PL[s]["Total operating expense"]] for s in PL}
COGS = {s: [-v for v in PL[s]["Cost of revenue (COGS)"]] for s in PL}
OPEX_PCT = {s: [OPEX[s][i] / REV[s][i] for i in range(5)] for s in PL}
COGS_PCT = {s: [COGS[s][i] / REV[s][i] for i in range(5)] for s in PL}

# first EBITDA-positive year, per scenario, read not assumed
FIRST_POS = {s: next(YEARS[i] for i in range(5) if EBITDA[s][i] > 0) for s in PL}

# the inflection year = first year the base case clears a 40% EBITDA margin
INFLECT_I = next(i for i in range(5) if EM["base"][i] >= 0.40)
INFLECT = YEARS[INFLECT_I]

# customer cohorts
cc = m["Customer Cohorts"]
COHORT = {}
scen = None
ASP = {}
for r in cc.iter_rows(values_only=True):
    if not r or not isinstance(r[0], str):
        continue
    k = r[0].strip()
    if k.startswith("—"):
        scen = {"— BASE CASE —": "base", "— BULL CASE —": "bull", "— BEAR CASE —": "bear"}[k]
        COHORT[scen] = {}
    elif scen and k == "SaaS revenue ($M)":
        got = [round(float(v), 3) for v in r[2:7]]
        want = [round(float(v), 3) for v in PL[scen]["SaaS revenue"]]
        assert got == want, (scen, got, want)
    elif scen:
        ASP[k] = float(r[1])
        COHORT[scen][k] = [int(v) for v in r[2:7]]

SEGMENTS = list(COHORT["base"])
TOTAL_CUST = {s: [sum(COHORT[s][g][i] for g in SEGMENTS) for i in range(5)] for s in COHORT}
# every segment's ASP x count must reconcile to the SaaS line
for s in COHORT:
    for i in range(5):
        got = sum(ASP[g] * COHORT[s][g][i] for g in SEGMENTS)
        assert abs(got - PL[s]["SaaS revenue"][i]) < 0.01, (s, i, got)

BIGP = "Big pharma"
BP_REV = {s: [ASP[BIGP] * COHORT[s][BIGP][i] for i in range(5)] for s in COHORT}
NON_BP_SAAS = {s: [PL[s]["SaaS revenue"][i] - BP_REV[s][i] for i in range(5)] for s in COHORT}
NON_BP_ALL = {s: [REV[s][i] - BP_REV[s][i] for i in range(5)] for s in COHORT}

# unit economics
ue = m["Unit Economics"]
UE = []
for r in ue.iter_rows(min_row=4, values_only=True):
    if r and isinstance(r[0], str) and r[0].strip() != "Segment":
        UE.append({"seg": r[0].strip(), "asp": r[1], "gm": r[2], "cac": r[3],
                   "payback": r[4], "churn": r[5], "ltv": r[6], "ratio": r[7]})
UE_SAAS = [u for u in UE if isinstance(u["ratio"], (int, float))]
MAX_PAYBACK = max(float(u["payback"]) for u in UE)

# sensitivity grid
se = m["Sensitivity"]
srows = list(se.iter_rows(values_only=True))
SENS_HDR = [c for c in srows[2][1:] if c]
SENS = {}
for r in srows[3:]:
    if r and isinstance(r[0], str) and r[0].strip().endswith("%"):
        SENS[r[0].strip()] = [float(v) for v in r[1:1 + len(SENS_HDR)]]
assert abs(SENS["100%"][SENS_HDR.index("100% pricing")] - REV["base"][4]) < 0.05

# markets
mk = m["Markets"]
MARKETS = []
for r in mk.iter_rows(min_row=4, values_only=True):
    if r and isinstance(r[0], str) and r[0].strip() != "Code":
        MARKETS.append({"code": r[0].strip(), "name": r[1], "cat": r[2],
                        "t25": r[3], "t30": r[4], "cagr": r[5], "src": r[6]})
SUB = [x for x in MARKETS if x["name"].strip().startswith("·")]
TOP = [x for x in MARKETS if not x["name"].strip().startswith("·")]
TAM30 = sum(x["t30"] for x in TOP)

ad = m["Addressable"]
ADDR = []
SOM_TOTAL = None
for r in ad.iter_rows(min_row=4, values_only=True):
    if not r:
        continue
    if isinstance(r[1], str) and r[1].startswith("TOTAL"):
        SOM_TOTAL = float(r[6])
    elif isinstance(r[0], str) and r[0].strip() != "Code":
        ADDR.append({"code": r[0].strip(), "name": r[1], "tam": r[2],
                     "share": r[3], "sam": r[4], "pen": r[5], "som": r[6]})
assert SOM_TOTAL is not None
assert abs(SOM_TOTAL - sum(x["som"] for x in ADDR)) < 0.5, SOM_TOTAL
SOM_TOP = sum(x["som"] for x in ADDR if not x["name"].strip().startswith("·"))
SAM_TOP = sum(x["sam"] for x in ADDR if not x["name"].strip().startswith("·"))
CAPTURE = REV["base"][4] / SOM_TOP

CDX_SHARE = {i: PL["base"]["CDx royalty revenue"][i] / REV["base"][i] for i in range(5)}

BY_CODE = {x["code"]: x for x in MARKETS}
AD_BY_CODE = {x["code"]: x for x in ADDR}

if __name__ == "__main__":
    print(f"model   {MODEL}")
    print(f"numbers {NUMBERS}  (cross-check passed on {len(PAIRS)} + 6 lines)")
    print(f"years   {YEARS}")
    for s in ("base", "bull", "bear"):
        print(f"{s:5s} rev {[round(v,2) for v in REV[s]]}")
        print(f"      ebi {[round(v,2) for v in EBITDA[s]]}  margin {[round(v*100,1) for v in EM[s]]}")
        print(f"      first EBITDA-positive {FIRST_POS[s]}  opex% {[round(v*100,1) for v in OPEX_PCT[s]]}")
    print(f"inflection (first >=40% base margin) {INFLECT}  EBITDA {EBITDA['base'][INFLECT_I]:.3f}")
    print(f"markets {len(MARKETS)} rows = {len(TOP)} top-level + {len(SUB)} oncology sub-markets")
    print(f"TAM 2030 top-level ${TAM30:.1f}B   SAM ${SAM_TOP:.2f}B   SOM ${SOM_TOP:.1f}M  (all rows ${SOM_TOTAL:.2f}M)")
    print(f"2031 base revenue is {CAPTURE*100:.1f}% of SOM")
    print(f"customers {TOTAL_CUST['base']}  segments {len(SEGMENTS)}")
    print(f"big pharma SaaS 2031 ${BP_REV['base'][4]:.1f}M; non-BP SaaS ${NON_BP_SAAS['base'][4]:.1f}M "
          f"= {NON_BP_SAAS['base'][4]/REV['base'][4]*100:.1f}% of revenue; "
          f"non-BP all ${NON_BP_ALL['base'][4]:.1f}M = {NON_BP_ALL['base'][4]/REV['base'][4]*100:.1f}%")
    print(f"CDx share by year {[round(CDX_SHARE[i]*100,2) for i in range(5)]}")
    print(f"COGS% base {[round(v*100,1) for v in COGS_PCT['base']]}")
    print(f"max payback {MAX_PAYBACK} months; unit-econ rows {len(UE)}")
    print(f"sensitivity hdr {SENS_HDR}")
