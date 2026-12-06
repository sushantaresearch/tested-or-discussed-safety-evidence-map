#!/usr/bin/env python3
"""Post hoc (7 December 2026, after the round 11 reviews of rev 1171): two extra summaries for the 60-item human check.
1. Kappa between the two coders on H (Yes against No or Unclear) with a study-level (cluster) bootstrap: the 54 studies are
   resampled with all their items, instead of the 60 items (6 studies contribute two items each).
2. Frame-weighted confirmation over all five strata and without the oversight stratum (S4): each stratum, and within privacy and
   dependency each LLM-reader category, is weighted by its frame size, with a stratified bootstrap 95% interval
   (items resampled within each stratum-by-category cell; the oversight census is not resampled).
Usage: python design_checks_r11.py [folder of the full-text recode files] (default ../../19_fulltext_recode_318; needs python-docx)
Reads the same files as design_checks.py (item_key.csv, the two filled forms and the adjudication form, all in the folder followup_D_human_check with score_fulltext_check.py)."""
import csv, json, os, random, sys
from collections import Counter, defaultdict
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_fulltext_check as S
R = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "19_fulltext_recode_318")).rstrip("/\\") + os.sep
key = list(csv.DictReader(open(os.path.join(HERE, "item_key.csv"), encoding="utf-8")))
A = S.read_form(os.path.join(HERE, "CODER_A_filled.docx")); B = S.read_form(os.path.join(HERE, "CODER_B_filled.docx"))
settled = S.read_adjudication_docx(os.path.join(HERE, "Adjudication_filled.docx"))
adj = {}
for k in key:
    it = k["item"]; a = A[it]
    adj[it] = settled[it] if it in settled else {"H": a["H"], "I": a["I"] if a["H"] == "Yes" else ""}
conf = {k["item"]: adj[k["item"]]["H"] == "Yes" for k in key}
print("confirmed (adjudicated H = Yes): %d of %d" % (sum(conf.values()), len(key)))
print("item_key columns:", list(key[0].keys()))

# 1. kappa with study-level bootstrap
def kap(a, b):
    cats = sorted(set(a) | set(b)); n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe)
yb = lambda h: "Yes" if h == "Yes" else "not"
pairs = defaultdict(list)
for k in key:
    pairs[k["qid"]].append((yb(A[k["item"]]["H"]), yb(B[k["item"]]["H"])))
studies = sorted(pairs)
allp = [p for q in studies for p in pairs[q]]
print("studies %d, items %d, kappa %.3f" % (len(studies), len(allp), kap([p[0] for p in allp], [p[1] for p in allp])))
rng = random.Random(20261207)
bk = []
for _ in range(5000):
    smp = [p for q in (rng.choice(studies) for _ in studies) for p in pairs[q]]
    a2 = [p[0] for p in smp]; b2 = [p[1] for p in smp]
    pe_ok = len(set(a2) | set(b2)) > 1
    if pe_ok:
        try: bk.append(kap(a2, b2))
        except ZeroDivisionError: pass
bk.sort()
print("kappa H (binary) study-level bootstrap 95%% interval %.2f to %.2f (%d usable resamples)" % (
    bk[int(.025 * len(bk))], bk[int(.975 * len(bk))], len(bk)))

# 2. frame-weighted confirmation, all strata and without oversight
L = lambda n: {d["id"]: d for d in map(json.loads, open(R + "ft_recode_out/" + n + ".jsonl", encoding="utf-8"))}
# frame sizes as printed by design_checks.py (design_checks_output.txt)
frames = {("privacy", "system_test"): 12, ("privacy", "user_reported_concern_or_experience"): 55, ("privacy", "not_a_measurement"): 1,
          ("dependency", "system_test"): 12, ("dependency", "user_outcome_measured"): 19, ("dependency", "user_reported_concern_or_experience"): 31,
          ("S3", ""): 40, ("S4", ""): 12, ("S5", ""): 76}
def cell(k):
    s = k["stratum"]
    if s.startswith("S1"): return ("privacy", k["reader_category"])
    if s.startswith("S2"): return ("dependency", k["reader_category"])
    return (s[:2], "")
cells = defaultdict(list)
for k in key:
    cells[cell(k)].append(conf[k["item"]])
print("cells:", {c: "%d/%d" % (sum(v), len(v)) for c, v in sorted(cells.items())})
def west(cl, skip_s4):
    num = den = 0.0
    for c, n in frames.items():
        if skip_s4 and c[0] == "S4": continue
        v = cl[c]; num += n * sum(v) / len(v); den += n
    return num / den
for skip in (False, True):
    est = west(cells, skip)
    bs = []
    for _ in range(5000):
        cl2 = {c: (v if c[0] == "S4" else [rng.choice(v) for _ in v]) for c, v in cells.items()}
        bs.append(west(cl2, skip))
    bs.sort()
    unw = [conf[k["item"]] for k in key if not (skip and cell(k)[0] == "S4")]
    print("%s: unweighted %d/%d = %.1f%%; frame-weighted %.1f%% (stratified bootstrap 95%% interval %.1f to %.1f)" % (
        "without oversight" if skip else "all strata", sum(unw), len(unw), 100 * sum(unw) / len(unw), 100 * est,
        100 * bs[int(.025 * len(bs))], 100 * bs[int(.975 * len(bs))]))
