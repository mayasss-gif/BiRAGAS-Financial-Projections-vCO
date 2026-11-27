# BiRAGAS Financial Projections, vCO

A 52-slide narrated walkthrough of the BiRAGAS five-year financial model, 2027 to 2031.

## What vCO is

vCO is a complete standalone rebuild, not an edit of the earlier version. Every financial figure on every slide and in
every narration is read from the source workbooks when the deck is generated. No figure is typed by hand, and the build
aborts rather than emit a remembered value.

Sources, both read live:

- `BiRAGAS Financial Projections v3.xlsx`, the model: P&L base, best and worst cases, customer cohorts, unit economics,
  the sensitivity grid, market sizing and the addressable-market build.
- `BiRAGAS_Explained_for_Investors_Numbers.xlsx`, the investor numbers workbook. The model is cross-checked against it
  line by line before any slide is written: nine revenue-build lines and six scenario lines must agree to the printed
  precision, or the build stops.

## The figures this deck carries

| | 2027 | 2028 | 2029 | 2030 | 2031 |
|---|---|---|---|---|---|
| Base-case revenue, $M | 29.25 | 91.95 | 209.70 | 387.35 | 618.80 |
| Base-case EBITDA, $M | -6.727 | 19.309 | 92.058 | 185.928 | 290.836 |
| Base-case EBITDA margin | -23.0% | 21.0% | 43.9% | 48.0% | 47.0% |
| Best-case revenue, $M | 47.51 | 147.57 | 336.92 | 624.10 | 998.28 |
| Worst-case revenue, $M | 16.90 | 46.68 | 107.51 | 195.79 | 313.60 |

EBITDA turns positive in 2028 in all three cases. The base case first clears a 40 percent EBITDA
margin in 2029, at 43.9 percent.

## Build

```
python3 facts.py      # read both workbooks, cross-check them, print what was read
python3 build.py      # write slides.json and slides-embedded.js
python3 verify.py     # check the deck, then prove each check can fail
python3 narrate.py    # record one clip per slide
```

`verify.py` runs every check twice: once on the deck as built, and once on each of six deliberately corrupted copies.
A check that cannot be made to fail is not a check, so each mutation must be caught, and the unmutated control must
still pass afterwards.

## Narration

One clip per slide, 52 in total, 11,011,536 bytes. Voice en-US-AvaNeural at rate -3%, matched to the earlier
recordings by fundamental frequency rather than by clip length: the original narrator measures about 206 Hz median and
these clips measure about 205 Hz. Clip length alone cannot identify a voice, and once ranked a male voice first.

## Files

- `index.html`, 2,172 bytes
- `script.js`, 18,613 bytes
- `styles.css`, 33,599 bytes
- `slides.json`, 72,107 bytes
- `slides-embedded.js`, 72,128 bytes
- `audio/`, 52 mp3 clips, 11,011,536 bytes

Ayass Bioscience · BiRAGAS, Inc. · mayass@ayassbioscience.com
