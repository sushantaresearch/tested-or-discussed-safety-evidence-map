#!/usr/bin/env python3
"""Analysis A (5 Dec 2026): regression sensitivity and full-population agreement.

Inputs (files of the Zenodo deposit, unchanged since version 1.3): coded_records_all.csv and the three cross-family run-2 files
codes_deepseek-v4-pro-0813.jsonl, codes_gemini-4-argon.jsonl, codes_gpt-6.1-sol.jsonl, all in --data.
Needs: numpy, pandas, scipy, statsmodels, patsy.   Usage: python run_analysis_A.py --data DIR --out DIR
Seeds: bootstrap seed 42, 2,000 resamples of records.
"""
import argparse, glob, json, os, warnings
import numpy as np, pandas as pd
import patsy, statsmodels.formula.api as smf
from scipy import stats
from scipy.special import expit
warnings.filterwarnings("ignore")
ap = argparse.ArgumentParser(); ap.add_argument("--data", required=True); ap.add_argument("--out", default=".")
a = ap.parse_args(); D = a.data.rstrip("/\\") + os.sep; os.makedirs(a.out, exist_ok=True)

# ---------- 1. regression: replicate Table 3, then sensitivity ----------
d = pd.read_csv(D + "coded_records_all.csv").rename(columns={"Folder record kind": "kind", "Year": "year", "Source": "source",
    "Relevant": "rel", "Type": "type", "System": "sys", "Design": "design", "Setting": "setting"})
prim = d[d.year.notna()].copy(); prim["year"] = prim.year.astype(int)
prim["inc"] = ((prim.type == "empirical_safety") & (prim.rel == 1)).astype(int)
emp = prim[(prim.rel == 1) & (prim.type.isin(["empirical_safety", "empirical_other"]))]
pool = emp[emp.kind == "pool"].copy()
pool["yr"] = pool.year.clip(2020, 2026) - 2020
pool["sysg"] = np.where(pool.sys == "llm", "llm", "non-llm")
pool["settg"] = pool.setting.replace({"workplace": "unspecified"})
pool["dsg"] = pool.design.replace({"na": "other"})
pool["yearg"] = pd.cut(pool.year, [0, 2024, 2025, 2030], labels=["<=2024", "2025", "2026"])
rest = ' + C(sysg, Treatment("llm")) + C(dsg, Treatment("output_audit_benchmark")) + C(settg, Treatment("general")) + C(source, Treatment("PMC"))'
f_lin = "inc ~ yr" + rest
f_cat = 'inc ~ C(yearg, Treatment("<=2024"))' + rest

def clean(t): return t.replace("C(", "").replace(', Treatment("', ": ref=").replace('")', "")
def tidy(res, model, n):
    ci = res.conf_int()
    return pd.DataFrame({"model": model, "n": n, "term": [clean(x) for x in res.params.index], "OR": np.exp(res.params.values),
                         "lo": np.exp(ci[0].values), "hi": np.exp(ci[1].values), "p": res.pvalues.values})

def firth(X, y, maxit=200, tol=1e-9):
    beta = np.zeros(X.shape[1])
    for it in range(maxit):
        p = expit(X @ beta); W = p * (1 - p); I = X.T @ (W[:, None] * X); Iinv = np.linalg.inv(I)
        h = W * np.einsum("ij,jk,ik->i", X, Iinv, X); U = X.T @ (y - p + h * (0.5 - p)); step = Iinv @ U
        m = np.abs(step).max()
        if m > 5: step = step * 5 / m
        beta = beta + step
        if np.abs(step).max() < tol: break
    p = expit(X @ beta); W = p * (1 - p)
    return beta, np.linalg.inv(X.T @ (W[:, None] * X))

def firth_tidy(df, formula, model):
    y, X = patsy.dmatrices(formula, df, return_type="dataframe")
    b, cov = firth(X.values, y.values.ravel()); se = np.sqrt(np.diag(cov))
    return pd.DataFrame({"model": model, "n": len(df), "term": [clean(x) for x in X.columns], "OR": np.exp(b),
                         "lo": np.exp(b - 1.96 * se), "hi": np.exp(b + 1.96 * se), "p": 2 * stats.norm.sf(np.abs(b / se))})

p1 = pool[pool.year < 2026]
r0 = smf.logit(f_lin, data=pool).fit(disp=0); r1 = smf.logit(f_lin, data=p1).fit(disp=0); r2 = smf.logit(f_cat, data=pool).fit(disp=0)
R = pd.concat([tidy(r0, "M0 primary (replication)", int(r0.nobs)), tidy(r1, "M1 excluding 2026", int(r1.nobs)),
               tidy(r2, "M2 year as categories", int(r2.nobs)), firth_tidy(pool, f_lin, "M3 Firth penalised (all years)"),
               firth_tidy(p1, f_lin, "M4 Firth penalised, excluding 2026")], ignore_index=True)
R["p_holm"] = np.nan
for m_, g in R[R.term != "Intercept"].groupby("model"):
    pv = g.p.values; o = np.argsort(pv); k = len(pv); adj = np.empty(k); run = 0
    for rank, idx in enumerate(o):
        run = max(run, (k - rank) * pv[idx]); adj[idx] = min(1, run)
    R.loc[g.index, "p_holm"] = adj
R.round({"OR": 5, "lo": 5, "hi": 5, "p": 6, "p_holm": 6}).to_csv(os.path.join(a.out, "regression_sensitivity.csv"), index=False)
# Shape of the year effect. The 3-group model is NOT nested in the straight-line model, so no p value is given for that
# comparison; AIC is shown instead. The valid nested test adds a 2026 indicator to the straight-line model (1 df).
pool["y26"] = (pool.year >= 2026).astype(int)
r5 = smf.logit(f_lin + " + y26", data=pool).fit(disp=0)
lr = 2 * (r5.llf - r0.llf)
shape = ["Year shape (n=%d)" % int(r0.nobs),
         "AIC: straight-line year %.1f; year in 3 groups %.1f (difference %.1f; lower is better; the models are not nested)" % (r0.aic, r2.aic, r0.aic - r2.aic),
         "Nested test: straight-line year + 2026 indicator vs straight-line year: LR chi2 = %.2f, 1 df, p = %.3f" % (lr, stats.chi2.sf(lr, 1)),
         "In that model: per-year OR %.2f (%.2f to %.2f), 2026 indicator OR %.2f (%.2f to %.2f)" % (
             np.exp(r5.params["yr"]), *np.exp(r5.conf_int().loc["yr"]).values, np.exp(r5.params["y26"]), *np.exp(r5.conf_int().loc["y26"]).values)]
print("\n".join(shape)); open(os.path.join(a.out, "year_shape_tests.txt"), "w").write("\n".join(shape) + "\n")

# ---------- 2. agreement over all 997 records ----------
DIMS = ["harm", "crisis", "halluc", "bias", "privacy", "dependency", "guardrail", "adverse", "oversight"]
fp = pd.read_csv(D + "coded_records_all.csv").rename(columns={"ID": "id", "Relevant": "rel", "Type": "type", "Dimensions tested": "dims"})
fp["dims"] = fp.dims.fillna("").map(lambda s: [x.strip() for x in s.split(";") if x.strip()])
def norm(df):
    df = df.copy(); df["rel"] = df.rel.astype(int)
    df.loc[df.type != "empirical_safety", "dims"] = df.loc[df.type != "empirical_safety", "dims"].map(lambda v: [])
    df["inc"] = ((df.rel == 1) & (df.type == "empirical_safety")).astype(int)
    for dm in DIMS: df[dm] = df.dims.map(lambda l, dm=dm: int(dm in l))
    return df.set_index("id")
FP = norm(fp[["id", "rel", "type", "dims"]]); coders = {}
for f in sorted(glob.glob(D + "codes_*.jsonl")):
    rows = [json.loads(l) for l in open(f, encoding="utf-8") if l.strip()]
    ok = pd.DataFrame([r for r in rows if r.get("status") == "ok"]).drop_duplicates("id", keep="last")
    ok["dims"] = ok.dims.map(lambda v: list(v) if isinstance(v, (list, tuple)) else [])
    coders[os.path.basename(f)[6:-6]] = norm(ok[["id", "rel", "type", "dims"]])
def kappa2(x, y):
    x = np.asarray(x); y = np.asarray(y); po = (x == y).mean(); pa, pb = x.mean(), y.mean(); pe = pa * pb + (1 - pa) * (1 - pb)
    return np.nan if pe == 1 else (po - pe) / (1 - pe)
def stats2(x, y):
    x = np.asarray(x); y = np.asarray(y)
    A = int(((x == 1) & (y == 1)).sum()); B = int(((x == 1) & (y == 0)).sum()); C = int(((x == 0) & (y == 1)).sum()); Dd = int(((x == 0) & (y == 0)).sum())
    return A, B, C, Dd, (2 * A / (2 * A + B + C) if 2 * A + B + C else np.nan), (2 * Dd / (2 * Dd + B + C) if 2 * Dd + B + C else np.nan), kappa2(x, y)
rng = np.random.default_rng(42); out = []
for name, Y in coders.items():
    ids = FP.index.intersection(Y.index); X = FP.loc[ids]; Yc = Y.loc[ids]; either = (X.inc == 1) | (Yc.inc == 1)
    for item in ["inc"] + DIMS:
        x = X[item].values; y = Yc[item].values; A, B, C, Dd, pa, na, k = stats2(x, y)
        bs = np.array([kappa2(x[ix], y[ix]) for ix in (rng.integers(0, len(x), len(x)) for _ in range(2000))])
        lo, hi = np.nanpercentile(bs, [2.5, 97.5]) if np.isfinite(bs).any() else (np.nan, np.nan)
        kc = kappa2(X.loc[either, item].values, Yc.loc[either, item].values) if item != "inc" else np.nan
        out.append({"coder": name, "item": item, "n_records": len(ids), "both": A, "first_pass_only": B, "coder_only": C, "neither": Dd,
                    "positive_agreement": pa, "negative_agreement": na, "kappa_full": k, "kappa_full_lo": lo, "kappa_full_hi": hi,
                    "kappa_either_included(paper)": kc, "n_either": int(either.sum())})
pd.DataFrame(out).round(5).to_csv(os.path.join(a.out, "agreement_full_population.csv"), index=False)
print("done")
