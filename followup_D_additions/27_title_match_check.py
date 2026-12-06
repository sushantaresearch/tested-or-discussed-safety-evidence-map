#!/usr/bin/env python3
"""Post hoc (6 December 2026): does the extracted full text of each of the 318 empirical studies belong to the record it is filed
under? For each study, the share of the record title's content words (stop words and words of 1-2 letters dropped) that occur in
the first 400 words of the extracted text; a study under 0.6 is checked in its first 1,500 words. Needs the extracted texts
(ft_recode_input.jsonl), which stay on the author's PC and are not deposited.
Usage: python 27_title_match_check.py [folder with ft_recode_input.jsonl and ft_recode_key.csv]"""
import csv, json, os, re, sys
F = (sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.abspath(__file__))).rstrip("/\\") + "/"
recs = {r["id"]: r["text"] for r in map(json.loads, open(F + "ft_recode_input.jsonl", encoding="utf-8"))}
key = list(csv.DictReader(open(F + "ft_recode_key.csv", encoding="utf-8-sig")))
STOP = set("a an the of and or in on for to with by from as at is are be its their using use via based study studies analysis toward towards into versus vs".split())
toks = lambda s: [w for w in re.findall(r"[a-z0-9]+", s.lower()) if w not in STOP and len(w) > 2]
def src(f):
    return "OpenAlex" if re.search(r"_W\d+\.pdf$", f) else "PMC" if "PMC" in f else "arXiv" if "arXiv" in f else "ACL" if "ACL" in f else "other"
by = {}
low = []
for r in key:
    words = recs[r["qid"]].split()
    t = toks(r["title"])
    frac = sum(w in " ".join(words[:400]).lower() for w in t) / max(1, len(t))
    s = src(r["file"])
    by.setdefault(s, []).append(frac)
    if frac < 0.6:
        frac2 = sum(w in " ".join(words[:1500]).lower() for w in t) / max(1, len(t))
        low.append((r["qid"], s, round(frac, 2), round(frac2, 2), r["title"]))
for s, v in sorted(by.items()):
    print("%-9s studies %3d | mean share of title words in first 400 words %.3f | minimum %.2f | all 1.0: %s" % (s, len(v), sum(v) / len(v), min(v), all(x == 1 for x in v)))
print("under 0.6 in the first 400 words (then share in the first 1,500 words):")
for x in low:
    print("  ", x)
