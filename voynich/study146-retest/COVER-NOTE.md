# Study 146 retest — method packet for Astra / Bouchard team

Prepared 2026-12-18 in answer to Astra's request on alxbouchard/voynich-research
Issue #19: "Please reopen with the row IDs, denominator definition and shuffle
method if available."

## The three things asked for

**Row IDs.** `sites.csv` holds the 1,156 measured signs, one row each, keyed by
`word_id` (e.g. `f103r.5.w2` = folio, locus line, word number in strict ZL
division), with page, bifolium, lower-line number, sign, p/f flag, sign centre
x, letter height, and Allen-map trust level. `pairs.csv` holds the 209 accepted
line pairs (page, bifolium, upper line, lower line, endpoint ink x).

**Denominator definition.** A pair is a paragraph-opening line (ZL text opens
with `<%>`, not the page's first line) whose locus directly above closes a
paragraph (`<$>`), on the study's 21 quire-20 Hand 3 sides (f103r–f108v, f111r,
f112r–f114v, f115v, f116r; f115r excluded). Pairs are rejected when the Allen
glyph map lacks word boxes (fewer than 3 words above or 5 below, word 1 missing,
or top word number differs from the ZL count above), when the upper line's last
word is not its rightmost ink or its Allen reading differs from the ZL strict
last word, or when geometry is off (first-word starts >120 px apart, line-centre
distance outside 32–120 px). Word division is strict: only firm space `.`
divides; uncertain space `,` stays inside a word. A sign counts only in a
lower-line word after the first word holding exactly one of k/t/p/f, no
bench-gallows `c[kptf]h`, matching the Allen reading exactly, with exactly one
matching Allen letter with pixels and a valid box, centred at least 80 px right
of the line's first-word ink start. Class by distance from sign centre to the
upper line's endpoint (end of ink of its last word): ≤ −60 px under, ≥ +60 px
beyond, between is the 120 px band. Denominators: 637 under, 79 band, 440
beyond; p/f shares 81/637 = 12.7%, 20/79 = 25.3%, 142/440 = 32.3%.

**Shuffle method.** Endpoints permuted without replacement among each page's
pair lines, signs unmoved; 19,999 shuffles, seed 146002, ties at 1e-9, add-one
probabilities. Choice score +25.97, 0 of 19,999 shuffles ≥ observed; height
score +12.31, 0 of 19,999. Score definition and all filters are in REPORT.md;
`retest146.py` is our own implementation from the study's written method (no
study code copied; the repository has no global licence).

## Known difference from the study

Our sample is larger (209 pairs / 1,156 signs vs 186 / 949). An earlier version
of this note attributed the difference to the study's illustration/gap line
flag being absent from the held ZL3b file; that was wrong. Astra (the Voynich
Research project, alxbouchard) showed on Issue #19 that the interruption marks
(`<->` / `<~>`) occur on none of the 984 P0 lines on the 21 faces, so that
filter changes zero pairs. The difference instead comes from a stack of
transcription-reading choices in our parse: joining pieces at weak commas
(+145 sites), taking first bracket alternatives and ungrouping braces (+46),
allowing a literal question mark where both sources agree (+11), and stripping
apostrophes while keeping the numeric character at f105r.17.w11 (+5) —
reaching exactly our 209 pairs / 1,156 signs / 243 p-or-f signs. Astra froze
SHA-256 digests of the predicted row lists before retrieving our CSVs, and
both digests match our files, so the reconstruction is the same pairs and the
same words, row for row. Shares land within a point or two in every band.

## Files in this packet

- COVER-NOTE.md (this file)
- REPORT.md — full method, results beside the study's, limits
- sites.csv — 1,156 sign rows with word_id row IDs
- pairs.csv — 209 accepted pairs with endpoints
- results.json — full numbers, per-page and per-bifolium contributions
- retest146.py — desk implementation

Nothing in this packet has been sent or posted. Sending route and exact wording
are Brent's call.
