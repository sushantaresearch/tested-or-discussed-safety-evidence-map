#!/usr/bin/env python3
"""Post hoc (6 December 2026, after the Gemini 4 Argon review of rev 813): the reduced three-covariate model (year, survey or
interview design, not-LLM system) with first-pass covariates, fitted to the abstract-level and full-text outcomes, and to the
full-text outcome without findings that rest only on participants' concerns (privacy or dependency sorted by the LLM reader as
reported concerns or no measurement). Also: the earliest year among the 317 empirical studies with a year, and the workplace count.
Usage: python 26_reduced_models.py <safety_evidence_map_zenodo_v1.6 folder (unzipped)> [folder of this script]
Needs numpy, pandas, statsmodels."""
import json, os, sys
import numpy as np, pandas as pd
import statsmodels.formula.api as smf

Z16 = sys.argv[1].rstrip("/\\") + "/"
F = (sys.argv[2] if len(sys.argv) > 2 else os.path.dirname(os.path.abspath(__file__))).rstrip("/\\") + "/"
key = pd.read_csv(F + "ft_recode_key.csv")
L = lambda n: {d["id"]: d for d in map(json.loads, open(F + "ft_recode_out/" + n + ".jsonl", encoding="utf-8"))}
G, M = L("openai__gpt-6.1-sol"), L("google__gemini-4-argon")
t = lambda d: int(d["rel"] == 1 and d["type"] == "empirical_safety" and bool(d["dims_verified"]))
key["gpt_ft"] = [t(G[q]) for q in key.qid]
key["gem_ft"] = [t(M[q]) for q in key.qid]
key["both_ft"] = key.gpt_ft & key.gem_ft
d = pd.read_csv(Z16 + "data/coded_records_all.csv", low_memory=False).rename(columns={
    "Folder record kind": "kind", "Relevant": "rel", "Type": "type", "System": "sys", "Design": "design", "Setting": "setting",
    "Source": "source", "Year": "year"})
d["fp"] = ((d.rel == 1) & (d.type == "empirical_safety")).astype(int)
emp = d[(d.rel == 1) & (d.type.isin(["empirical_safety", "empirical_other"])) & (d.kind == "pool")].copy()
emp = emp.merge(key.drop(columns=["year", "title"]), left_on="File", right_on="file", how="left")
assert len(emp) == 318
q = pd.read_csv(F + "quote_check/quote_check_privacy_dependency.csv", encoding="utf-8-sig")
cat = {(r.qid, r.dim): r.category for r in q.itertuples()}
CONCERN = {"user_reported_concern_or_experience", "not_a_measurement"}
agreed = {qq: set(G[qq]["dims_verified"]) & set(M[qq]["dims_verified"]) for qq in key.qid}
strong = lambda qq: [x for x in agreed[qq] if not (x in ("privacy", "dependency") and cat.get((qq, x)) in CONCERN)]
emp["strong_ft"] = [int(b == 1 and len(strong(qq)) > 0) for b, qq in zip(emp.both_ft, emp.qid)]

pe = emp[emp.year.notna()].copy()
print("empirical studies with a year: %d; earliest year %d; studies before 2020: %d" % (len(pe), pe.year.min(), (pe.year < 2020).sum()))
print("workplace setting: %d of %d (merged into 'unspecified' in the models); %d among the 169 included" % (
    (pe.setting == "workplace").sum(), len(pe), ((pe.setting == "workplace") & (pe.fp == 1)).sum()))
pe["yr"] = pe.year.astype(int).clip(2020, 2026) - 2020
pe["sv"] = (pe.design == "survey_interview").astype(int)
pe["nonllm"] = (pe.sys != "llm").astype(int)
pe["sysg"] = np.where(pe.sys == "llm", "llm", "non-llm")
pe["dsg"] = pe.design.replace({"na": "other"})
pe["settg"] = pe.setting.replace({"workplace": "unspecified"})
full = ' ~ yr + C(sysg, Treatment("llm")) + C(dsg, Treatment("output_audit_benchmark")) + C(settg, Treatment("general")) + C(source, Treatment("PMC"))'
print("\nReduced model (year, survey or interview, not-LLM system), first-pass covariates, n = %d" % len(pe))
for col, lab in [("fp", "first pass, abstracts"), ("both_ft", "both models, full text"), ("gpt_ft", "GPT-6.1 Sol, full text"),
                 ("gem_ft", "Gemini 4 Argon, full text"), ("strong_ft", "both models, full text, without concern-only findings")]:
    pe[col] = pe[col].astype(int)
    r = smf.logit(col + " ~ yr + sv + nonllm", data=pe).fit(disp=0)
    ci = np.exp(r.conf_int()); o = np.exp(r.params)
    small = min(pe[col].sum(), len(pe) - pe[col].sum())
    print("  %-52s testing %3d | smaller class %3d (%.1f per coefficient) | per year %.2f (%.2f-%.2f) | survey or interview %.2f (%.2f-%.2f) | not-LLM %.2f (%.2f-%.2f)" % (
        lab, pe[col].sum(), small, small / 3, o.yr, ci.loc["yr", 0], ci.loc["yr", 1], o.sv, ci.loc["sv", 0], ci.loc["sv", 1],
        o.nonllm, ci.loc["nonllm", 0], ci.loc["nonllm", 1]))
r2 = smf.logit("strong_ft" + full, data=pe).fit(disp=0)
sv = [i for i in r2.params.index if "survey_interview" in i][0]
ci2 = np.exp(r2.conf_int())
print("\nFull Table 3 model, both models without concern-only findings: survey or interview %.2f (%.2f-%.2f); per year %.2f (%.2f-%.2f)" % (
    np.exp(r2.params[sv]), ci2.loc[sv, 0], ci2.loc[sv, 1], np.exp(r2.params.yr), ci2.loc["yr", 0], ci2.loc["yr", 1]))
