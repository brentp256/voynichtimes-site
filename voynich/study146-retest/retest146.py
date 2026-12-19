#!/usr/bin/env python3
"""Independent retest of voynich-research study 146 (space above the line).

Desk re-implementation, written 2026-12-18. It does NOT use the study's
code; it follows the method as documented in the study's METHODS.md,
RAPPORT.md and sites146.py (read 2026-12-18), applied to primary data
held by this desk:

  - Zandbergen-Landini ZL3b transcription (held copy, ZL3b-n.txt, the same
    file our MED0001 indexes are built from; the study's ends check also
    used ZL3b-n.txt) for paragraph structure and strict words.
  - Ryan Allen, Voynich glyph map, snapshot 22 Nov 2026 (CC BY 4.0), the
    same snapshot the study pinned: words.tsv for word ink boxes,
    letters.tsv for sign positions and heights.

Eligibility, following sites146.py's stated rules:
  Candidate: a lower line that opens an interior paragraph (ZL raw text
  begins with <%%>; the page's first locus is the page opener and is out)
  and the locus directly above it (line numbers consecutive).
  Pair rejected when: the upper line does not close in ZL (raw text ends
  with <$>); the Allen map holds fewer than 3 upper or 5 lower words, or
  lacks word 1 of either line, or its highest upper word number differs
  from the ZL upper word count; the upper line's last word is not the
  rightmost ink of that line, or its Allen reading differs from the ZL
  strict last word; the two lines' first-word ink starts differ by more
  than 120 px, or the vertical distance between the lines' median word
  centres falls outside 32..120 px. Pages keeping fewer than 4 pairs are
  dropped whole. (The study also drops pairs on lines its corpus parse
  flags as broken by an illustration or gap; that flag is not present in
  the held ZL file and is the one filter not replicated here.)
  Endpoint: ink_x1 of the upper line's last word.
  Signs: for each ZL word of the lower line after the first word: the word
  must contain exactly one of k, t, p, f and no bench-gallows sequence
  c[kptf]h; its Allen reading must equal the ZL word; exactly one Allen
  letter of that word may be one of the four signs; the letter needs
  pixels and a valid box; and its centre must lie at least 80 px right of
  the lower line's first-word ink start.
  Class: d = sign centre x - endpoint, centre = (x0+x1)/2. d <= -60 ->
  S=-1 (under the line above); d >= +60 -> S=+1 (beyond its end); else
  S=0 (the study's 120 px uncertainty band, endpoints excluded).
  Score: W_i = S_i - mean of S_i over every endpoint in the same page's
  pool (all accepted pair endpoints, sign-less lines included). Primary
  statistic T = sum_i W_i * (pf_i - mean pf within the sign's line),
  pf = 1 for p/f, 0 for k/t. Secondary: same W with log letter height
  centred by sign within page, then centred within line.
  Shuffle: endpoints permuted without replacement among the page's pair
  lines, signs unmoved; 19,999 shuffles, seed 146002 (the study's seed),
  tolerance 1e-9, add-one probabilities.
"""
import csv
import json
import math
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np

ROOT = Path.home() / "workspace/voynich-investigation"
GM = ROOT / "investigation/leads-and-desk/form-encyclopedia/sources/glyph-map"
ZL = ROOT / "investigation/leads-and-desk/toppe-herbal-star-labels/sources/ZL3b-n.txt"
OUT = Path(__file__).resolve().parent

PAGES = ["f103r", "f103v", "f104r", "f104v", "f105r", "f105v", "f106r",
         "f106v", "f107r", "f107v", "f108r", "f108v", "f111r", "f112r",
         "f112v", "f113r", "f113v", "f114r", "f114v", "f115v", "f116r"]
BIFOLIUM = {}
for b, ps in [(1, ["f103r", "f103v", "f116r"]), (2, ["f104r", "f104v", "f115v"]),
              (3, ["f105r", "f105v", "f114r", "f114v"]),
              (4, ["f106r", "f106v", "f113r", "f113v"]),
              (5, ["f107r", "f107v", "f112r", "f112v"]),
              (6, ["f108r", "f108v", "f111r"])]:
    for p in ps:
        BIFOLIUM[p] = b

SIGNS = "kptf"
BAND = 60.0
N_SHUFFLE = 19999
SEED = 146002
TOL = 1e-9


# --- ZL parsing (primary() copied from med0001-indexes builder) ----------
def primary(s):
    for _ in range(10):
        m = re.search(r"\[([^\[\]]*)\]", s)
        if not m:
            break
        i = m.group(1)
        f = i.split(':')[0] if ':' in i else (i[0] if len(i) == 2 else i)
        s = s[:m.start()] + f + s[m.end():]
    return s.replace('{', '').replace('}', '').replace("'", "")


def parse_zl():
    pages = defaultdict(list)
    for line in ZL.read_text(errors="ignore").splitlines():
        m = re.match(r"<([^.>]+)\.(\d+),([^>]+)>\s*(.*)", line)
        if not m:
            continue
        page, no, raw = m.group(1), int(m.group(2)), m.group(4)
        if page not in PAGES:
            continue
        clean = re.sub(r"<!([^>]*)>", "", raw)
        clean = clean.replace('<%>', '').replace('<$>', '')
        clean = re.sub(r"<[^>]*>", "", clean)
        # Strict word division, as in the study's pinned parser: only the
        # firm space '.' divides words; the uncertain space ',' is a
        # separation point inside a word and is removed. (The desk's
        # general ZL parse splits on both; that difference is why a first
        # pass here lost 95 pairs on the word-count check.)
        toks = [primary(t.strip()).replace(",", "")
                for t in re.split(r"\.", clean) if t.strip()]
        pages[page].append(dict(no=no, raw=raw.strip(), toks=toks,
                                para_start=raw.strip().startswith("<%>"),
                                para_end=raw.strip().endswith("<$>")))
    for p in pages:
        pages[p].sort(key=lambda d: d["no"])
    return pages


def load_allen():
    words = {}   # (page, locus_no) -> {word_no: row}
    with open(GM / "words.tsv") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["page"] not in PAGES:
                continue
            loc = int(row["locus"].split(".")[1])
            words.setdefault((row["page"], loc), {})[int(row["word"])] = row
    letters = defaultdict(list)  # word_id -> letter rows
    with open(GM / "letters.tsv") as fh:
        for row in csv.DictReader(fh, delimiter="\t"):
            if row["word_id"].split(".")[0] not in PAGES:
                continue
            letters[row["word_id"]].append(row)
    return words, letters


def aword(row):
    return row["reading"].replace(" ", "").replace("+", "")


def build_sites():
    zl = parse_zl()
    words, letters = load_allen()
    rej = Counter()
    cand = []       # accepted pairs before the small-page cut
    for page in PAGES:
        loci = zl[page]
        for idx, loc in enumerate(loci):
            if not loc["para_start"] or idx == 0:
                continue
            upper = loci[idx - 1]
            if loc["no"] - upper["no"] != 1 or not upper["para_end"]:
                rej["intervening_or_unclosed"] += 1
                continue
            up = words.get((page, upper["no"]), {})
            lo = words.get((page, loc["no"]), {})
            if (len(up) < 3 or len(lo) < 5 or 1 not in up or 1 not in lo
                    or max(up) != len(upper["toks"])):
                rej["missing_boxes"] += 1
                continue
            last = up[max(up)]
            if float(last["ink_x1"]) != max(float(r["ink_x1"]) for r in up.values()):
                rej["not_rightmost"] += 1
                continue
            if not upper["toks"] or upper["toks"][-1] != aword(last):
                rej["uncertain_endpoint"] += 1
                continue
            xstart_up = float(up[1]["ink_x0"])
            xstart_lo = float(lo[1]["ink_x0"])
            mid_up = float(np.median([(float(r["ink_y0"]) + float(r["ink_y1"])) / 2
                                      for r in up.values()]))
            mid_lo = float(np.median([(float(r["ink_y0"]) + float(r["ink_y1"])) / 2
                                      for r in lo.values()]))
            if abs(xstart_up - xstart_lo) > 120 or not 32 <= mid_lo - mid_up <= 120:
                rej["line_geometry"] += 1
                continue
            cand.append(dict(page=page, bifolium=BIFOLIUM[page],
                             upper_no=upper["no"], lower_no=loc["no"],
                             endpoint=float(last["ink_x1"]),
                             xstart_lo=xstart_lo, lower_toks=loc["toks"]))
    per_page = Counter(c["page"] for c in cand)
    pairs, sites = [], []
    lost = Counter()
    for c in cand:
        if per_page[c["page"]] < 4:
            rej["small_page"] += 1
            continue
        pairs.append(c)
        lo = words[(c["page"], c["lower_no"])]
        for j, w in enumerate(c["lower_toks"], 1):
            if j == 1 or not w:
                continue
            if sum(1 for ch in w if ch in SIGNS) != 1:
                continue
            if re.search(r"c[kptf]h", w):
                continue
            arow = lo.get(j)
            if arow is None or aword(arow) != w:
                lost["missing_word"] += 1
                continue
            pieces = sorted(letters.get(arow["word_id"], []),
                            key=lambda q: int(q["letter"]))
            if "".join(q["eva"] for q in pieces).replace("+", "") != w:
                lost["reading"] += 1
                continue
            hit = [q for q in pieces if q["eva"] in SIGNS]
            if len(hit) != 1:
                lost["letter"] += 1
                continue
            q = hit[0]
            if (not q["pixels"] or int(q["pixels"]) <= 0
                    or any(not q[k] for k in ("x0", "y0", "x1", "y1"))):
                lost["empty"] += 1
                continue
            x0, x1 = int(q["x0"]), int(q["x1"])
            y0, y1 = int(q["y0"]), int(q["y1"])
            if x0 >= x1 or y0 >= y1:
                lost["empty"] += 1
                continue
            mx = (x0 + x1) / 2
            if mx < c["xstart_lo"] + 80:
                lost["left"] += 1
                continue
            sites.append(dict(page=c["page"], bifolium=c["bifolium"],
                              lower_no=c["lower_no"], sign=q["eva"],
                              pf=1 if q["eva"] in "pf" else 0,
                              cx=mx, height=y1 - y0,
                              word_id=arow["word_id"], trust=q["trust"]))
    diag = dict(rejections=dict(rej), sign_losses=dict(lost),
                pairs=len(pairs), lines_with_signs=len(
                    {(s["page"], s["lower_no"]) for s in sites}),
                signs=len(sites))
    return sites, pairs, diag


def classify(d):
    if d <= -BAND:
        return -1
    if d >= BAND:
        return 1
    return 0


def prepare(sites, pairs):
    """Attach S, W and centred outcomes (pf_c, h_c) to each site."""
    pool = defaultdict(list)
    endpoint = {}
    for pr in pairs:
        pool[pr["page"]].append(pr["endpoint"])
        endpoint[(pr["page"], pr["lower_no"])] = pr["endpoint"]
    by_page = defaultdict(list)
    for s in sites:
        by_page[s["page"]].append(s)
    for page, ss in by_page.items():
        by_line = defaultdict(list)
        for s in ss:
            by_line[s["lower_no"]].append(s)
        for ls in by_line.values():
            m = float(np.mean([s["pf"] for s in ls]))
            for s in ls:
                s["pf_c"] = s["pf"] - m
        by_sign = defaultdict(list)
        for s in ss:
            s["lh"] = math.log(s["height"])
            by_sign[s["sign"]].append(s)
        for gs in by_sign.values():
            m = float(np.mean([s["lh"] for s in gs]))
            for s in gs:
                s["h_c"] = s["lh"] - m
        for ls in by_line.values():
            m = float(np.mean([s["h_c"] for s in ls]))
            for s in ls:
                s["h_c"] -= m
        for s in ss:
            s["S_obs"] = classify(s["cx"] - endpoint[(page, s["lower_no"])])
            s["W"] = s["S_obs"] - float(np.mean(
                [classify(s["cx"] - e) for e in pool[page]]))
    return by_page


def shuffle_test(sites, pairs, rng):
    endpoint = {(pr["page"], pr["lower_no"]): pr["endpoint"] for pr in pairs}
    pages = sorted({pr["page"] for pr in pairs})
    pools = {p: [endpoint[(p, ln)] for ln in
                 sorted({pr["lower_no"] for pr in pairs if pr["page"] == p})]
             for p in pages}
    page_lines = {p: sorted({pr["lower_no"] for pr in pairs if pr["page"] == p})
                  for p in pages}
    page_sites = {p: [s for s in sites if s["page"] == p] for p in pages}
    exp_s = {id(s): float(np.mean([classify(s["cx"] - e) for e in pools[s["page"]]]))
             for s in sites}
    t_c = t_h = 0.0
    for s in sites:
        w = classify(s["cx"] - endpoint[(s["page"], s["lower_no"])]) - exp_s[id(s)]
        t_c += w * s["pf_c"]
        t_h += w * s["h_c"]
    ge_c = ge_h = 0
    for _ in range(N_SHUFFLE):
        tc = th = 0.0
        for p in pages:
            assign = dict(zip(page_lines[p], rng.permutation(pools[p])))
            for s in page_sites[p]:
                w = classify(s["cx"] - assign[s["lower_no"]]) - exp_s[id(s)]
                tc += w * s["pf_c"]
                th += w * s["h_c"]
        ge_c += tc >= t_c - TOL
        ge_h += th >= t_h - TOL
    return (t_c, ge_c, (ge_c + 1) / (N_SHUFFLE + 1),
            t_h, ge_h, (ge_h + 1) / (N_SHUFFLE + 1))


def main():
    sites, pairs, diag = build_sites()
    by_page = prepare(sites, pairs)
    counts = {-1: [0, 0], 0: [0, 0], 1: [0, 0]}
    for ss in by_page.values():
        for s in ss:
            counts[s["S_obs"]][0] += s["pf"]
            counts[s["S_obs"]][1] += 1
    rng = np.random.default_rng(SEED)
    res = shuffle_test(sites, pairs, rng)
    page_contrib = {p: float(sum(s["W"] * s["pf_c"] for s in ss))
                    for p, ss in sorted(by_page.items())}
    bif_contrib = defaultdict(float)
    for p, v in page_contrib.items():
        bif_contrib[BIFOLIUM[p]] += v
    results = dict(
        diagnostics=diag,
        raw={str(k): dict(pf=v[0], n=v[1],
                          pct=round(100.0 * v[0] / v[1], 1) if v[1] else None)
             for k, v in counts.items()},
        T_choice=res[0], shuffle_ge_choice=res[1], p_choice=res[2],
        T_height=res[3], shuffle_ge_height=res[4], p_height=res[5],
        page_contributions_choice={k: round(v, 3) for k, v in page_contrib.items()},
        pages_positive_choice=int(sum(1 for v in page_contrib.values() if v > 0)),
        bifolium_contributions_choice={str(k): round(v, 3)
                                       for k, v in sorted(bif_contrib.items())},
        bifolia_positive_choice=int(sum(1 for v in bif_contrib.values() if v > 0)),
        leave_one_bifolium_out_min_choice=round(
            min(res[0] - v for v in bif_contrib.values()), 3))
    (OUT / "results.json").write_text(json.dumps(results, indent=1))
    with open(OUT / "sites.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["page", "bifolium", "lower_no",
                                           "sign", "pf", "cx", "height",
                                           "word_id", "trust"])
        w.writeheader()
        for s in sites:
            w.writerow({k: s[k] for k in w.fieldnames})
    with open(OUT / "pairs.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["page", "bifolium", "upper_no",
                                           "lower_no", "endpoint"])
        w.writeheader()
        for pr in pairs:
            w.writerow({k: pr[k] for k in w.fieldnames})
    print(json.dumps(results, indent=1))


if __name__ == "__main__":
    main()
