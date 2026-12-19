# Retest of study 146 — does the space above a line change the tall signs?

Desk retest run 2026-12-18, at Brent's ruling of 2026-12-18 (retest first,
post later). Nothing posted or published.

## Answer first

**The effect reproduces.** In our own measurement, from the same primary
data, the two single-stem tall signs (`p`, `f`) make up **12.7%** of the
four tall signs under the previous line and **32.3%** beyond its end —
against the study's 13.7% and 30.9%. The position-adjusted score for sign
choice is **+25.97**, and **0 of 19,999** within-page shuffles of the line
endings matched or exceeded it (add-one p = 0.00005). The height score
also reproduces: **+12.31**, 0 of 19,999 shuffles (the study: +11.33,
0 of 19,999). Shifting every endpoint by one paragraph kills the effect,
as it did for them: −8.46 and −14.59 against +25.97 observed (theirs:
−8.91 and −3.39 against +18.43).

Our sample is larger than theirs (209 accepted line pairs and 1,156 signs,
against their 186 pairs and 949 signs), because of a stack of
transcription-reading choices in our parse (see Why the counts differ). The effect is
present at their sample size's proportions and at ours, in the same
direction, on all six bifolia, and it survives removing any one bifolium
(worst case +17.92). Grade: the association is **probable** as a
measurement on these 21 pages. What it means — a scribe fitting tall
signs to the room above the line — stays an interpretation, and it says
nothing about what any sign means.

## What was measured

Study 146 of the `alxbouchard/voynich-research` repository (checked in
`../REPORT.md`) claims that on the first line of a paragraph, which tall
signs the scribe wrote depends on where the paragraph above ended: where
the line above still runs overhead, the two-stem signs (`k`, `t`)
dominate; where the line above has ended and the space is open, the
single-stem signs (`p`, `f`) appear far more often, and the same signs'
crossbars sit higher.

## Data

- Zandbergen–Landini ZL3b, held copy `ZL3b-n.txt` (the file our MED0001
  indexes are built from; the study's own endpoint check also used
  ZL3b-n.txt). Paragraph structure from the transcription's own markers:
  a line whose text opens with `<%>` starts a paragraph; a line ending
  `<$>` closes one.
- Ryan Allen, Voynich glyph map, snapshot of 22 November 2026 (CC BY
  4.0), held at `form-encyclopedia/sources/glyph-map/` — the same
  snapshot the study pinned by hash. Word ink boxes from `words.tsv`,
  sign boxes from `letters.tsv`. 1,135 of our 1,156 signs are
  machine-placed by that map (13 owner-traced, 8 owner-answered), as
  were 933 of their 949; the map's readings derive from ZL, so this is
  not a second transcription.
- Pages: the study's 21 sides (its `resultats/pages.csv`): quire 20,
  Davis Hand 3 in the ZL metadata — f103r–f108v, f111r, f112r–f114v,
  f115v, f116r. f115r excluded (no hand assigned), as in the study.

## Method

Written from the study's METHODS.md, RAPPORT.md and the eligibility
rules stated in its sites146.py; no study code was used or copied (the
repository has no global licence). Script: `retest146.py` in this
folder; outputs `results.json`, `sites.csv`, `pairs.csv`.

- A pair is a paragraph-opening line (not the page's first line) and the
  locus directly above it, which must close a paragraph in ZL.
- A pair is rejected when the Allen map lacks word boxes (fewer than 3
  words above or 5 below, word 1 missing, or its top word number differs
  from the ZL word count above), when the upper line's last word is not
  its rightmost ink or its Allen reading differs from the ZL strict last
  word, or when the lines' geometry is off (first-word starts more than
  120 px apart, or line-centre distance outside 32–120 px). Pages
  keeping fewer than 4 pairs drop out whole; none did.
- Word division is strict, as in the study's pinned parser: only the
  firm space `.` divides words; the uncertain space `,` is a separation
  point inside a word. (The desk's general ZL parse splits on both; a
  first pass here split on both and lost 95 pairs on the word-count
  check alone. The strict division is the right call for matching the
  Allen map, whose word boxes follow it.)
- Endpoint: end of ink (ink_x1) of the upper line's last word.
- Signs: a word of the lower line (after the first word) counts only if
  it holds exactly one of `k t p f`, contains no bench-gallows sequence
  `c[kptf]h`, matches the Allen reading exactly, and yields exactly one
  matching Allen letter with pixels and a valid box, centred at least
  80 px right of the line's first-word ink start.
- Class: distance from the sign's box centre to the endpoint. At most
  −60 px: under the line above (S=−1). At least +60 px: beyond its end
  (S=+1). Between: the 120 px uncertainty band (S=0).
- Score: each sign's S is centred by its expected value if its line had
  drawn any of the same page's endpoints (its own included), then
  multiplied by the sign's line-centred `p f` indicator and summed —
  the study's primary statistic. Height: same weighting on log letter
  height centred by sign within the page, then within the line.
- Shuffle control: endpoints permuted without replacement among each
  page's pair lines, signs unmoved, 19,999 shuffles, seed 146002 (the
  study's seed), ties at 1e-9, add-one probabilities.

## Results, ours beside theirs

| | Study 146 | This retest |
|---|---|---|
| Accepted pairs | 186 | 209 |
| Lines with signs | 184 | 208 |
| Signs | 949 | 1,156 |
| `p f` share under the line above | 71/519 = 13.7% | 81/637 = 12.7% |
| `p f` share in the band | 14/61 = 23.0% | 20/79 = 25.3% |
| `p f` share beyond the end | 114/369 = 30.9% | 142/440 = 32.3% |
| Choice score | +18.43 | +25.97 |
| Shuffles ≥ observed (of 19,999) | 3 | 0 |
| Height score | +11.33 | +12.31 |
| Shuffles ≥ observed (of 19,999) | 0 | 0 |
| Bifolia positive (choice) | 6 of 6 | 6 of 6 |
| Worst leave-one-bifolium-out | +13.15 | +17.92 |
| Pages positive (choice) | 14 of 21 | 13 of 21 |
| Shifted-endpoint scores | −8.91, −3.39 | −8.46, −14.59 |

Per-page choice contributions are in `results.json`. The two largest
contributors match the study's pair: f113r (+7.00) and f104r (+4.99).

## Why the counts differ

Candidate generation matches: ZL marks 264 paragraph starts on the 21
pages (243 interior), against the study's 262 candidate records counted
across all quire-20 sides before filtering. The remaining gap — 209
accepted pairs against their 186, and 1,156 signs against 949 — sits in
how the transcription is read, not in any filter. An earlier version of
this report attributed it to the study's illustration/gap line flag,
said to be absent from the held ZL file; that was wrong. Astra (the
Voynich Research project, alxbouchard) checked on Issue #19: the
interruption marks (`<->` / `<~>`) occur on none of the 984 P0 lines on
the 21 faces, so that filter changes zero pairs. Astra's reconstruction
reaches exactly our totals through a stack of reading choices: joining
pieces at weak commas (+145 sites), taking first bracket alternatives
and ungrouping braces (+46), allowing a literal question mark where
both sources agree (+11), and stripping apostrophes while keeping the
numeric character at f105r.17.w11 (+5) — 209 pairs, 1,156 signs, 243 of
them `p` or `f`. They froze SHA-256 digests of the predicted row lists
before retrieving our CSVs; both digests match our `pairs.csv` and
`sites.csv` exactly, and our own hash check agrees, so the two samples
are the same rows, not just the same totals. The larger sample inflates
our count, not the effect: the raw shares land within a point or two of
theirs in every band, and the score stays strongly positive under every
control run here.

## What was not retested

The study's second, direct measurement — reading the crossbar height of
`k` and `t` off the scans themselves (61 of 72 and 27 of 38 same-line
comparisons higher on the open side) — was not rerun; it needs its own
image-measurement pass. What we retested on height is the map-based
version (letter box heights from the Allen map), which is the study's
secondary statistic, not the direct crossbar reading.

## Limits

- One quire, one attributed hand, 21 sides. Six bifolia of one quire are
  not six independent scribes.
- Sign identity rests on ZL labels as placed by the Allen map, almost
  all machine-placed and unchecked by a person; a placement or reading
  error moves a sign between classes, though the shuffle and shift
  controls bound what such noise can manufacture.
- The pages are among the most studied in the book; no threshold here
  corrects for the whole history of looking.
- An association with available space is not a reading. A linguistic
  text, a cipher, and a systematic imitation could all show it. It does
  not identify the value of `p` or `f`, a language, or a number of hands.
  It does mean hand comparisons that ignore the space above a line are
  missing a measured variable — the study's own closing point, now with
  an independent rerun behind it.

## Files

- `retest146.py` — the desk's own implementation.
- `results.json` — full numbers, per-page and per-bifolium contributions.
- `sites.csv` — the 1,156 measured signs. `pairs.csv` — the 209 pairs
  with their endpoints.
- Method sources: the study's METHODS.md and RAPPORT.md and
  sites146.py, read 2026-12-18 at github.com/alxbouchard/voynich-research
  (research/2026-12-15-blanc-au-dessus/). Cited, not copied; the
  repository declares no global licence.
