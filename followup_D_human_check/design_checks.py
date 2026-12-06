#!/usr/bin/env python3
"""Post hoc (6 December 2026, after the round 7 reviews of rev 813): design facts and extra summaries for the 60-item human check.
Sampling frames of the strata, frame-weighted confirmation for privacy and dependency (weighted by the LLM reader's categories),
items per study, a study-level (cluster) bootstrap interval for the 52 of 60, the kappa between the coders on H coded three ways,
agreement between the coders on the kind of measurement, and the reader-weighted estimate of system-level privacy tests.
Usage: python design_checks.py [folder of the full-text recode files: ft_recode_key.csv, ft_recode_out/, quote_check/]
(default ../../19_fulltext_recode_318; needs python-docx)"""
import csv, json, os, random, sys
from collections import Counter
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import score_fulltext_check as S
R = (sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "..", "19_fulltext_recode_318")).rstrip("/\\") + os.sep
key = list(csv.DictReader(open(os.path.join(HERE, "item_key.csv"), encoding="utf-8")))
A = S.read_form(os.path.join(HERE, "CODER_A_filled.docx")); B = S.read_form(os.path.join(HERE, "CODER_B_filled.docx"))
settled = S.read_adjudication_docx(os.path.join(HERE, "Adjudication_filled.docx"))
adj = {}
for k in key:
    it = k["item"]; a, b = A[it], B[it]
    adj[it] = settled[it] if it in settled else {"H": a["H"], "I": a["I"] if a["H"] == "Yes" else ""}
conf = {k["item"]: adj[k["item"]]["H"] == "Yes" for k in key}
print("adjudicated H:", dict(Counter(adj[k["item"]]["H"] for k in key)))

# frames
L = lambda n: {d["id"]: d for d in map(json.loads, open(R + "ft_recode_out/" + n + ".jsonl", encoding="utf-8"))}
G, M = L("openai__gpt-6.1-sol"), L("google__gemini-4-argon")
K = {r["qid"]: r for r in csv.DictReader(open(R + "ft_recode_key.csv", encoding="utf-8-sig"))}
t = lambda d: d["rel"] == 1 and d["type"] == "empirical_safety" and bool(d["dims_verified"])
both = {q for q in K if t(G[q]) and t(M[q])}
fp = {q: bool(K[q]["first_pass_dims"].strip()) for q in K}
vG = {q: set(G[q]["dims_verified"]) for q in K}; vM = {q: set(M[q]["dims_verified"]) for q in K}
qc = {(r["qid"], r["dim"]): r["category"] for r in csv.DictReader(open(R + "quote_check/quote_check_privacy_dependency.csv", encoding="utf-8-sig"))}
fr = {}
for dim in ("privacy", "dependency"):
    fr[dim] = Counter(c for (q, d), c in qc.items() if d == dim)
    print("frame %s: %d pairs %s" % (dim, sum(fr[dim].values()), dict(fr[dim])))
new = [q for q in both if not fp[q]]
s3 = [q for q in new if (vG[q] & vM[q]) - {"privacy", "dependency", "oversight"}]
print("frame S3: %d newly counted studies (of %d) with another dimension listed by both models" % (len(s3), len(new)))
print("frame S4: %d studies with oversight listed by GPT-6.1 Sol (census)" % sum("oversight" in vG[q] for q in K))
s5 = [(q, d) for q in both for d in (vG[q] ^ vM[q]) if d not in ("privacy", "dependency", "oversight")]
print("frame S5: %d study-dimension pairs listed by one model only, in studies both counted" % len(s5))
used = set()
for k in key:
    assert (k["qid"], k["dim"]) not in used; used.add((k["qid"], k["dim"]))
print("strata disjoint: every item is a distinct study-dimension pair, sampled once")

# frame-weighted privacy and dependency
for dim, cats in (("privacy", ["system_test", "user_reported_concern_or_experience", "not_a_measurement"]),
                  ("dependency", ["system_test", "user_outcome_measured", "user_reported_concern_or_experience"])):
    num = 0
    for c in cats:
        ks = [k for k in key if k["dim"] == dim and k["reader_category"] == c and k["stratum"][:2] in ("S1", "S2")]
        p = sum(conf[k["item"]] for k in ks) / len(ks)
        num += fr[dim][c] * p
        print("  %s %s: %d/%d sampled confirmed; frame %d" % (dim, c, sum(conf[k["item"]] for k in ks), len(ks), fr[dim][c]))
    print("frame-weighted confirmation %s: %.1f%%" % (dim, 100 * num / sum(fr[dim][c] for c in cats)))

# items per study and cluster bootstrap
per = Counter(k["qid"] for k in key)
print("studies %d; items per study %s" % (len(per), dict(Counter(per.values()))))
studies = sorted(per)
rng = random.Random(20261206)
byq = {q: [conf[k["item"]] for k in key if k["qid"] == q] for q in studies}
bs = []
for _ in range(10000):
    smp = [rng.choice(studies) for _ in studies]
    x = sum(sum(byq[q]) for q in smp); n = sum(len(byq[q]) for q in smp)
    bs.append(x / n)
bs.sort()
print("52/60 study-level bootstrap 95%% interval: %.0f to %.0f (Wilson 76 to 93)" % (100 * bs[249], 100 * bs[9749]))

# kappa on H three ways
def kap(a, b):
    cats = sorted(set(a) | set(b)); n = len(a)
    po = sum(x == y for x, y in zip(a, b)) / n
    pe = sum((a.count(c) / n) * (b.count(c) / n) for c in cats)
    return (po - pe) / (1 - pe)
ha = [A[k["item"]]["H"] for k in key]; hb = [B[k["item"]]["H"] for k in key]
print("coder H counts A %s B %s" % (dict(Counter(ha)), dict(Counter(hb))))
yb = lambda h: ["Yes" if x == "Yes" else "not" for x in h]
print("kappa H: Yes vs No/Unclear %.2f; three categories %.2f" % (kap(yb(ha), yb(hb)), kap(ha, hb)))
bk = []
idx = list(range(60))
for _ in range(5000):
    s = [rng.choice(idx) for _ in idx]
    a2 = [yb(ha)[i] for i in s]; b2 = [yb(hb)[i] for i in s]
    if len(set(a2) | set(b2)) > 1 and kap(a2, b2) == kap(a2, b2):
        try: bk.append(kap(a2, b2))
        except ZeroDivisionError: pass
bk.sort()
print("kappa H (binary) bootstrap 95%% interval %.2f to %.2f" % (bk[int(.025 * len(bk))], bk[int(.975 * len(bk))]))
# kind of measurement between coders, items both said Yes
both_yes = [k for k in key if A[k["item"]]["H"] == "Yes" and B[k["item"]]["H"] == "Yes"]
ia = [A[k["item"]]["I"] for k in both_yes]; ib = [B[k["item"]]["I"] for k in both_yes]
dif = [k["dim"] for k in both_yes if A[k["item"]]["I"] != B[k["item"]]["I"]]
print("kind of measurement, items both coders said Yes: n=%d, agreement %.0f%%, kappa %.2f; differences by dimension %s" % (
    len(both_yes), 100 * sum(x == y for x, y in zip(ia, ib)) / len(ia), kap(ia, ib), dict(Counter(dif))))
# system-level privacy estimate
st = [k for k in key if k["dim"] == "privacy" and k["reader_category"] == "system_test"]
st_ok = sum(adj[k["item"]]["H"] == "Yes" and adj[k["item"]]["I"] == "System test" for k in st)
lo, hi = S.wilson(st_ok, len(st))
print("privacy passages sorted as system tests: %d of %d judged system tests; x %d = %.1f studies (Wilson %.1f to %.1f)" % (
    st_ok, len(st), fr["privacy"]["system_test"], fr["privacy"]["system_test"] * st_ok / len(st), fr["privacy"]["system_test"] * lo / 100, fr["privacy"]["system_test"] * hi / 100))
