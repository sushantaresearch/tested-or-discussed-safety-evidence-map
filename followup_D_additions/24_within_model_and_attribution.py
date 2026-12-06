#!/usr/bin/env python3
"""Post hoc checks of the full-text recode added after the round 4 outside review (6 December 2026).

1. Within-model comparison: each full-text model (GPT-6.1 Sol, Gemini 4 Argon) against its OWN abstract-level codes for the
   same 318 empirical studies (cross-family recoding, second run, 4 November 2026). Abstract and full-text runs differ in text,
   prompt (full text asked for verified quotes) and date, but not in model; the comparison with the first pass changes the model too.
   Paired 2x2 tables, exact McNemar tests and paired differences with Newcombe's hybrid-score 95% CI (method 10, Newcombe 1998).
2. The Table 3 model refitted with each model's abstract-level codes, beside the full-text refits, to see whether the
   survey-and-interview association changes within model when the text changes.
3. Study-level attribution of the studies newly counted on full text (both models; first pass not), using the LLM reader's
   sorting of the privacy and dependency quotes: studies whose only agreed dimensions are privacy or dependency findings that
   the reader sorted as participants' reported concerns (or no measurement); and the share of the 318 if those labels are removed.
4. Truncation: the share counted by both models among the 291 complete papers and the 27 papers cut at 12,000 words.
5. Tested versus discussed on full text: share of the 217 studies that both models counted, per agreed dimension, against the
   share of the 195 reviews and conceptual papers that discussed it (Newcombe-Wilson 95% CI for independent proportions; descriptive).

Usage: python 24_within_model_and_attribution.py <safety_evidence_map_zenodo_v1.6 folder (unzipped)> [folder of this script]
Needs numpy, pandas, scipy, statsmodels.
"""
import json, math, os, sys, warnings
import numpy as np, pandas as pd
import statsmodels.formula.api as smf
from scipy.stats import binomtest
warnings.filterwarnings("ignore")

Z16 = sys.argv[1].rstrip("/\\") + "/"
F = (sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))).rstrip("/\\") + "/"
z = 1.959963985


def wilson(x, n):
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def newcombe_paired(a, b, c, d):
    """Difference p2 - p1 for paired proportions, p1 = (a+b)/n (first rating yes), p2 = (a+c)/n (second rating yes).
    a = yes/yes, b = yes/no, c = no/yes, d = no/no. Newcombe (1998) method 10."""
    n = a + b + c + d
    p1, p2 = (a + b) / n, (a + c) / n
    l1, u1 = wilson(a + b, n); l2, u2 = wilson(a + c, n)
    num = (a * d - b * c)
    den = math.sqrt((a + b) * (c + d) * (a + c) * (b + d))
    phi = 0 if den == 0 or num == 0 else (num - n / 2 if num > n / 2 else 0) / den if num > 0 else num / den
    diff = p2 - p1
    dl = math.sqrt((p2 - l2) ** 2 - 2 * phi * (p2 - l2) * (u1 - p1) + (u1 - p1) ** 2)
    du = math.sqrt((u2 - p2) ** 2 - 2 * phi * (u2 - p2) * (p1 - l1) + (p1 - l1) ** 2)
    return diff, diff - dl, diff + du


def newcombe_indep(x1, n1, x2, n2):
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = wilson(x1, n1); l2, u2 = wilson(x2, n2)
    d = p1 - p2
    return d, d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2), d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)


# --- data -------------------------------------------------------------------------------------------------------------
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


A_gpt, A_gem = abs_codes("gpt-6.1-sol"), abs_codes("gemini-4-argon")
emp["gpt_abs"] = emp.ID.map(A_gpt)
emp["gem_abs"] = emp.ID.map(A_gem)
assert emp.gpt_abs.notna().all() and emp.gem_abs.notna().all()
emp["both_abs"] = emp.gpt_abs.astype(int) & emp.gem_abs.astype(int)

print("1. Within-model comparison on the same 318 empirical studies (abstract = cross-family run 2; full text = post hoc recode)")
print("   a = yes/yes, b = abstract yes / full text no, c = abstract no / full text yes, d = no/no")
for lab, ca, cf in [("first pass (Claude) vs both models, full text", "fp", "both_ft"),
                    ("GPT-6.1 Sol: abstract vs full text", "gpt_abs", "gpt_ft"),
                    ("Gemini 4 Argon: abstract vs full text", "gem_abs", "gem_ft"),
                    ("both models: abstract vs full text", "both_abs", "both_ft")]:
    x, y = emp[ca].astype(int), emp[cf].astype(int)
    a, b, c, dd = int(((x == 1) & (y == 1)).sum()), int(((x == 1) & (y == 0)).sum()), int(((x == 0) & (y == 1)).sum()), int(((x == 0) & (y == 0)).sum())
    p = binomtest(min(b, c), b + c, 0.5).pvalue if b + c else 1.0
    df, lo, hi = newcombe_paired(a, b, c, dd)
    print("  %-48s abstract %d (%.1f%%) -> full text %d (%.1f%%) | a %d b %d c %d d %d | exact McNemar P=%.2g | difference %+.1f pp (95%% CI %+.1f to %+.1f)" % (
        lab, a + b, 100 * (a + b) / 318, a + c, 100 * (a + c) / 318, a, b, c, dd, p, 100 * df, 100 * lo, 100 * hi))

print("\n2. Table 3 model with abstract-level and full-text outcomes, same model (n = 317 with a year; covariates from the first pass)")
pe = emp[emp.year.notna()].copy()
pe["yr"] = pe.year.astype(int).clip(2020, 2026) - 2020
pe["sysg"] = np.where(pe.sys == "llm", "llm", "non-llm")
pe["dsg"] = pe.design.replace({"na": "other"})
pe["settg"] = pe.setting.replace({"workplace": "unspecified"})
rhs = ' ~ yr + C(sysg, Treatment("llm")) + C(dsg, Treatment("output_audit_benchmark")) + C(settg, Treatment("general")) + C(source, Treatment("PMC"))'
for col, lab in [("fp", "first pass, abstracts"), ("gpt_abs", "GPT-6.1 Sol, abstracts"), ("gpt_ft", "GPT-6.1 Sol, full text"),
                 ("gem_abs", "Gemini 4 Argon, abstracts"), ("gem_ft", "Gemini 4 Argon, full text"),
                 ("both_abs", "both models, abstracts"), ("both_ft", "both models, full text")]:
    pe[col] = pe[col].astype(int)
    try:
        r = smf.logit(col + rhs, data=pe).fit(disp=0, maxiter=200)
        ci = np.exp(r.conf_int())
        sv = [i for i in r.params.index if "survey_interview" in i][0]
        print("  %-28s testing %3d | per year %.2f (%.2f-%.2f) | survey or interview %.2f (%.2f-%.2f)" % (
            lab, pe[col].sum(), np.exp(r.params["yr"]), ci.loc["yr", 0], ci.loc["yr", 1], np.exp(r.params[sv]), ci.loc[sv, 0], ci.loc[sv, 1]))
    except Exception as e:
        print("  %-28s fit failed: %s" % (lab, e))
for col, lab in [("gpt_abs", "GPT-6.1 Sol, abstracts"), ("gem_abs", "Gemini 4 Argon, abstracts")]:
    for dz in ["survey_interview", "output_audit_benchmark"]:
        s = emp[emp.design == dz]
        print("    %-26s %-24s n %3d | testing %d (%.0f%%)" % (lab, dz, len(s), s[col].sum(), 100 * s[col].mean()))

print("\n3. Study-level attribution of the full-text increase (both models), with the LLM reader's quote sorting")
q = pd.read_csv(F + "quote_check/quote_check_privacy_dependency.csv", encoding="utf-8-sig")
cat = {(r.qid, r.dim): r.category for r in q.itertuples()}
CONCERN = {"user_reported_concern_or_experience", "not_a_measurement"}


def strong_dims(row):
    """Agreed dimensions after removing privacy or dependency labels that the reader sorted as reported concerns or no measurement."""
    return [x for x in row.agreed if not (x in ("privacy", "dependency") and cat.get((row.qid, x)) in CONCERN)]


emp["strong"] = emp.apply(strong_dims, axis=1)
new = emp[(emp.both_ft == 1) & (emp.fp == 0)]
conc_only = new[new.strong.apply(len) == 0]
print("  newly counted by both models (first pass not): %d" % len(new))
print("  of these, counted only through privacy or dependency findings sorted as reported concerns or no measurement: %d" % len(conc_only))
print("  of these, with no agreed dimension at all (each model listed different dimensions): %d" % int((new.agreed.apply(len) == 0).sum()))
kept = emp[(emp.both_ft == 1) & (emp.strong.apply(len) > 0)]
lo, hi = wilson(len(kept), 318)
print("  both models, after removing concern-only privacy and dependency labels: %d of 318 (%.1f%%; Wilson 95%% CI %.1f to %.1f)" % (len(kept), 100 * len(kept) / 318, 100 * lo, 100 * hi))
lost_fp = emp[(emp.both_ft == 1) & (emp.fp == 1) & (emp.strong.apply(len) == 0)]
print("  first-pass inclusions that would no longer count on that rule: %d" % len(lost_fp))
nm = q[q.category == "not_a_measurement"]
for r in nm.itertuples():
    row = emp[emp.qid == r.qid].iloc[0]
    print("  'not a measurement' %s (%s): agreed dims %s; still counted after removal: %s" % (r.qid, r.dim, row.agreed, bool(strong_dims(row))))
for dz in ["survey_interview", "output_audit_benchmark"]:
    s = emp[emp.design == dz]
    k = s[(s.both_ft == 1) & (s.strong.apply(len) > 0)]
    print("  %-24s n %3d | both models %d (%.0f%%) | after removing concern-only labels %d (%.0f%%)" % (dz, len(s), s.both_ft.sum(), 100 * s.both_ft.mean(), len(k), 100 * len(k) / len(s)))

print("\n4. Truncation")
for lab, m in [("complete papers", emp.truncated == 0), ("cut at 12,000 words", emp.truncated == 1)]:
    s = emp[m]
    lo, hi = wilson(int(s.both_ft.sum()), len(s))
    print("  %-22s n %3d | both models %d (%.1f%%; 95%% CI %.1f to %.1f) | first pass %d (%.1f%%)" % (
        lab, len(s), s.both_ft.sum(), 100 * s.both_ft.mean(), 100 * lo, 100 * hi, s.fp.sum(), 100 * s.fp.mean()))

print("\n5. Tested (full text, both models, n = 217) versus discussed (195 reviews and conceptual papers); descriptive")
rv = d[(d.rel == 1) & (d.type.isin(["review", "conceptual_ethics"])) & (d.kind == "pool")]
assert len(rv) == 195, len(rv)
names = {"harm": "harmful output", "crisis": "crisis handling", "halluc": "hallucination", "bias": "bias", "privacy": "privacy",
         "dependency": "dependency", "guardrail": "guardrails", "adverse": "adverse events", "oversight": "human oversight"}
disc_col = rv["Dimensions discussed"].fillna("")
both = emp[emp.both_ft == 1]
for k, nm_ in names.items():
    x1 = int(both.agreed.apply(lambda a: k in a).sum())
    x2 = int(disc_col.str.contains(r"\b%s\b" % k).sum())
    df, lo, hi = newcombe_indep(x1, len(both), x2, len(rv))
    print("  %-16s tested %3d of %d (%.1f%%) | discussed %3d of %d (%.1f%%) | difference %+.1f pp (95%% CI %+.1f to %+.1f)" % (
        nm_, x1, len(both), 100 * x1 / len(both), x2, len(rv), 100 * x2 / len(rv), 100 * df, 100 * lo, 100 * hi))
sys_priv = sum(1 for r in both.itertuples() if "privacy" in r.agreed and cat.get((r.qid, "privacy")) == "system_test")
df, lo, hi = newcombe_indep(sys_priv, len(both), int(disc_col.str.contains(r"\bprivacy\b").sum()), len(rv))
print("  %-16s tested %3d of %d (%.1f%%) | difference from discussed %+.1f pp (95%% CI %+.1f to %+.1f)" % (
    "privacy, system", sys_priv, len(both), 100 * sys_priv / len(both), 100 * df, 100 * lo, 100 * hi))
