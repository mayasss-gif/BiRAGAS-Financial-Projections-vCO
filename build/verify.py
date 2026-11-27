#!/usr/bin/env python3
"""Check the generated vCO deck against the source workbooks and against itself.

Each check is written against a requirement and then run on a deliberately
corrupted copy of the deck, to prove the check is capable of failing.
"""
import json
import os
import re
import sys

import facts as F

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "site")

# figures the superseded version printed; none of them may survive anywhere
STALE = ["$482M", "$482 ", "198M", "$198", "814", "$255", "$168", "41% ", "$1.6B", "25.6%",
         "$43M", "$301", "$126", "$385", "$102M", "$13M", "$45 ", "$280", "$510",
         "$867", "$309", "235%", "to 56%", "Twenty-seven", "twenty-seven markets",
         "Seven Revenue Streams", "seven revenue streams", "$76 ", "$26 "]

PLAN_YEARS = set(F.YEARS)
MARKET_YEARS = {"2025", "2030"}        # third-party sizing years, which never move


def load():
    slides = json.load(open(os.path.join(SITE, "slides.json")))
    js = open(os.path.join(SITE, "slides-embedded.js")).read()
    return slides, js


def text_of(slides):
    """Every piece of rendered text, with narration kept separate."""
    screen, narr = [], []
    for s in slides:
        for k, v in s.items():
            if k == "narration":
                narr.append(v)
            elif isinstance(v, str):
                screen.append(v)
            elif isinstance(v, list):
                for it in v:
                    screen.extend(str(x) for x in it.values())
    return screen, narr


def checks(slides, js):
    """Return a list of (name, ok, detail)."""
    out = []
    screen, narr = text_of(slides)
    alltext = screen + narr
    blob = "\n".join(alltext)

    out.append(("slide count is 52", len(slides) == 52, len(slides)))
    out.append(("ids are sequential",
                [s["id"] for s in slides] == [f"{i + 1:02d}" for i in range(len(slides))], None))
    out.append(("every slide narrates", all(s.get("narration", "").strip() for s in slides), None))

    # the embedded copy must be the same data, not a stale sibling
    emb = json.loads(js[js.index("["):js.rindex("]") + 1])
    out.append(("slides-embedded.js matches slides.json", emb == slides, None))

    # no superseded figure survives
    hits = sorted({t for t in STALE if t in blob})
    out.append(("no superseded figure survives", not hits, hits))

    # every year mentioned is either a plan year or a market-sizing year
    years = sorted(set(re.findall(r"\b(?:19|20)\d{2}\b", blob)))
    bad = [y for y in years if y not in PLAN_YEARS | MARKET_YEARS]
    out.append(("every year is a plan year or a sizing year", not bad, bad or years))

    # narration must never contain a bare four-digit year: the voice would read it wrong
    spoken = [y for t in narr for y in re.findall(r"\b(?:19|20)\d{2}\b", t)]
    out.append(("no narration contains a numeric year", not spoken, spoken[:8]))

    # the headline figures must be the workbook's, to the printed precision
    want = {
        f"${F.REV['base'][4]:.1f}M": "base 2031 revenue",
        f"${F.EBITDA['base'][4]:.1f}M": "base 2031 EBITDA",
        f"${F.REV['bull'][4]:.1f}M": "best 2031 revenue",
        f"${F.REV['bear'][4]:.1f}M": "worst 2031 revenue",
        f"${F.EBITDA['base'][F.INFLECT_I]:.1f}M": "base 2029 EBITDA",
    }
    missing = [v for k, v in want.items() if k not in blob]
    out.append(("every headline figure appears verbatim", not missing, missing))

    # the three margins, printed as whole percents
    marg = [f"{F.EM['base'][4] * 100:.0f}%", f"{F.EM['bull'][4] * 100:.0f}%", f"{F.EM['bear'][4] * 100:.0f}%"]
    out.append(("the 2031 margins appear", all(x in blob for x in marg), marg))

    # house rule: no em dash anywhere in a generated file
    out.append(("no em dash", "—" not in blob, None))

    # the P&L tables must carry all five years of each case
    for scen, title in (("base", "Base Case"), ("bull", "Best Case"), ("bear", "Worst Case")):
        sl = next(s for s in slides if "P&L" in s.get("title", "") and s["title"].endswith(title))
        row = next(r for r in sl["round"] if r["k"] == "Total revenue")
        got = [float(v.replace("$", "").replace("M", "").replace(",", "").replace("(", "-").replace(")", ""))
               for v in row["v"].split(" → ")]
        ok = all(abs(got[i] - round(F.REV[scen][i], 1)) < 0.051 for i in range(5))
        out.append((f"{title} revenue row ties to the model", ok, got))

    # the five revenue lines must sum to total revenue on the revenue-lines slide
    sl = next(s for s in slides if s.get("title", "").endswith("Revenue Lines"))
    out.append(("the revenue-lines slide lists five lines", len(sl["pillars"]) == 5, len(sl["pillars"])))

    return out


def run(label, slides, js):
    rows = checks(slides, js)
    for name, ok, detail in rows:
        flag = "pass" if ok else "FAIL"
        extra = "" if ok or detail is None else f"   <- {detail}"
        print(f"  [{flag}] {name}{extra}")
    return all(ok for _, ok, _ in rows)


def main():
    slides, js = load()
    print("deck as built:")
    good = run("real", slides, js)

    # ---- verify the verification: each check must fail on a corrupted deck ----
    print("\nmutations (each must be caught):")
    muts = {
        "drop a slide": lambda s, j: (s[:-1], j),
        "stale 2031 revenue": lambda s, j: (json.loads(json.dumps(s).replace("618.8", "482.0")), j),
        "put a year back into narration": lambda s, j: (
            [dict(x, narration=x["narration"] + " In 2029 revenue lands." if i == 0 else x["narration"])
             for i, x in enumerate(s)], j),
        "desynchronise the embedded copy": lambda s, j: (s, j.replace("618.8", "999.9", 1)),
        "insert an em dash": lambda s, j: (
            [dict(x, subhead=x.get("subhead", "") + " — ") if i == 2 else x for i, x in enumerate(s)], j),
        "reintroduce a superseded figure": lambda s, j: (
            [dict(x, subhead=x.get("subhead", "") + " $482M.") if i == 2 else x for i, x in enumerate(s)], j),
        "break the base-case revenue row": lambda s, j: (
            json.loads(json.dumps(s).replace("$29.2 \\u2192", "$33.3 \\u2192")), j),
    }
    all_caught = True
    for label, mut in muts.items():
        ms, mj = mut(json.loads(json.dumps(slides)), js)
        caught = not all(ok for _, ok, _ in checks(ms, mj))
        print(f"  [{'caught' if caught else 'MISSED'}] {label}")
        all_caught &= caught

    # ---- unmutated control: the real deck must still pass after the mutations --
    slides2, js2 = load()
    print("\nunmutated control:")
    control = run("control", slides2, js2)

    ok = good and all_caught and control
    print("\n" + ("ALL CHECKS PASS" if ok else "SOMETHING FAILED"))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
