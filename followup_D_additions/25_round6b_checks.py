#!/usr/bin/env python3
"""Further post hoc checks added after the Gemini 4 Argon round 4 reviews of manuscript rev 747 (6 December 2026).

1. Cohen kappa for the within-model comparisons (each full-text model against its own abstract-level codes for the same 318
   empirical studies), with the 2x2 cells (a = yes/yes, b = abstract only, c = full text only, d = neither).
2. Of the 217 studies that both models counted as testing, how many had at least one dimension listed by both models.
3. Truncation: source, design and first-pass tier of the 27 papers cut at 12,000 words against the 291 complete papers.
4. Human check (Table 8): how much the Jeffreys prior moves the stratum-weighted estimates. Posterior means and 95% credible
   intervals of the first pass's sensitivity and of the missed studies under Jeffreys Beta(0.5, 0.5), uniform Beta(1, 1) and a
   near-Haldane Beta(0.01, 0.01) prior, from 40,000 draws (seed 20261206), for the three references.

Usage: python 25_round6b_checks.py <safety_evidence_map_zenodo_v1.6 folder (unzipped)> [folder of this script]
Needs numpy, pandas.
"""
import json, os, sys
import numpy as np, pandas as pd

Z16 = sys.argv[1].rstrip("/\\") + "/"
F = (sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))).rstrip("/\\") + "/"

key = pd.read_csv(F + "ft_recode_key.csv")
L = lambda n: {d["id"]: d for d in map(json.loads, open(F + "ft_recode_out/" + n + ".jsonl", encoding="utf-8"))}
G, M = L("openai__gpt-6.1-sol"), L("google__gemini-4-argon")
t = lambda d: int(d["rel"] == 1 and d["type"] == "empirical_safety" and bool(d["dims_verified"]))
key["gpt_ft"] = [t(G[q]) for q in key.qid]
key["gem_ft"] = [t(M[q]) for q in key.qid]
key["both_ft"] = key.gpt_ft & key.gem_ft
key["agreed"] = [sorted(set(G[q]["dims_verified"]) & set(M[q]["dims_verified"])) for q in key.qid]

d = pd.read_csv(Z16 + "data/coded_records_all.csv", low_memory=False).rename(columns={
    "Folder record kind": "kind", "Relevant": "rel", "Type": "type", "System": "sys", "Design": "design", "Setting": "setting",
    "Source": "source", "Year": "year"})
d["fp"] = ((d.rel == 1) & (d.type == "empirical_safety")).astype(int)
emp = d[(d.rel == 1) & (d.type.isin(["empirical_safety", "empirical_other"])) & (d.kind == "pool")].copy()
emp = emp.merge(key.drop(columns=["year", "title"]), left_on="File", right_on="file", how="left")
assert len(emp) == 318 and emp.gpt_ft.notna().all()


def abs_codes(model):
    out = {}
    for line in open(Z16 + "crossfamily/run2/codes_%s.jsonl" % model, encoding="utf-8"):
        r = json.loads(line)
        out[r["id"]] = int(r.get("status") == "ok" and r.get("rel") == 1 and r.get("type") == "empirical_safety" and bool(r.get("dims")))
    return out


emp["gpt_abs"] = emp.ID.map(abs_codes("gpt-6.1-sol")).astype(int)
emp["gem_abs"] = emp.ID.map(abs_codes("gemini-4-argon")).astype(int)
emp["both_abs"] = emp.gpt_abs & emp.gem_abs


def kappa2(x, y):
    n = len(x); po = (x == y).mean(); px, py = x.mean(), y.mean()
    pe = px * py + (1 - px) * (1 - py)
    return po, (po - pe) / (1 - pe)


print("1. Within-model agreement, abstract-level codes (cross-family run 2) against full-text codes, n = 318")
for lab, ca, cf in [("first pass vs both models, full text", "fp", "both_ft"), ("GPT-6.1 Sol", "gpt_abs", "gpt_ft"),
                    ("Gemini 4 Argon", "gem_abs", "gem_ft"), ("both models", "both_abs", "both_ft")]:
    x, y = emp[ca].astype(int), emp[cf].astype(int)
    a, b, c, dd = int(((x == 1) & (y == 1)).sum()), int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 1)).sum()), int(((x == 0) & (y == 0)).sum())
    po, k = kappa2(x, y)
    print("  %-38s a %3d b %3d c %3d d %3d | agreement %.1f%% | kappa %.2f" % (lab, a, b, c, dd, 100 * po, k))

print("\n2. Studies counted by both models")
both = emp[emp.both_ft == 1]
na = int((both.agreed.apply(len) > 0).sum())
print("  both models counted %d; with at least one dimension listed by both: %d (%.1f%% of 318); none shared: %d" % (
    len(both), na, 100 * na / 318, len(both) - na))
print("  mean agreed dimensions over the %d with any shared: %.2f; over all %d: %.2f" % (
    na, both.agreed.apply(len)[both.agreed.apply(len) > 0].mean(), len(both), both.agreed.apply(len).mean()))

print("\n3. Truncated (cut at 12,000 words) against complete papers")
for col in ["source", "design", "tier"]:
    tab = pd.crosstab(emp[col], emp.truncated, margins=True)
    print(tab.to_string())
    print()
tr = emp[emp.truncated == 1]
print("  truncated papers counted by both models: %d of %d; first pass included: %d; both models among first-pass inclusions %d of %d" % (
    tr.both_ft.sum(), len(tr), tr.fp.sum(), int(tr[tr.fp == 1].both_ft.sum()), int(tr.fp.sum())))
co = emp[emp.truncated == 0]
print("  complete papers counted by both models: %d of %d; first pass included: %d (%.1f%%)" % (co.both_ft.sum(), len(co), co.fp.sum(), 100 * co.fp.mean()))
print("  truncated papers not counted by both models:", ", ".join(tr[tr.both_ft == 0].qid))

print("\n4. Human check: prior sensitivity of the stratum-weighted estimates (Table 8 counts)")
N = {"inc": 169, "rel": 575, "nr": 198}
S = {"inc": 50, "rel": 30, "nr": 20}
refs = {"author": {"inc": 41, "rel": 2, "nr": 0}, "second coder": {"inc": 41, "rel": 1, "nr": 0},
        "adjudicated": {"inc": 45, "rel": 2, "nr": 0}}
rng = np.random.default_rng(20261206)
for prior_lab, a0 in [("Jeffreys Beta(0.5, 0.5)", 0.5), ("uniform Beta(1, 1)", 1.0), ("near-Haldane Beta(0.01, 0.01)", 0.01)]:
    print("  prior %s" % prior_lab)
    for rl, x in refs.items():
        draws = {s: rng.beta(x[s] + a0, S[s] - x[s] + a0, 40000) for s in N}
        tp = N["inc"] * draws["inc"]
        fn = N["rel"] * draws["rel"] + N["nr"] * draws["nr"]
        sens = tp / (tp + fn)
        q = lambda v: (np.mean(v), np.percentile(v, 2.5), np.percentile(v, 97.5))
        m_s, l_s, u_s = q(sens); m_f, l_f, u_f = q(fn); m_nr, _, u_nr = q(N["nr"] * draws["nr"])
        print("    %-13s sensitivity mean %.0f%% (95%% CrI %.0f to %.0f) | missed mean %.0f (%.0f to %.0f) | of which from the 198 not-relevant: mean %.1f (upper %.1f)" % (
            rl, 100 * m_s, 100 * l_s, 100 * u_s, m_f, l_f, u_f, m_nr, u_nr))
    point = {rl: (N["inc"] * x["inc"] / S["inc"], N["rel"] * x["rel"] / S["rel"]) for rl, x in refs.items()}
print("  point estimates (sample proportions):", {rl: "sensitivity %.0f%%, missed %.0f" % (100 * tp / (tp + fn), fn) for rl, (tp, fn) in point.items()})

print("\n5. Position of the cut in the truncated papers that both models did not count")
src = F + "ft_recode_input.jsonl"
if not os.path.exists(src):
    print("  skipped: ft_recode_input.jsonl (the extracted paper texts) is not deposited; on the author's PC it gives, for G016, G077,")
    print("  G235 and G236, a Discussion or Conclusion heading inside the kept 12,000 words (output_25_round6b_checks.txt).")
else:
    texts = {r["id"]: r["text"] for r in map(json.loads, open(src, encoding="utf-8"))}
    for q in tr[tr.both_ft == 0].qid:
        w = texts[q].split(); pos = {}
        for i, tok in enumerate(w):
            tt = tok.strip(".:0123456789")
            if tt in ("Results", "Discussion", "Conclusion", "Conclusions", "Limitations", "Findings"):
                pos.setdefault(tt, []).append(i)
        print("  %s kept %d words; first positions of section words: %s" % (q, len(w), {k: v[:4] for k, v in pos.items()}))
