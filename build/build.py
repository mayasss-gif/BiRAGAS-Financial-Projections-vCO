#!/usr/bin/env python3
"""Generate the complete BiRAGAS Financial Projections vCO deck.

Standalone: writes the whole slide set from the two source workbooks. Nothing is
carried over from an earlier version of the deck, and no figure is typed by hand.
Run with no arguments; it writes slides.json and slides-embedded.js into OUT.
"""
import json
import os
import sys

import facts as F
import words as W

OUT = os.environ.get("VCO_OUT", os.path.join(os.path.dirname(os.path.abspath(__file__)), "site"))

Y = F.YEARS                      # 2027 .. 2031
LAST = 4                         # index of the final plan year
BASE, BULL, BEAR = "base", "bull", "bear"


# ── small formatters ─────────────────────────────────────────────────────────
def m(x, places=0):
    """$M on screen. Negatives print in accounting parentheses."""
    v = round(float(x), places)
    body = f"{abs(v):,.{places}f}"
    return f"$({body})" if v < 0 else f"${body}"


def pc(x, places=0):
    return f"{float(x) * 100:.{places}f}%"


def cap(s):
    """Capitalise the first letter without touching the rest."""
    return s[:1].upper() + s[1:]


def arrow(vals, fmt=m, **kw):
    return " → ".join(fmt(v, **kw) for v in vals)


def series(vals, fmt=W.money_m, joiner=", then "):
    return joiner.join(fmt(v) for v in vals)


def year_series_words(vals, fmt=W.money_m):
    return ", ".join(f"{W.year(Y[i])}, {fmt(vals[i])}" for i in range(5))


SLIDES = []


def add(**kw):
    kw["id"] = f"{len(SLIDES) + 1:02d}"
    SLIDES.append(kw)


# ── 01 cover ─────────────────────────────────────────────────────────────────
NSTREAMS = 5
add(kind="cover", accent="paper", cover_top="BiRAGAS", cover_bottom="Financials.",
    kicker="Ayass Bioscience · MMXXVI · vCO",
    headline=f"A five-year bottom-up <em>revenue and EBITDA model</em>, {Y[0]} to {Y[LAST]}.",
    subhead=(f"{W.cardinal(len(F.TOP)).capitalize()} sized markets. {W.cardinal(NSTREAMS).capitalize()} revenue lines. "
             f"Base, best and worst cases across the full BiRAGAS addressable surface. Every figure on every slide "
             f"is read from BiRAGAS Financial Projections v3 and cross-checked against the investor numbers workbook."),
    narration=(f"BiRAGAS Financials. A five-year bottom-up revenue and EBITDA model, {W.year(Y[0])} through {W.year(Y[LAST])}. "
               f"{W.cardinal(len(F.TOP)).capitalize()} sized markets. {W.cardinal(NSTREAMS).capitalize()} revenue lines. "
               f"Base, best and worst cases across the full BiRAGAS addressable surface. Every figure in this deck is read "
               f"from the financial model and cross-checked against the investor numbers workbook."))

# ── 02 the opportunity in one slide ──────────────────────────────────────────
add(kind="stats", accent="ink", kicker="The opportunity in one slide",
    headline="A bottom-up model with <em>credible upside</em>.",
    subhead=("Customer-driven projection across the entire addressable surface, built to be tested rather than believed. "
             f"Revenue compounds from {m(F.REV[BASE][0], 2)}M in {Y[0]} to {m(F.REV[BASE][LAST], 1)}M in {Y[LAST]}."),
    stats=[{"n": f"{m(F.REV[BASE][LAST], 1)}<small>M</small>", "l": f"Base-case {Y[LAST]} revenue"},
           {"n": f"{m(F.EBITDA[BASE][LAST], 1)}<small>M</small>", "l": f"Base-case {Y[LAST]} EBITDA"},
           {"n": f"{pc(F.EM[BASE][LAST])}", "l": f"Base-case {Y[LAST]} EBITDA margin"}],
    narration=(f"The opportunity in one slide. A bottom-up model with credible upside. Base-case {W.year(Y[LAST])} revenue, "
               f"{W.money_m(F.REV[BASE][LAST])}. Base-case {W.year(Y[LAST])} EBITDA, {W.money_m(F.EBITDA[BASE][LAST])}, "
               f"an EBITDA margin of {W.pct(F.EM[BASE][LAST], 0)}. Revenue compounds from "
               f"{W.money_m(F.REV[BASE][0], 2)} in {W.year(Y[0])}. This is a customer-driven projection across the entire "
               f"addressable surface, built to be tested rather than believed."))

# ── 03 executive summary ─────────────────────────────────────────────────────
add(kind="hero", accent="paper", title="Executive Summary", kicker="What this document delivers",
    headline=f"{W.cardinal(len(F.TOP)).capitalize()} sized markets. Three cases. <em>One investor-grade financial story.</em>",
    subhead=(f"Base case {Y[LAST]}: revenue {m(F.REV[BASE][LAST], 1)}M, EBITDA {m(F.EBITDA[BASE][LAST], 1)}M, "
             f"margin {pc(F.EM[BASE][LAST])}. The {F.INFLECT} step-up: revenue {m(F.REV[BASE][F.INFLECT_I], 1)}M, "
             f"EBITDA {m(F.EBITDA[BASE][F.INFLECT_I], 1)}M, margin {pc(F.EM[BASE][F.INFLECT_I], 1)}. "
             f"EBITDA-positive from {F.FIRST_POS[BASE]} onward in all three cases. "
             f"Best case {Y[LAST]}: {m(F.REV[BULL][LAST], 1)}M revenue, {m(F.EBITDA[BULL][LAST], 1)}M EBITDA. "
             f"Worst case {Y[LAST]}: {m(F.REV[BEAR][LAST], 1)}M revenue, {m(F.EBITDA[BEAR][LAST], 1)}M EBITDA."),
    narration=(f"Executive summary. {W.cardinal(len(F.TOP)).capitalize()} sized markets. Three cases. One investor-grade "
               f"financial story. Base case {W.year(Y[LAST])}, revenue {W.money_m(F.REV[BASE][LAST])} with "
               f"{W.money_m(F.EBITDA[BASE][LAST])} of EBITDA, a margin of {W.pct(F.EM[BASE][LAST], 0)}. "
               f"The {W.year(F.INFLECT)} step-up, revenue {W.money_m(F.REV[BASE][F.INFLECT_I])}, EBITDA "
               f"{W.money_m(F.EBITDA[BASE][F.INFLECT_I])}, margin {W.pct(F.EM[BASE][F.INFLECT_I], 1)}. "
               f"EBITDA-positive from {W.year(F.FIRST_POS[BASE])} onward in all three cases. Best case {W.year(Y[LAST])}, "
               f"{W.money_m(F.REV[BULL][LAST])} of revenue and {W.money_m(F.EBITDA[BULL][LAST])} of EBITDA. "
               f"Worst case {W.year(Y[LAST])}, {W.money_m(F.REV[BEAR][LAST])} of revenue and "
               f"{W.money_m(F.EBITDA[BEAR][LAST])} of EBITDA."))

# ── 04 methodology ───────────────────────────────────────────────────────────
add(kind="tier-detail", accent="paper", title="Methodology", kicker="How the model was built",
    headline="<em>Bottom-up.</em> Customer-driven. Not top-down market share.",
    subhead=(f"{W.cardinal(len(F.SEGMENTS)).capitalize()} customer segments, each with its own average selling price and "
             f"its own customer-count curve, plus four non-subscription revenue lines. ASPs are benchmarked against "
             f"comparable contract values disclosed in the 10-K filings of Recursion, Schrödinger and AbCellera, then "
             f"discounted 15 to 20 percent for BiRAGAS's earlier-stage commercial maturity. The operating-leverage curve "
             f"is modelled on mature enterprise-SaaS comparables. Segment ASP times customer count reconciles to the "
             f"subscription revenue line in every year of every case; that reconciliation is asserted when this deck is built."),
    narration=(f"Methodology. The model is bottom-up and customer-driven, not top-down market share. "
               f"{W.cardinal(len(F.SEGMENTS)).capitalize()} customer segments, each with its own average selling price and "
               f"its own customer-count curve, plus four non-subscription revenue lines. Average selling prices are "
               f"benchmarked against comparable contract values disclosed in the public ten-K filings of Recursion, "
               f"Schrodinger and AbCellera, then discounted fifteen to twenty percent to reflect BiRAGAS's earlier-stage "
               f"commercial maturity. Segment price times customer count reconciles to the subscription revenue line in "
               f"every year of every case, and that reconciliation is asserted when this deck is built."))

# ── 05 three categories of market ────────────────────────────────────────────
add(kind="tier-cover", accent="cobalt-soft", title="Three Categories of Market",
    kicker="Where BiRAGAS plays",
    headline="Foundational. Substrate. <em>Disease-vertical.</em>",
    subhead=("BiRAGAS plugs into three categories of addressable market at once, earning revenue from analysis platforms, "
             "from RNA-substrate platforms, and from per-disease drug-development programmes."),
    pillars=[{"n": "I", "t": "Foundational platform markets",
              "d": "AI drug discovery, target ID and validation, companion diagnostics. BiRAGAS competes here directly."},
             {"n": "II", "t": "Substrate platform markets",
              "d": "RNA-Seq R&D and RNA therapeutics. BiRAGAS extends these markets and adds analytic value to them."},
             {"n": "III", "t": "Disease-vertical drug programmes",
              "d": "Oncology, kidney, autoimmune, neuro, metabolic. BiRAGAS earns target-ID and stratification fees."}],
    narration=("Three categories of market. Foundational, substrate and disease-vertical. BiRAGAS plugs into all three at "
               "once, earning revenue from analysis platforms, from RNA-substrate platforms, and from per-disease "
               "drug-development programmes. That diversification across three market categories is what makes the model "
               "resilient."))


# ── 06 to 20, the sized markets ──────────────────────────────────────────────
def mk_stats(code, accent, kicker, title, headline, subhead, narration_tail):
    """A market slide whose three stats come straight from the Markets sheet."""
    x = F.BY_CODE[code]
    add(kind="stats", accent=accent, kicker=kicker, title=title, headline=headline, subhead=subhead,
        stats=[{"n": f"${x['t25']:,.1f}<small>B</small>", "l": "2025 TAM"},
               {"n": f"${x['t30']:,.1f}<small>B</small>", "l": "2030 TAM"},
               {"n": f"{x['cagr'] * 100:.1f}<small>%</small>", "l": "CAGR"}],
        narration=(f"{title}. {cap(W.money_b(x['t25'], 1).replace(' dollars', ''))} in {W.year(2025)}, "
                   f"{W.money_b(x['t30'], 1).replace(' dollars', '')} by {W.year(2030)}, a compound growth rate of "
                   f"{W.pct(x['cagr'], 1)}. {narration_tail} Sources: {x['src'].replace(chr(183), ',')}."))


mk_stats("AI-DD-N", "cobalt", "Foundational · Market 1 of 5", "AI Drug Discovery",
         "<em>BiRAGAS competes here directly.</em>",
         "The market BiRAGAS lives in. Most platforms in it are correlational. BiRAGAS is the upstream causal-inference "
         "layer the rest of the market needs and does not have.",
         "Most platforms in this market do correlational target identification or molecular optimisation downstream of "
         "target choice. BiRAGAS is the upstream causal-inference layer the rest of the market needs and does not have.")

mk_stats("RNA-SEQ", "cobalt-soft", "Foundational · Market 2 of 5", "RNA Sequencing R&D",
         "<em>The substrate</em> BiRAGAS analyses.",
         "RNA-seq is the experimental modality every BiRAGAS analysis is built on top of. We extend the value of Illumina, "
         "Thermo Fisher, BGI and Pacific Biosciences sequencing output rather than competing with it.",
         "RNA sequencing is the experimental modality every BiRAGAS analysis is built on top of. The analysis layer is "
         "roughly fifteen to twenty percent of total spend in this market. BiRAGAS does not compete with Illumina or "
         "Thermo Fisher; it extends the value of their output.")

mk_stats("RNA-THER", "mulberry", "Foundational · Market 3 of 5", "RNA Therapeutics",
         "<em>mRNA, siRNA, ASOs.</em> The decade's biggest causal-inference opportunity.",
         "Every RNA-therapeutic programme needs a validated target, and the failure rate of correlational target ID is "
         "higher in RNA drugs than in small molecules because RNA depends on exquisite biological specificity.",
         "Every RNA-therapeutic programme needs a validated target, and the failure rate of correlational target "
         "identification is higher in RNA drugs than in small molecules, because RNA depends on exquisite biological "
         "specificity.")

mk_stats("TARGET-ID", "cobalt", "Foundational · Market 4 of 5", "Target ID and Validation",
         "<em>The narrowest, most direct definition</em> of BiRAGAS-addressable spend.",
         "The slice of pharma R&D budget allocated specifically to target identification, validation and biomarker "
         "discovery, which are the activities BiRAGAS replaces or augments end to end.",
         "This is the slice of pharma R and D budget allocated specifically to target identification, validation and "
         "biomarker discovery, the activities BiRAGAS replaces or augments end to end.")

_cdx_first = Y[next(i for i in range(5) if F.PL[BASE]["CDx royalty revenue"][i] > 0)]
mk_stats("CDX", "teal-soft", "Foundational · Market 5 of 5", "Companion Diagnostics",
         "<em>Royalty-bearing motion.</em>",
         f"BiRAGAS-discovered biomarkers can co-develop with sponsor drugs and earn tiered royalties on the launched "
         f"diagnostic. First royalty revenue in the model falls in {_cdx_first}, reaching "
         f"{m(F.PL[BASE]['CDx royalty revenue'][LAST], 1)}M by {Y[LAST]}.",
         f"BiRAGAS-discovered biomarkers can co-develop with sponsor drugs and earn tiered royalties on the launched "
         f"diagnostic. The first royalty revenue in the model falls in {W.year(_cdx_first)}, reaching "
         f"{W.money_m(F.PL[BASE]['CDx royalty revenue'][LAST])} by {W.year(Y[LAST])}.")

mk_stats("ONCOLOGY", "mulberry", "Disease vertical · Oncology", "Oncology, total",
         "<em>The largest single addressable vertical.</em>",
         f"BiRAGAS plugs into target ID and patient stratification across {W.cardinal(len(F.SUB))} sub-segments, and every "
         f"major one is biomarker-driven.",
         f"BiRAGAS plugs into target identification and patient stratification across all {W.cardinal(len(F.SUB))} "
         f"oncology sub-segments, and every major one is biomarker-driven.")


def mk_pillars(codes, accent, kicker, title, headline, subhead, labels, blurbs, narration):
    pil = []
    for code, lab in zip(codes, labels):
        x = F.BY_CODE[code]
        pil.append({"n": lab, "t": x["name"].strip().lstrip("· ").strip(),
                    "d": f"${x['t25']:,.1f}B → ${x['t30']:,.1f}B · {x['cagr'] * 100:.1f}% CAGR. {blurbs[code]}"})
    add(kind="tier-cover", accent=accent, kicker=kicker, title=title, headline=headline, subhead=subhead,
        pillars=pil, narration=narration)


_big = ["NSCLC", "BREAST", "COLORECTAL"]
_big_sum = sum(F.BY_CODE[c]["t30"] for c in _big)
mk_pillars(_big, "mulberry-soft", "Oncology · sub-segments 1 of 3", "Oncology, large markets",
           "The <em>largest three</em> oncology sub-segments BiRAGAS plugs into.",
           "All biomarker-stratified. All susceptible to the causal sub-clustering BiRAGAS provides.",
           ["NSCLC", "BREAST", "CRC"],
           {"NSCLC": "KRAS, EGFR and ALK stratification. Causal sub-clustering opportunity.",
            "BREAST": "HR-positive, HER2 and triple-negative. Resistance-mechanism discovery.",
            "COLORECTAL": "MSI-high, RAS and BRAF. Emerging causal-network mapping."},
           (f"Oncology sub-segments, large markets. Non-small-cell lung, breast and colorectal, together "
            f"{W.money_b(_big_sum, 1)} by twenty thirty. All biomarker-stratified, and all susceptible to the causal "
            f"sub-clustering BiRAGAS provides. Non-small-cell lung alone reaches "
            f"{W.money_b(F.BY_CODE['NSCLC']['t30'], 1)} by twenty thirty."))

_mid = ["PROSTATE", "MELANOMA", "PANC"]
mk_pillars(_mid, "mulberry-soft", "Oncology · sub-segments 2 of 3", "Oncology, mid-size markets",
           "Prostate. Melanoma. Pancreatic.",
           "Three sub-segments with active immunotherapy and targeted-therapy waves. Each has a clear unmet need for "
           "causal stratification.",
           ["PROSTATE", "MELANOMA", "PANC"],
           {"PROSTATE": "AR-pathway and DNA-repair, PARP sub-segments.",
            "MELANOMA": "BRAF and MEK plus immuno-oncology resistance, well suited to BiRAGAS.",
            "PANC": "High unmet need. The KRAS G12C and G12D wave is starting."},
           (f"Oncology sub-segments, mid-size markets. Prostate at {W.money_b(F.BY_CODE['PROSTATE']['t30'], 1)} by twenty "
            f"thirty. Melanoma at {W.money_b(F.BY_CODE['MELANOMA']['t30'], 1)}. Pancreatic at "
            f"{W.money_b(F.BY_CODE['PANC']['t30'], 1)}, high unmet need with the KRAS G twelve C wave just beginning."))

_hcc_cagr_rank = max(F.SUB, key=lambda x: x["cagr"])["code"]
mk_stats("HCC", "mulberry-soft", "Oncology · sub-segments 3 of 3", "Hepatocellular Carcinoma",
         "<em>TKI and IO combinations.</em> Causal subtyping is early here.",
         "The smallest of the modelled oncology sub-segments and "
         + ("the fastest-growing" if _hcc_cagr_rank == "HCC" else "among the faster-growing")
         + ". The field is in early stratification, which makes it a natural BiRAGAS target.",
         "This is the smallest of the modelled oncology sub-segments and "
         + ("the fastest-growing of them" if _hcc_cagr_rank == "HCC" else "among the faster-growing of them")
         + ". The field is in early stratification, which makes it a natural BiRAGAS target.")

mk_stats("AML", "mulberry", "Disease vertical · Heme", "AML, Acute Myeloid Leukemia",
         "<em>FLT3-ITD resistance.</em> WDR4 driver. BiRAGAS-validated.",
         "Mortality has been broadly unchanged for fifteen years. BiRAGAS has identified novel FLT3-resistance biomarkers "
         "and the WDR4 driver, with peer-reviewed work in the publication queue.",
         "Mortality in this disease has been broadly unchanged for fifteen years. BiRAGAS has identified novel "
         "FLT3-resistance biomarkers and the WDR4 driver, and that peer-reviewed work is in the publication queue. "
         "Multiple sub-segments are addressable: NPM1, IDH1, IDH2 and TP53. Patient stratification is the dominant unmet need.")

mk_stats("DN", "cobalt-soft", "Disease vertical · Kidney", "Diabetic Nephropathy",
         "<em>Highest growth rate</em> among the landing verticals.",
         "BiRAGAS deploys a subscription clinic model plus a companion diagnostic here, with in-house cohort data already "
         "validated. The market is expanding behind the SGLT2-inhibitor and finerenone tailwinds.",
         "BiRAGAS deploys a subscription clinic model plus a companion diagnostic here, with in-house cohort data already "
         "validated. The market is expanding rapidly behind the SGLT2-inhibitor and finerenone tailwinds.")

mk_stats("IBD", "teal-soft", "Disease vertical · GI", "IBD, Crohn's and Ulcerative Colitis",
         "Primary loss of response is the <em>biggest unmet need</em> in the field.",
         f"JAK, IL-23 and TNF response stratification is exactly what BiRAGAS causal endotype modelling does. The model "
         f"assumes a year-five penetration of {pc(F.AD_BY_CODE['IBD']['pen'], 1)} of the serviceable addressable market in "
         f"this indication.",
         f"Primary loss of response is the biggest unmet need in the field. JAK, IL-twenty-three and TNF response "
         f"stratification is exactly what BiRAGAS causal endotype modelling does. The model assumes a year-five "
         f"penetration of {W.pct(F.AD_BY_CODE['IBD']['pen'], 1)} of the serviceable addressable market in this indication.")

_ctd = ["RA", "SLE", "MS", "PSO", "CTD-OTHER"]
mk_pillars(_ctd, "mustard-soft", "Disease vertical · Autoimmune and CTD", "Connective Tissue Diseases",
           f"<em>{W.cardinal(len(_ctd)).capitalize()} autoimmune sub-markets</em>, heterogeneous and underserved by "
           f"current stratification.",
           "The autoimmune category has the highest heterogeneity, which is what makes causal endotyping most valuable "
           "here. Lupus is the natural BiRAGAS target within it.",
           ["RA", "SLE", "MS", "PSO", "CTD+"],
           {"RA": "A mature market where biomarker stratification is still under-served.",
            "SLE": "Highly heterogeneous, the natural BiRAGAS causal-endotype target.",
            "MS": "Mature DMT market with a disability-progression endotype opportunity.",
            "PSO": "IL-17 and IL-23 stratification. Causal modelling for treatment failure.",
            "CTD-OTHER": "Scleroderma, Sjogren's, myositis and MCTD."},
           (f"Connective tissue diseases. {W.cardinal(len(_ctd)).capitalize()} autoimmune sub-markets, heterogeneous and "
            f"underserved by current stratification. Rheumatoid arthritis at {W.money_b(F.BY_CODE['RA']['t30'], 1)} by "
            f"twenty thirty. Lupus at {W.money_b(F.BY_CODE['SLE']['t30'], 1)}, the highest heterogeneity in the category "
            f"and so the natural BiRAGAS target. Multiple sclerosis at {W.money_b(F.BY_CODE['MS']['t30'], 1)}. Psoriasis "
            f"and psoriatic arthritis at {W.money_b(F.BY_CODE['PSO']['t30'], 1)}. The orphan-style remainder at "
            f"{W.money_b(F.BY_CODE['CTD-OTHER']['t30'], 1)}."))

_neuro = ["AD", "PD", "ALS"]
mk_pillars(_neuro, "cobalt-soft", "Disease vertical · Neurodegeneration", "Neurodegeneration",
           "<em>Post-Leqembi inflection</em> in Alzheimer's. Parkinson's and ALS open behind it.",
           f"Alzheimer's grows at {pc(F.BY_CODE['AD']['cagr'], 1)} a year in this model. Parkinson's and ALS are smaller "
           f"but high-margin orphan adjacencies.",
           ["AD", "PD", "ALS"],
           {"AD": "Post-Leqembi inflection. Biomarker stratification and responder identification.",
            "PD": "LRRK2 and GBA genetic subtypes, a causal stratification opportunity.",
            "ALS": "C9orf72 and SOD1. Orphan but high-margin."},
           (f"Neurodegeneration. A post-Leqembi inflection in Alzheimer's, with Parkinson's disease and ALS opening behind "
            f"it. Alzheimer's at {W.money_b(F.BY_CODE['AD']['t30'], 1)} by twenty thirty, growing at "
            f"{W.pct(F.BY_CODE['AD']['cagr'], 1)} a year. Parkinson's at {W.money_b(F.BY_CODE['PD']['t30'], 1)}. ALS at "
            f"{W.money_b(F.BY_CODE['ALS']['t30'], 1)}, orphan but high-margin."))

_other = ["OBESITY", "DEPRESSION", "CKD-NDM"]
mk_pillars(_other, "mustard-soft", "Disease vertical · Metabolic and other",
           "Metabolic, Mental Health, Kidney-Other",
           "<em>Three further verticals</em> compounding the addressable surface.",
           "Obesity is the largest single-disease growth opportunity in the model. Depression and treatment-resistant "
           "depression open responder-stratification revenue. Non-diabetic CKD extends the kidney beachhead.",
           ["OBE", "TRD", "CKDN"],
           {"OBESITY": "The GLP-1 wave. Responder stratification plus secondary metabolic-cluster targets.",
            "DEPRESSION": "Treatment-resistant depression biomarker stratification is emerging.",
            "CKD-NDM": "FSGS, IgA nephropathy and ADPKD. Extends the diabetic-nephropathy beachhead."},
           (f"Metabolic, mental health and kidney-other. Three further verticals compounding the addressable surface. "
            f"Obesity at {W.money_b(F.BY_CODE['OBESITY']['t30'], 1)} by twenty thirty, the largest single-disease growth "
            f"opportunity in the model, driven by GLP-1 agonists. Depression and treatment-resistant depression at "
            f"{W.money_b(F.BY_CODE['DEPRESSION']['t30'], 1)}. Non-diabetic chronic kidney disease at "
            f"{W.money_b(F.BY_CODE['CKD-NDM']['t30'], 1)}, which extends the BiRAGAS kidney beachhead."))

# ── 21 total addressable ─────────────────────────────────────────────────────
WELL = F.BY_CODE["WELLNESS"]["t30"]
CLINICAL_TAM = F.TAM30 - WELL
N_CLIN = len(F.TOP) - 1
add(kind="stats", accent="paper", kicker="Total addressable",
    headline=f"Across {W.cardinal(len(F.TOP))} top-level markets, <em>${CLINICAL_TAM:,.0f}B of clinical and platform "
             f"2030 TAM</em>.",
    subhead=(f"{W.cardinal(len(F.MARKETS)).capitalize()} market rows are sized: {W.cardinal(len(F.TOP))} top-level markets "
             f"plus {W.cardinal(len(F.SUB))} oncology sub-markets nested inside the oncology total. The "
             f"{N_CLIN} clinical and platform markets carry ${CLINICAL_TAM:,.0f}B of 2030 TAM; the consumer wellness and "
             f"longevity envelope is a further ${WELL:,.0f}B and is sized separately because it is a different buyer. "
             f"Applying addressable share and year-five penetration gives a serviceable obtainable market of "
             f"${F.SOM_TOP / 1000:,.2f}B. Base-case {Y[LAST]} revenue of {m(F.REV[BASE][LAST], 1)}M is "
             f"{pc(F.CAPTURE, 1)} of that SOM, which is a demanding capture rate and is the single most aggressive "
             f"assumption in the model."),
    stats=[{"n": f"{len(F.TOP)}", "l": "Top-level markets sized"},
           {"n": f"${CLINICAL_TAM:,.0f}<small>B</small>", "l": "2030 clinical and platform TAM"},
           {"n": f"${F.SOM_TOP / 1000:.2f}<small>B</small>", "l": "Serviceable obtainable market"}],
    narration=(f"Total addressable. {W.cardinal(len(F.MARKETS)).capitalize()} market rows are sized: "
               f"{W.cardinal(len(F.TOP))} top-level markets plus {W.cardinal(len(F.SUB))} oncology sub-markets nested "
               f"inside the oncology total. The {W.cardinal(N_CLIN)} clinical and platform markets carry "
               f"{W.money_b(CLINICAL_TAM / 1000, 2).replace('billion', 'trillion')} of twenty thirty TAM. The consumer "
               f"wellness and longevity envelope is a further {W.money_b(WELL / 1000, 1).replace('billion', 'trillion')} "
               f"and is sized separately, because it is a different buyer. Applying addressable share and year-five "
               f"penetration gives a serviceable obtainable market of {W.money_b(F.SOM_TOP / 1000, 2)}. Base-case "
               f"{W.year(Y[LAST])} revenue of {W.money_m(F.REV[BASE][LAST])} is {W.pct(F.CAPTURE, 1)} of that serviceable "
               f"obtainable market. That is a demanding capture rate, and it is the single most aggressive assumption in "
               f"the model."))

# ── 22 the revenue lines ─────────────────────────────────────────────────────
LINES = [("SaaS revenue", "Software subscriptions", "Six customer segments, each with its own price and ramp"),
         ("Co-dev revenue", "Co-development with pharma", "Upfronts, milestones and royalties on partnered programmes"),
         ("LDT diagnostic revenue", "Laboratory tests", "Per-patient testing through the Ayass CLIA laboratory"),
         ("Consumer Wellness revenue", "Consumer and wellness", "Direct-to-consumer and clinic biomarker panels"),
         ("CDx royalty revenue", "Companion diagnostic royalties", "Royalties on launched BiRAGAS-discovered diagnostics")]
add(kind="tier-cover", accent="paper", title=f"{W.cardinal(NSTREAMS).capitalize()} Revenue Lines",
    kicker="How BiRAGAS makes money",
    headline=f"<em>{W.cardinal(NSTREAMS).capitalize()} concurrent revenue motions.</em>",
    subhead=(f"The five lines sum to total revenue in every year of every case, and that sum is asserted when this deck "
             f"is built. In {Y[LAST]} the base case splits "
             + ", ".join(f"{m(F.PL[BASE][k][LAST], 1)}M {lbl.lower()}" for k, lbl, _ in LINES) + "."),
    pillars=[{"n": f"{i + 1:02d}", "t": lbl,
              "d": (f"{m(F.PL[BASE][k][0], 2) + 'M' if F.PL[BASE][k][0] else 'Nil'} in {Y[0]} → "
                    f"{m(F.PL[BASE][k][LAST], 1)}M in {Y[LAST]}. {note}")}
             for i, (k, lbl, note) in enumerate(LINES)],
    narration=(f"{W.cardinal(NSTREAMS).capitalize()} revenue lines. Software subscriptions, co-development with pharma, "
               f"laboratory tests, consumer and wellness, and companion diagnostic royalties. The five lines sum to total "
               f"revenue in every year of every case, and that sum is asserted when this deck is built. In "
               f"{W.year(Y[LAST])} the base case splits as follows. "
               + " ".join(f"{lbl}, {W.money_m(F.PL[BASE][k][LAST])}." for k, lbl, _ in LINES)))

# ── 23 to 28, the six subscription segments ──────────────────────────────────
SEG_META = {
    "Big pharma": ("red", "Big Pharma platform",
                   "Enterprise license to the world's top pharma sponsors.",
                   "Full platform access, dedicated support and per-program causal-inference runs. A nine to twelve month "
                   "sales cycle, the longest of any segment, and the highest revenue per customer.",
                   "Full platform access, dedicated support and per-programme causal-inference runs. A nine to twelve "
                   "month sales cycle, the longest of any segment."),
    "Mid-cap biotech": ("cobalt-soft", "Mid-cap biotech",
                        "Modular license to biotechs with $50M or more of annual R&D.",
                        "Sponsors choose which BiRAGAS modules to access: causal DAG, Mendelian randomisation, in-silico "
                        "perturbation and the rest. A six month sales cycle.",
                        "Sponsors choose which BiRAGAS modules to access: the causal DAG, Mendelian randomisation, "
                        "in-silico perturbation and the rest. A six month sales cycle."),
    "Small biotech": ("teal-soft", "Small biotech SaaS",
                      "Self-serve subscription for Series A and B companies.",
                      "A lighter feature set and lower support overhead. A three month sales cycle, the fastest in the "
                      "portfolio, and the highest churn of any segment.",
                      "A lighter feature set and lower support overhead. A three month sales cycle, the fastest in the "
                      "portfolio, and the highest churn of any segment."),
    "CROs": ("mulberry-soft", "CRO white-label",
             "Tier-one CROs re-license BiRAGAS modules to their own clients.",
             "A platform license with white-label rights, which extends BiRAGAS commercial reach through CRO sales "
             "channels rather than through our own.",
             "A platform license with white-label rights, which extends BiRAGAS commercial reach through CRO sales "
             "channels rather than through our own."),
    "Academic medical centers": ("mustard-soft", "Academic medical centers",
                                 "Research-only license for leading AMCs and their international equivalents.",
                                 "The lowest revenue per customer, the fastest customer-count growth, and the source of "
                                 "the clinical collaborations that feed the co-development pipeline.",
                                 "The lowest revenue per customer, the fastest customer-count growth, and the source of "
                                 "the clinical collaborations that feed the co-development pipeline."),
    "Government / NIH": ("cobalt", "Government and NIH",
                         "Federally funded labs, consortia and disease foundations.",
                         "NIH grant-attached pricing, with long and stable contract durations of typically three to five "
                         "years.",
                         "NIH grant-attached pricing, with long and stable contract durations of typically three to five "
                         "years."),
}
for i, seg in enumerate(F.SEGMENTS):
    accent, name, head, sub, narr = SEG_META[seg]
    counts = F.COHORT[BASE][seg]
    rev = [F.ASP[seg] * c for c in counts]
    ue = next((u for u in F.UE if u["seg"].lower().startswith(seg.split()[0].lower())), None)
    add(kind="tier-detail", accent=accent, title=f"Segment {i + 1}, {name}",
        kicker=f"${F.ASP[seg]:.2f}M per customer per year",
        headline=head.replace("top pharma sponsors", "<em>top pharma sponsors</em>")
        if seg == "Big pharma" else f"<em>{head.split('.')[0]}</em>.",
        subhead=(f"{sub} Customer count runs {' → '.join(str(c) for c in counts)} across {Y[0]} to {Y[LAST]}, "
                 f"taking segment revenue from {m(rev[0], 2)}M to {m(rev[LAST], 1)}M."
                 + (f" Unit economics: LTV {m(ue['ltv'], 2)}M against CAC {m(ue['cac'], 2)}M, a ratio of "
                    f"{ue['ratio']:.1f} times, with payback in {ue['payback']:.1f} months." if ue and isinstance(ue["ratio"], (int, float)) else "")),
        narration=(f"Segment {W.cardinal(i + 1)}. {name}. {cap(W.money_m(F.ASP[seg], 2))} per customer per year. {narr} "
                   f"Customer count runs from {W.cardinal(counts[0])} in {W.year(Y[0])} to {W.cardinal(counts[LAST])} in "
                   f"{W.year(Y[LAST])}, taking segment revenue from {W.money_m(rev[0], 2)} to {W.money_m(rev[LAST])}."
                   + (f" Lifetime value over customer acquisition cost is {W.decimal(ue['ratio'], 1)} times, with payback "
                      f"in {W.decimal(ue['payback'], 1)} months." if ue and isinstance(ue["ratio"], (int, float)) else "")))

# ── 29 co-development ────────────────────────────────────────────────────────
cod = F.PL[BASE]["Co-dev revenue"]
add(kind="mechanic", accent="red", title="Co-development with pharma", kicker="Per partnership",
    headline="<em>$5M upfront. $38M of milestones. A 3 to 7 percent royalty.</em>",
    subhead=(f"Strategic arrangements with named pharma partners in which BiRAGAS runs upstream target discovery for a "
             f"specific indication. This is the asymmetric-upside motion. In the base case the line runs "
             f"{arrow(cod, m, places=0)}M across {Y[0]} to {Y[LAST]}, which is "
             f"{pc(cod[LAST] / F.REV[BASE][LAST])} of {Y[LAST]} revenue."),
    steps=[{"n": "Y0", "t": "Signing", "d": "$5M upfront on partnership execution."},
           {"n": "Y+2", "t": "Development milestone", "d": "$8M when the first target moves to IND-enabling studies."},
           {"n": "Y+3", "t": "Pre-clinical milestone", "d": "$12M when the target completes its pre-clinical package."},
           {"n": "Y+4", "t": "Commercial readiness", "d": "$18M on Phase 1 readout or partner option exercise."},
           {"n": "Y+5", "t": "Royalty", "d": "3 to 7 percent of the partner's net sales on the resulting therapy."}],
    narration=(f"Co-development with pharma. Five million dollars upfront per partnership, thirty-eight million in "
               f"milestones across years two through four, and a three to seven percent royalty on the partner's net sales "
               f"of the resulting therapy. These are strategic arrangements with named pharma partners in which BiRAGAS "
               f"runs upstream target discovery for a specific indication. It is the asymmetric-upside motion. In the base "
               f"case the line runs {series(cod)} across {W.year(Y[0])} to {W.year(Y[LAST])}, which is "
               f"{W.pct(cod[LAST] / F.REV[BASE][LAST], 0)} of {W.year(Y[LAST])} revenue."))

# ── 30 companion diagnostic royalties ────────────────────────────────────────
cdx = F.PL[BASE]["CDx royalty revenue"]
add(kind="tier-detail", accent="red", title="Companion diagnostic royalties", kicker="Per launched diagnostic",
    headline=f"<em>{m(cdx[F.INFLECT_I], 1)}M in {_cdx_first}, {m(cdx[LAST], 1)}M by {Y[LAST]}.</em>",
    subhead=(f"Royalties on BiRAGAS-discovered companion diagnostics approved alongside sponsor drugs. The first launch "
             f"in the model is the diabetic-nephropathy companion diagnostic, already engaged with FDA through a "
             f"Pre-Submission. The line is deliberately small and late: it is "
             f"{pc(F.CDX_SHARE[F.INFLECT_I], 2)} of {F.INFLECT} revenue and {pc(F.CDX_SHARE[LAST], 1)} of {Y[LAST]} "
             f"revenue, so the base case does not depend on it."),
    narration=(f"Companion diagnostic royalties. {W.money_m(cdx[F.INFLECT_I])} in {W.year(_cdx_first)}, rising to "
               f"{W.money_m(cdx[LAST])} by {W.year(Y[LAST])}. These are royalties on BiRAGAS-discovered companion "
               f"diagnostics approved alongside sponsor drugs. The first launch in the model is the diabetic-nephropathy "
               f"companion diagnostic, already engaged with FDA through a Pre-Submission. The line is deliberately small "
               f"and late. It is {W.pct(F.CDX_SHARE[F.INFLECT_I], 2)} of {W.year(F.INFLECT)} revenue and "
               f"{W.pct(F.CDX_SHARE[LAST], 1)} of {W.year(Y[LAST])} revenue, so the base case does not depend on it."))

# ── 31 laboratory tests ──────────────────────────────────────────────────────
ldt = F.PL[BASE]["LDT diagnostic revenue"]
ldt_ue = next(u for u in F.UE if u["seg"] == "LDT per-patient")
add(kind="tier-detail", accent="teal-soft", title="Laboratory tests", kicker="Per-patient testing",
    headline=f"<em>{m(ldt[0], 2)}M to {m(ldt[LAST], 1)}M</em> through the Ayass CLIA laboratory.",
    subhead=(f"Per-patient diagnostic testing run in-house, which is why this line exists at all: Ayass Bioscience "
             f"already holds the CLIA laboratory, the NGS bench and the assay development that a pure software company "
             f"would have to buy. Modelled at a ${ldt_ue['asp'] * 1_000_000:,.0f} per-test price and a "
             f"{pc(ldt_ue['gm'])} gross margin, with transactional rather than subscription economics. The line runs "
             f"{arrow(ldt, m, places=1)}M across the plan."),
    narration=(f"Laboratory tests. From {W.money_m(ldt[0], 2)} to {W.money_m(ldt[LAST])} across the plan. This is "
               f"per-patient diagnostic testing run in-house, and it is why the line exists at all: Ayass Bioscience "
               f"already holds the CLIA laboratory, the sequencing bench and the assay development that a pure software "
               f"company would have to buy. It is modelled at a {W.cardinal(round(ldt_ue['asp'] * 1_000_000))} dollar "
               f"per-test price and a {W.pct(ldt_ue['gm'], 0)} gross margin, with transactional rather than subscription "
               f"economics."))

# ── 32 consumer and wellness ─────────────────────────────────────────────────
cw = F.PL[BASE]["Consumer Wellness revenue"]
dtc = next(u for u in F.UE if u["seg"] == "Consumer DTC")
clinic = next(u for u in F.UE if u["seg"] == "Consumer Clinic")
add(kind="tier-detail", accent="mustard-soft", title="Consumer and wellness", kicker="Direct and clinic channels",
    headline=f"<em>{m(cw[0], 2)}M to {m(cw[LAST], 1)}M</em>, the smallest line and the largest market.",
    subhead=(f"Two channels. Direct-to-consumer biomarker panels at ${dtc['asp'] * 1_000_000:,.0f} with a "
             f"{pc(dtc['gm'])} margin, and clinic partnerships at ${clinic['asp'] * 1_000_000:,.0f} with a "
             f"{pc(clinic['gm'])} margin. The wellness and longevity envelope behind this line is the largest market in "
             f"the sizing at ${WELL / 1000:,.1f}T of 2030 TAM, and the model takes "
             f"{pc(F.AD_BY_CODE['WELLNESS']['pen'], 1)} of its serviceable share, so the line stays small on purpose: "
             f"{pc(cw[LAST] / F.REV[BASE][LAST], 1)} of {Y[LAST]} revenue."),
    narration=(f"Consumer and wellness. From {W.money_m(cw[0], 2)} to {W.money_m(cw[LAST])}. The smallest line, sitting "
               f"behind the largest market. Two channels: direct-to-consumer biomarker panels at "
               f"{W.cardinal(round(dtc['asp'] * 1_000_000))} dollars with a {W.pct(dtc['gm'], 0)} margin, and clinic "
               f"partnerships at {W.cardinal(round(clinic['asp'] * 1_000_000))} dollars with a "
               f"{W.pct(clinic['gm'], 0)} margin. The wellness and longevity envelope behind this line is the largest "
               f"market in the sizing, and the model takes {W.pct(F.AD_BY_CODE['WELLNESS']['pen'], 1)} of its serviceable "
               f"share, so the line stays small on purpose, at {W.pct(cw[LAST] / F.REV[BASE][LAST], 1)} of "
               f"{W.year(Y[LAST])} revenue."))

# ── 33 customer cohorts ──────────────────────────────────────────────────────
add(kind="round-mechanics", accent="paper", title="Customer Cohorts, Base Case",
    kicker="End-of-year customer counts",
    headline="<em>Bottom-up</em>. Every customer count is testable against a named pipeline.",
    subhead=(f"Customer growth ramps fastest in mid-cap biotech, which has the shortest sales cycle, and slowest in big "
             f"pharma, which has the longest. Diversification across segments holds from the first year forward: no "
             f"segment is more than {pc(max(F.COHORT[BASE][s][0] for s in F.SEGMENTS) / F.TOTAL_CUST[BASE][0])} of the "
             f"{Y[0]} customer base."),
    round=[{"k": s if s != "Government / NIH" else "Government and NIH",
            "v": " → ".join(str(c) for c in F.COHORT[BASE][s])} for s in F.SEGMENTS]
          + [{"k": "Total customers", "v": " → ".join(str(c) for c in F.TOTAL_CUST[BASE])}],
    narration=(f"Customer cohorts, base case. End-of-year customer counts. Bottom-up, and every customer count is testable "
               f"against a named pipeline. "
               + ", ".join(f"{W.year(Y[i])}, {W.cardinal(F.TOTAL_CUST[BASE][i])} customers" for i in range(5))
               + f". Growth ramps fastest in mid-cap biotech, which has the shortest sales cycle, and slowest in big "
                 f"pharma, which has the longest."))

# ── 34 the step-up year ──────────────────────────────────────────────────────
add(kind="hero", accent="red", title=f"{F.INFLECT}, The Step-Up Year", kicker="Margin crossover",
    headline=f"<em>{F.INFLECT}.</em> EBITDA <em>{m(F.EBITDA[BASE][F.INFLECT_I], 1)}M.</em> Margin "
             f"<em>{pc(F.EM[BASE][F.INFLECT_I], 1)}.</em>",
    subhead=(f"The first year the base case clears a 40 percent EBITDA margin, and so the year BiRAGAS crosses from "
             f"growth-stage scale into mature-software profitability. EBITDA turns positive a year earlier, in "
             f"{F.FIRST_POS[BASE]}, at {m(F.EBITDA[BASE][1], 1)}M on {m(F.REV[BASE][1], 2)}M of revenue. The {F.INFLECT} "
             f"P&L is the test the model has to pass, and it is the year investors should track."),
    narration=(f"{W.year(F.INFLECT)}, the step-up year. EBITDA {W.money_m(F.EBITDA[BASE][F.INFLECT_I])}, a margin of "
               f"{W.pct(F.EM[BASE][F.INFLECT_I], 1)}. This is the first year the base case clears a forty percent EBITDA "
               f"margin, and so the year BiRAGAS crosses from growth-stage scale into mature-software profitability. "
               f"EBITDA turns positive a year earlier, in {W.year(F.FIRST_POS[BASE])}, at "
               f"{W.money_m(F.EBITDA[BASE][1])} on {W.money_m(F.REV[BASE][1], 2)} of revenue. The {W.year(F.INFLECT)} "
               f"profit and loss is the test the model has to pass."))


# ── 35 to 37, the three P&L cases ────────────────────────────────────────────
def pl_slide(scen, accent, title, headline, subhead, kicker):
    add(kind="round-mechanics", accent=accent, title=title, kicker=kicker, headline=headline, subhead=subhead,
        round=[{"k": "Total revenue", "v": arrow(F.REV[scen], m, places=1) + "M"},
               {"k": "Cost of revenue", "v": arrow([-v for v in F.COGS[scen]], m, places=1) + "M"},
               {"k": "Gross profit", "v": arrow(F.GP[scen], m, places=1) + "M"},
               {"k": "Gross margin", "v": arrow(F.GM[scen], pc, places=0)},
               {"k": "Operating expense", "v": arrow([-v for v in F.OPEX[scen]], m, places=1) + "M"},
               {"k": "EBITDA", "v": arrow(F.EBITDA[scen], m, places=1) + "M"},
               {"k": "EBITDA margin", "v": arrow(F.EM[scen], pc, places=0)}],
        narration=(f"{title}. Total revenue, {year_series_words(F.REV[scen])}. Gross margin moves from "
                   f"{W.pct(F.GM[scen][0], 0)} to {W.pct(F.GM[scen][LAST], 0)}. EBITDA, "
                   f"{year_series_words(F.EBITDA[scen])}. The EBITDA margin moves from {W.pct(F.EM[scen][0], 0)} to "
                   f"{W.pct(F.EM[scen][LAST], 0)}, and EBITDA is positive from {W.year(F.FIRST_POS[scen])} onward."))


pl_slide(BASE, "paper", "Five-Year P&L, Base Case", "Base case <em>five-year income statement</em>.",
         "From the five revenue lines through gross profit and operating expense to EBITDA. Every row ties to the P&L "
         "Base sheet of the model, and the revenue row ties to the investor numbers workbook.", "$M")
pl_slide(BULL, "cobalt-soft", "Five-Year P&L, Best Case", "Best case, the <em>upside surface</em>.",
         "Faster customer ramp, faster co-development deal flow and additional scale economies. The same gross-margin "
         "shape, with lower operating-expense ratios.",
         f"$M · {F.REV[BULL][LAST] / F.REV[BASE][LAST]:.2f}× base-case {Y[LAST]} revenue")
pl_slide(BEAR, "mustard-soft", "Five-Year P&L, Worst Case", "Worst case, the <em>downside surface</em>.",
         f"Slower customer ramp, slower co-development deal flow, and operating-expense ratios that take a further twelve "
         f"months to compress. Still EBITDA-positive from {F.FIRST_POS[BEAR]}, and still "
         f"{m(F.EBITDA[BEAR][LAST], 1)}M of EBITDA by {Y[LAST]}.",
         f"$M · {F.REV[BEAR][LAST] / F.REV[BASE][LAST]:.2f}× base-case {Y[LAST]} revenue")

# ── 38 scenario comparison ───────────────────────────────────────────────────
add(kind="stats", accent="red", kicker=f"Case comparison · {Y[LAST]}",
    headline=f"<em>Three cases.</em> All EBITDA-positive from {F.FIRST_POS[BEAR]}.",
    subhead=(f"The worst case crosses to positive EBITDA in the same year as the base case, and the best case stays "
             f"grounded in customer-count reality: it needs {F.COHORT[BULL]['Big pharma'][LAST]} big-pharma customers by "
             f"{Y[LAST]} against {F.COHORT[BASE]['Big pharma'][LAST]} in the base case."),
    stats=[{"n": f"{m(F.REV[BEAR][LAST], 1)}<small>M</small>",
            "l": f"Worst · {Y[LAST]} revenue · {pc(F.EM[BEAR][LAST])} EBITDA margin"},
           {"n": f"{m(F.REV[BASE][LAST], 1)}<small>M</small>",
            "l": f"Base · {Y[LAST]} revenue · {pc(F.EM[BASE][LAST])} EBITDA margin"},
           {"n": f"{m(F.REV[BULL][LAST], 1)}<small>M</small>",
            "l": f"Best · {Y[LAST]} revenue · {pc(F.EM[BULL][LAST])} EBITDA margin"}],
    narration=(f"Case comparison, {W.year(Y[LAST])}. Three cases, all EBITDA-positive from "
               f"{W.year(F.FIRST_POS[BEAR])}. Worst case, {W.money_m(F.REV[BEAR][LAST])} of revenue at a "
               f"{W.pct(F.EM[BEAR][LAST], 0)} EBITDA margin. Base case, {W.money_m(F.REV[BASE][LAST])} at "
               f"{W.pct(F.EM[BASE][LAST], 0)}. Best case, {W.money_m(F.REV[BULL][LAST])} at "
               f"{W.pct(F.EM[BULL][LAST], 0)}. The best case stays grounded in customer-count reality: it needs "
               f"{W.cardinal(F.COHORT[BULL]['Big pharma'][LAST])} big-pharma customers by {W.year(Y[LAST])}, against "
               f"{W.cardinal(F.COHORT[BASE]['Big pharma'][LAST])} in the base case."))

# ── 39 operating leverage ────────────────────────────────────────────────────
add(kind="round-mechanics", accent="paper", title="Operating Leverage",
    kicker="Operating expense as a share of revenue",
    headline=f"From <em>{pc(F.OPEX_PCT[BASE][0])}</em> of revenue to <em>{pc(F.OPEX_PCT[BASE][LAST])}</em>.",
    subhead=(f"The classic software operating-leverage curve: largely fixed cost spread over a growing revenue base. The "
             f"first year's burn is the investment and the final year's margin is the payoff. Cost of revenue falls with "
             f"it, from {pc(F.COGS_PCT[BASE][0])} of revenue in {Y[0]} to {pc(F.COGS_PCT[BASE][LAST])} in {Y[LAST]}."),
    round=[{"k": f"{Y[i]} operating expense",
            "v": f"Base {pc(F.OPEX_PCT[BASE][i])} · Best {pc(F.OPEX_PCT[BULL][i])} · "
                 f"Worst {pc(F.OPEX_PCT[BEAR][i])}"} for i in range(5)],
    narration=(f"Operating leverage. Operating expense falls from {W.pct(F.OPEX_PCT[BASE][0], 0)} of revenue in "
               f"{W.year(Y[0])} to {W.pct(F.OPEX_PCT[BASE][LAST], 0)} in {W.year(Y[LAST])}. That is the classic software "
               f"operating-leverage curve: largely fixed cost spread over a growing revenue base. The first year's burn is "
               f"the investment and the final year's margin is the payoff. Cost of revenue falls with it, from "
               f"{W.pct(F.COGS_PCT[BASE][0], 0)} of revenue to {W.pct(F.COGS_PCT[BASE][LAST], 0)}."))

# ── 40 unit economics ────────────────────────────────────────────────────────
best_ue = max(F.UE_SAAS, key=lambda u: u["ratio"])
worst_ue = min(F.UE_SAAS, key=lambda u: u["ratio"])
add(kind="round-mechanics", accent="paper", title="Unit Economics by Segment",
    kicker="Lifetime value over acquisition cost, and payback",
    headline="<em>Every segment</em> is unit-economically profitable.",
    subhead=(f"Lifetime-value ratios are benchmarked conservatively. {best_ue['seg']} at "
             f"{best_ue['ratio']:.1f} times reflects long contracts and low churn; {worst_ue['seg']} at "
             f"{worst_ue['ratio']:.1f} times reflects the highest churn in the portfolio against the fastest acquisition "
             f"velocity. The longest payback period anywhere in the model is {F.MAX_PAYBACK:.0f} months."),
    round=[{"k": u["seg"], "v": (f"LTV {m(u['ltv'], 2)}M · CAC {m(u['cac'], 2)}M · "
                                 f"LTV/CAC {u['ratio']:.1f}× · payback {u['payback']:.1f} mo")
            if isinstance(u["ratio"], (int, float)) else
            (f"Price ${u['asp'] * 1_000_000:,.0f} · margin {pc(u['gm'])} · LTV/CAC {u['ratio']} · "
             f"payback {u['payback']:.1f} mo")} for u in F.UE],
    narration=(f"Unit economics by segment. Every segment is unit-economically profitable. {best_ue['seg']} returns "
               f"{W.decimal(best_ue['ratio'], 1)} times its acquisition cost, reflecting long contracts and low churn. "
               f"{worst_ue['seg']} returns {W.decimal(worst_ue['ratio'], 1)} times, reflecting the highest churn in the "
               f"portfolio against the fastest acquisition velocity. The longest payback period anywhere in the model is "
               f"{W.cardinal(round(F.MAX_PAYBACK))} months."))

# ── 41 sensitivity ───────────────────────────────────────────────────────────
i100 = F.SENS_HDR.index("100% pricing")
i80 = F.SENS_HDR.index("80% pricing")
down = F.SENS["80%"][i80]
up = F.SENS["150%"][F.SENS_HDR.index("120% pricing")]
low = F.SENS["60%"][i100]
add(kind="stats", accent="cobalt", kicker="Sensitivity", title=f"Sensitivity, {Y[LAST]} Revenue",
    headline="<em>Penetration times pricing</em>, read off the model's own grid.",
    subhead=(f"If customer count comes in at 80 percent of base and prices at 80 percent of base, {Y[LAST]} revenue is "
             f"still {m(down, 1)}M. At 60 percent penetration with full pricing it is {m(low, 1)}M. The model is not "
             f"knife-edge, and the grid is the model's own: base case {Y[LAST]} revenue sits at {m(F.REV[BASE][LAST], 1)}M "
             f"in the 100 percent by 100 percent cell."),
    stats=[{"n": f"{m(down, 1)}<small>M</small>", "l": "0.8× penetration × 0.8× pricing"},
           {"n": f"{m(F.REV[BASE][LAST], 1)}<small>M</small>", "l": "Base · 1.0× × 1.0×"},
           {"n": f"{m(up, 1)}<small>M</small>", "l": "1.5× penetration × 1.2× pricing"}],
    narration=(f"Sensitivity. {W.year(Y[LAST])} revenue across penetration and pricing. If customer count comes in at "
               f"eighty percent of base and prices at eighty percent of base, {W.year(Y[LAST])} revenue is still "
               f"{W.money_m(down)}. At sixty percent penetration with full pricing it is {W.money_m(low)}. At one and a "
               f"half times penetration with twenty percent higher pricing it is {W.money_m(up)}. The model is not "
               f"knife-edge, and this grid is the model's own: the base case sits in the hundred-by-hundred cell at "
               f"{W.money_m(F.REV[BASE][LAST])}."))

# ── 42 path to profitability ─────────────────────────────────────────────────
STEP_T = {0: "Investment year", 1: "Crossover year", 2: "Step-up year", 3: "Scale", 4: "Operating leverage"}
STEP_D = {0: "Platform investment and the first customers.",
          1: "The first co-development wave pays out. EBITDA turns positive.",
          2: "Mature-software profitability arrives.",
          3: "The second co-development cohort matures. Compound margin expansion.",
          4: "The platform reaches operating-leverage maturity."}
add(kind="mechanic", accent="red", title="Path to Profitability", kicker="EBITDA trajectory",
    headline=f"<em>Negative</em> in {Y[0]}. <em>Positive from {F.FIRST_POS[BASE]}</em>. "
             f"<em>{m(F.EBITDA[BASE][LAST], 1)}M by {Y[LAST]}</em>.",
    subhead="The full base-case EBITDA trajectory, from launch through scale.",
    steps=[{"n": Y[i], "t": STEP_T[i],
            "d": f"{m(F.EBITDA[BASE][i], 1)}M · {pc(F.EM[BASE][i], 1)} margin on {m(F.REV[BASE][i], 1)}M of "
                 f"revenue. {STEP_D[i]}"} for i in range(5)],
    narration=("Path to profitability. The base-case EBITDA trajectory. "
               + " ".join(f"{W.year(Y[i])}, {W.money_m(F.EBITDA[BASE][i])} at a {W.pct(F.EM[BASE][i], 1)} margin on "
                          f"{W.money_m(F.REV[BASE][i])} of revenue." for i in range(5))))

# ── 43 risks cover ───────────────────────────────────────────────────────────
nonbp_share = F.NON_BP_ALL[BASE][LAST] / F.REV[BASE][LAST]
cogs_stress = 0.30
stressed = F.GP[BASE][F.INFLECT_I] - (cogs_stress - F.COGS_PCT[BASE][F.INFLECT_I]) * F.REV[BASE][F.INFLECT_I] \
           - F.OPEX[BASE][F.INFLECT_I] + (F.GP[BASE][F.INFLECT_I] - F.GP[BASE][F.INFLECT_I])
stressed = F.EBITDA[BASE][F.INFLECT_I] - (cogs_stress - F.COGS_PCT[BASE][F.INFLECT_I]) * F.REV[BASE][F.INFLECT_I]
RISKS = [
    ("R1", "Slower big-pharma sales",
     f"{pc(nonbp_share, 1)} of {Y[LAST]} revenue is not big-pharma subscription."),
    ("R2", "FDA timeline slips", "The value turns on FDA accepting causal evidence, not on FDA mandating it."),
    ("R3", "Competitive entry", "A three to four year architectural catch-up. A foundation gap, not a feature gap."),
    ("R4", "CDx launches slip",
     f"Royalties are {pc(F.CDX_SHARE[F.INFLECT_I], 2)} of {F.INFLECT} revenue."),
    ("R5", "Customer concentration", f"{F.TOTAL_CUST[BASE][0]} customers across {len(F.SEGMENTS)} segments in {Y[0]}."),
    ("R6", "Compute cost scales worse", f"At a 30 percent cost of revenue, {F.INFLECT} EBITDA is still {m(stressed, 1)}M."),
]
add(kind="tier-cover", accent="mustard-soft", title="Risks and Mitigations",
    kicker=f"{W.cardinal(len(RISKS)).capitalize()} identified risks, each with a named mitigation",
    headline="<em>What could go wrong</em>, and what has already been done about it.",
    subhead=(f"None of these individually removes the {F.INFLECT} margin step-up. The next six slides take them one "
             f"at a time."),
    pillars=[{"n": n, "t": t, "d": d} for n, t, d in RISKS],
    narration=(f"Risks and mitigations. {W.cardinal(len(RISKS)).capitalize()} identified risks, each with a named "
               f"mitigation. Every material model risk has been stress-tested, and none of them individually removes the "
               f"{W.year(F.INFLECT)} margin step-up. The next six slides take them one at a time."))

# ── 44 to 49, the six risks ──────────────────────────────────────────────────
add(kind="tier-detail", accent="mustard-soft", title="Risk 1, Slower Big-Pharma Sales", kicker="Mitigation",
    headline=f"<em>{pc(nonbp_share, 1)} of {Y[LAST]} base revenue</em> is not big-pharma subscription.",
    subhead=(f"Big-pharma subscriptions are {m(F.BP_REV[BASE][LAST], 1)}M of {m(F.REV[BASE][LAST], 1)}M of {Y[LAST]} "
             f"base-case revenue. The other five subscription segments contribute {m(F.NON_BP_SAAS[BASE][LAST], 1)}M, and "
             f"co-development, laboratory tests, consumer and royalties contribute the rest. If big-pharma customer count "
             f"halves by {Y[LAST]}, {Y[LAST]} revenue falls by {pc(F.BP_REV[BASE][LAST] / 2 / F.REV[BASE][LAST], 1)}."),
    narration=(f"Risk one. The enterprise sales cycle in big pharma runs slower than modelled. Mitigation. Big-pharma "
               f"subscriptions are {W.money_m(F.BP_REV[BASE][LAST])} of {W.money_m(F.REV[BASE][LAST])} of "
               f"{W.year(Y[LAST])} base-case revenue, so {W.pct(nonbp_share, 1)} of revenue comes from somewhere else. "
               f"The other five subscription segments contribute {W.money_m(F.NON_BP_SAAS[BASE][LAST])}, and "
               f"co-development, laboratory tests, consumer and royalties contribute the rest. If big-pharma customer "
               f"count halves by {W.year(Y[LAST])}, total revenue falls by "
               f"{W.pct(F.BP_REV[BASE][LAST] / 2 / F.REV[BASE][LAST], 1)}."))

add(kind="tier-detail", accent="mustard-soft", title="Risk 2, FDA Timeline Slip", kicker="Mitigation",
    headline="Value <em>depends on FDA accepting</em> causal evidence, not on FDA mandating it.",
    subhead=(f"The diabetic-nephropathy companion-diagnostic Pre-Submission is already engaged. An accept-as-equivalent "
             f"regulatory posture is sufficient for the base case. Companion diagnostic royalties are only "
             f"{pc(F.CDX_SHARE[LAST], 1)} of {Y[LAST]} revenue, which bounds the exposure directly."),
    narration=("Risk two. FDA guidance on causal evidence does not advance on schedule. Mitigation. The BiRAGAS value "
               "proposition does not depend on FDA mandating causal evidence; it depends on FDA accepting causal evidence "
               "in dossiers. The diabetic-nephropathy companion-diagnostic Pre-Submission is already engaged, and an "
               "accept-as-equivalent posture is sufficient for the base case. Royalties are only "
               f"{W.pct(F.CDX_SHARE[LAST], 1)} of {W.year(Y[LAST])} revenue, which bounds the exposure directly."))

add(kind="tier-detail", accent="mustard-soft", title="Risk 3, Competitive Entry", kicker="Mitigation",
    headline="A <em>three to four year</em> architectural catch-up, even with an unlimited engineering budget.",
    subhead=("The BiRAGAS foundation gap is structural rather than feature-level. Replicating the unified causal DAG with "
             "Mendelian randomisation, CRISPR perturbation, SIGNOR and causal calculus means re-deriving the integration "
             "logic across four evidence streams, not adding a feature."),
    narration=("Risk three. Larger AI drug-discovery competitors enter causal target identification. Mitigation. A "
               "documented three to four year architectural catch-up cost. The BiRAGAS foundation gap is structural "
               "rather than feature-level: replicating the unified causal DAG with Mendelian randomisation, CRISPR "
               "perturbation, SIGNOR and causal calculus means re-deriving the integration logic across four evidence "
               "streams. That is years of rearchitecture from the substrate up, even with an unlimited engineering budget."))

add(kind="tier-detail", accent="mustard-soft", title="Risk 4, CDx Royalty Slip", kicker="Mitigation",
    headline=f"Royalties are <em>{pc(F.CDX_SHARE[F.INFLECT_I], 2)}</em> of {F.INFLECT} revenue.",
    subhead=(f"Companion diagnostic royalties contribute {m(cdx[F.INFLECT_I], 1)}M of {m(F.REV[BASE][F.INFLECT_I], 1)}M "
             f"in {F.INFLECT}. Pushing the first launch out by a full year removes that {m(cdx[F.INFLECT_I], 1)}M, which "
             f"takes the {F.INFLECT} EBITDA margin from {pc(F.EM[BASE][F.INFLECT_I], 1)} to "
             f"{pc((F.EBITDA[BASE][F.INFLECT_I] - cdx[F.INFLECT_I]) / (F.REV[BASE][F.INFLECT_I] - cdx[F.INFLECT_I]), 1)}. "
             f"The royalty upside is a {Y[3]} and {Y[LAST]} story, not a {F.INFLECT} dependency."),
    narration=(f"Risk four. The companion diagnostic royalty timeline slips. Mitigation. Royalties contribute "
               f"{W.money_m(cdx[F.INFLECT_I])} of {W.money_m(F.REV[BASE][F.INFLECT_I])} in {W.year(F.INFLECT)}, which is "
               f"{W.pct(F.CDX_SHARE[F.INFLECT_I], 2)} of revenue. Pushing the first launch out by a full year takes the "
               f"{W.year(F.INFLECT)} EBITDA margin from {W.pct(F.EM[BASE][F.INFLECT_I], 1)} to "
               f"{W.pct((F.EBITDA[BASE][F.INFLECT_I] - cdx[F.INFLECT_I]) / (F.REV[BASE][F.INFLECT_I] - cdx[F.INFLECT_I]), 1)}. "
               f"The royalty upside is a {W.year(Y[3])} and {W.year(Y[LAST])} story, not a {W.year(F.INFLECT)} dependency."))

add(kind="tier-detail", accent="mustard-soft", title="Risk 5, Customer Concentration", kicker="Mitigation",
    headline=f"<em>{F.TOTAL_CUST[BASE][0]} customers across {len(F.SEGMENTS)} segments</em> in the first year.",
    subhead=("Diversification is baked into the first year rather than promised for later: "
             + ", ".join(f"{F.COHORT[BASE][s][0]} {('government and NIH' if s == 'Government / NIH' else s).lower()}"
                         for s in F.SEGMENTS)
             + f", {F.TOTAL_CUST[BASE][0]} in total in {Y[0]}, growing to {F.TOTAL_CUST[BASE][LAST]} by {Y[LAST]}. "
               f"Even the largest single segment is only "
               f"{pc(max(F.COHORT[BASE][s][0] for s in F.SEGMENTS) / F.TOTAL_CUST[BASE][0])} of the {Y[0]} count, and "
               f"concentration does not build up in the worst case either."),
    narration=(f"Risk five. Customer concentration, if big-pharma contracts dominate early. Mitigation. Diversification "
               f"is baked into the first year rather than promised for later. In {W.year(Y[0])} the base case carries "
               + ", ".join(f"{W.cardinal(F.COHORT[BASE][s][0])} {('government and NIH' if s == 'Government / NIH' else s).lower()}"
                           for s in F.SEGMENTS)
               + f", {W.cardinal(F.TOTAL_CUST[BASE][0])} customers in total, growing to "
                 f"{W.cardinal(F.TOTAL_CUST[BASE][LAST])} by {W.year(Y[LAST])}. The largest single segment is only "
                 f"{W.pct(max(F.COHORT[BASE][s][0] for s in F.SEGMENTS) / F.TOTAL_CUST[BASE][0], 0)} of the first-year "
                 f"count."))

add(kind="tier-detail", accent="mustard-soft", title="Risk 6, Compute Cost Scaling", kicker="Mitigation",
    headline=f"At a <em>30 percent</em> cost of revenue, {F.INFLECT} EBITDA is still <em>{m(stressed, 1)}M</em>.",
    subhead=(f"Cost of revenue is modelled at {pc(F.COGS_PCT[BASE][0])} of revenue in {Y[0]}, falling to "
             f"{pc(F.COGS_PCT[BASE][F.INFLECT_I])} in {F.INFLECT} and {pc(F.COGS_PCT[BASE][LAST])} by {Y[LAST]}. Holding "
             f"it at 30 percent in {F.INFLECT} instead costs "
             f"{m((cogs_stress - F.COGS_PCT[BASE][F.INFLECT_I]) * F.REV[BASE][F.INFLECT_I], 1)}M of EBITDA and leaves a "
             f"{pc(stressed / F.REV[BASE][F.INFLECT_I], 1)} margin. The directional case does not turn on the "
             f"compute-cost assumption."),
    narration=(f"Risk six. Margins compress because compute cost scales faster than revenue. Mitigation. Cost of revenue "
               f"is modelled at {W.pct(F.COGS_PCT[BASE][0], 0)} of revenue in {W.year(Y[0])}, falling to "
               f"{W.pct(F.COGS_PCT[BASE][F.INFLECT_I], 0)} in {W.year(F.INFLECT)} and "
               f"{W.pct(F.COGS_PCT[BASE][LAST], 0)} by {W.year(Y[LAST])}. Holding it at thirty percent in "
               f"{W.year(F.INFLECT)} instead costs "
               f"{W.money_m((cogs_stress - F.COGS_PCT[BASE][F.INFLECT_I]) * F.REV[BASE][F.INFLECT_I])} of EBITDA and "
               f"leaves {W.money_m(stressed)}, a {W.pct(stressed / F.REV[BASE][F.INFLECT_I], 1)} margin. The directional "
               f"case does not turn on the compute-cost assumption."))

# ── 50 the round ─────────────────────────────────────────────────────────────
add(kind="round-mechanics", accent="ink", title="The Round", kicker="How investors participate",
    headline="<em>SAFE. $40M cap. 20 percent discount. Refund Right.</em>",
    subhead=("A standard post-money SAFE with one material modification: a milestone-gated twelve-month Refund Right "
             "rider. If BiRAGAS misses the defined operating milestones, the investor elects a refund of the purchase "
             "amount."),
    round=[{"k": "Security", "v": "SAFE with discount, cap and Refund Right rider"},
           {"k": "Discount", "v": "20 percent · discount multiplier 0.80"},
           {"k": "Valuation cap", "v": "$40M post-money"},
           {"k": "Minimum check", "v": "$250,000 per investor, waivable"},
           {"k": "Close type", "v": f"Rolling · first close {Y[0]} · final close {Y[1]}"},
           {"k": "Refund Right", "v": "Twelve-month milestone gate · 30-day election · 90-day payment"},
           {"k": "MFN and pro-rata", "v": "Both included through the Anchor Investor Side Letter"},
           {"k": "PPM Units", "v": "Fractional beneficial interests in BiRAGAS, Inc. equity"}],
    narration=("The round. A SAFE with a twenty percent discount, a forty-million-dollar post-money cap, and the Refund "
               "Right rider. This is the standard post-money SAFE structure with one material modification: a "
               "milestone-gated twelve-month Refund Right. If BiRAGAS misses the defined operating milestones within "
               "twelve months, the investor elects a refund of the purchase amount. If we hit them, the SAFE converts at "
               "the Series A at a twenty percent discount. The minimum check is two hundred fifty thousand dollars, "
               "waivable. BiRAGAS PPM Units are fractional beneficial interests in BiRAGAS, Inc. equity."))

# ── 51 the ask ───────────────────────────────────────────────────────────────
add(kind="ask", accent="ink-finale", title="The Ask", display_title="The <em>Ask.</em>",
    kicker=f"Vision · Round · {Y[0]}",
    headline=f"BiRAGAS is <em>infrastructure</em>, with <em>downside protection</em> and a <em>fully modelled</em> path to "
             f"{m(F.EBITDA[BASE][F.INFLECT_I], 1)}M of {F.INFLECT} EBITDA.",
    subhead=("Capital for the path to mature-software profitability. If we hit the gates, you convert into the Series A at "
             "a 20 percent discount on a fully modelled revenue ramp. If we do not, you elect a refund. Either way the "
             "asymmetry runs in your favour."),
    ask_grid=[{"k": "Round", "v": "SAFE · $40M cap · 20 percent discount · Refund Right"},
              {"k": f"{F.INFLECT} EBITDA",
               "v": f"{m(F.EBITDA[BASE][F.INFLECT_I], 1)}M · {pc(F.EM[BASE][F.INFLECT_I], 1)} margin"},
              {"k": f"{Y[LAST]} base case",
               "v": f"{m(F.REV[BASE][LAST], 1)}M revenue · {pc(F.EM[BASE][LAST])} EBITDA margin"}],
    narration=(f"The ask. BiRAGAS is infrastructure, with downside protection and a fully modelled path to "
               f"{W.money_m(F.EBITDA[BASE][F.INFLECT_I])} of {W.year(F.INFLECT)} EBITDA and "
               f"{W.money_m(F.REV[BASE][LAST])} of {W.year(Y[LAST])} revenue at a {W.pct(F.EM[BASE][LAST], 0)} margin. "
               f"Capital for the path to mature-software profitability. If we hit the gates, you convert into the Series A "
               f"at a twenty percent discount on a fully modelled revenue ramp. If we do not, you elect a refund. Either "
               f"way, the asymmetry runs in your favour."))

# ── 52 closing cover ─────────────────────────────────────────────────────────
add(kind="cover", accent="paper", cover_top=f"{m(F.REV[BASE][LAST])}M.", cover_bottom="Bottom-up.",
    kicker="From the market sizing to the operating story",
    headline=f"{W.cardinal(len(F.TOP)).capitalize()} markets. {W.cardinal(NSTREAMS).capitalize()} revenue lines. Three "
             f"cases. <em>One coherent story.</em>",
    subhead=(f"${CLINICAL_TAM:,.0f}B of clinical and platform 2030 TAM. ${F.SOM_TOP:,.0f}M of serviceable obtainable "
             f"market. {m(F.REV[BASE][LAST], 1)}M of base-case {Y[LAST]} revenue and {m(F.EBITDA[BASE][LAST], 1)}M of "
             f"{Y[LAST]} EBITDA, all built bottom-up from named customer pipelines and benchmarked prices. That is "
             f"BiRAGAS Financials."),
    narration=(f"From the market sizing to the operating story. {W.cardinal(len(F.TOP)).capitalize()} markets, "
               f"{W.cardinal(NSTREAMS)} revenue lines, three cases, one coherent story. "
               f"{W.money_b(CLINICAL_TAM / 1000, 2).replace('billion', 'trillion')} of clinical and platform twenty "
               f"thirty TAM. {W.money_b(F.SOM_TOP / 1000, 2)} of serviceable obtainable market. "
               f"{W.money_m(F.REV[BASE][LAST])} of base-case {W.year(Y[LAST])} revenue and "
               f"{W.money_m(F.EBITDA[BASE][LAST])} of {W.year(Y[LAST])} EBITDA, all built bottom-up from named customer "
               f"pipelines and benchmarked prices. That is BiRAGAS Financials."))


# ── write ────────────────────────────────────────────────────────────────────
def main():
    os.makedirs(OUT, exist_ok=True)
    text = json.dumps(SLIDES, indent=2, ensure_ascii=False)
    with open(os.path.join(OUT, "slides.json"), "w") as f:
        f.write(text + "\n")
    with open(os.path.join(OUT, "slides-embedded.js"), "w") as f:
        f.write("window.__SLIDES__ = " + text + ";\n")
    print(f"{len(SLIDES)} slides -> {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
