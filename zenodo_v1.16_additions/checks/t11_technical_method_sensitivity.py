"""Post hoc sensitivity check added after round 17 of the manuscript review (7 December 2026; exploratory, not registered).
Question: the empirical-study denominator leaves out papers that proposed a model and tested no safety dimension (coded 'technical method'),
while a paper that proposed a model and tested a safety dimension is an included empirical safety study. What happens to the headline share and to
the Table 3 model when the technical-method papers are added (as studies that did not test a safety dimension)?
Usage: python3 -I t11_technical_method_sensitivity.py <coded_records_all.csv> <excluded_key.csv> <deepseek_excluded_out.jsonl> <reader_readings_excluded_records.csv>
(the first from the main deposit, data/; the other three from followup_C_prescreen_excluded_records.zip, as for t7_all_empirical_corrected.py).
Needs numpy, pandas, statsmodels. Counts are computed from the data; nothing is typed in."""
import sys, json, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
import statsmodels.formula.api as smf
cod, key, jl, flg = sys.argv[1:5]
d = pd.read_csv(cod).rename(columns={'Folder record kind': 'kind', 'Relevant': 'rel', 'Type': 'type', 'System': 'sys', 'Design': 'design', 'Setting': 'setting', 'Source': 'source', 'Year': 'year'})
d['inc'] = ((d.rel == 1) & (d.type == 'empirical_safety')).astype(int)
emp = d[(d.rel == 1) & d.type.isin(['empirical_safety', 'empirical_other'])]
pool = emp[(emp.kind == 'pool') & emp.year.notna()].copy(); ctl = emp[emp.kind == 'control'].copy()
PROT = {'X0149', 'X0213', 'X0563'}   # the three protocols without results found after the analyses (recoded as other)
m = pd.DataFrame([json.loads(l) for l in open(jl) if l.strip()]).merge(pd.read_csv(key)[['id', 'kind', 'year', 'source']], on='id', how='left')
new = m[(m.kind == 'uncoded') & (m.rel.astype(int) == 1) & m.type.isin(['empirical_safety', 'empirical_other']) & ~m.id.isin(PROT)].copy()
fl = pd.read_csv(flg); col = [c for c in fl.columns if 'says' in c or c == 'reader_tested'][0]; conf = set(fl[fl[col].astype(float) == 1].id)
tp = d[(d.rel == 1) & (d.type == 'technical_method') & (d.kind == 'pool')]
tc = d[(d.rel == 1) & (d.type == 'technical_method') & (d.kind == 'control')]
tn = m[(m.kind == 'uncoded') & (m.rel.astype(int) == 1) & (m.type == 'technical_method')]
n_emp_pool = int(((emp.kind == 'pool')).sum())
print('coded empirical studies (pool) %d, of which %d tested; with a year %d' % (n_emp_pool, int(emp[emp.kind == 'pool'].inc.sum()), len(pool)))
print('technical-method papers: coded set %d, controls %d, pre-screen-excluded records coded later %d (total %d)' % (len(tp), len(tc), len(tn), len(tp) + len(tc) + len(tn)))
tested = int(pool.inc.sum()) + int(ctl.inc.sum()) + len(conf)
nemp = n_emp_pool + len(ctl) + len(new)
print('all empirical studies %d, tested %d (%.1f%%)' % (nemp, tested, 100 * tested / nemp))
print('coded set only: %d of %d (%.1f%%) -> with its technical-method papers: %d of %d (%.1f%%)' % (int(pool.inc.sum()), n_emp_pool, 100 * pool.inc.sum() / n_emp_pool, int(pool.inc.sum()), n_emp_pool + len(tp), 100 * pool.inc.sum() / (n_emp_pool + len(tp))))
nall = nemp + len(tp) + len(tc) + len(tn)
print('all empirical plus all technical-method papers: %d of %d (%.1f%%)' % (tested, nall, 100 * tested / nall))

def prep(df, inc, drop_na=False):
    df = df.copy(); df['inc'] = inc(df); df = df[df.year.notna()]
    df['yr'] = df.year.astype(float).astype(int).clip(2020, 2026) - 2020
    df['sysg'] = np.where(df['sys'] == 'llm', 'llm', 'non-llm')
    df['dsg'] = df.design if drop_na else df.design.replace({'na': 'other'})
    df['settg'] = df.setting.replace({'workplace': 'unspecified'})
    if drop_na: df = df[df.dsg != 'na']
    return df[['inc', 'yr', 'sysg', 'dsg', 'settg', 'source']]
F = 'inc ~ yr + C(sysg, Treatment("llm")) + C(dsg, Treatment("output_audit_benchmark")) + C(settg, Treatment("general")) + C(source, Treatment("PMC"))'
def fit(df, label):
    r = smf.logit(F, data=df).fit(disp=0); ci = r.conf_int()
    out = pd.DataFrame({'OR': np.exp(r.params), 'lo': np.exp(ci[0]), 'hi': np.exp(ci[1]), 'p': r.pvalues}).round(3)
    print('\n== %s: n=%d, events=%d ==' % (label, r.nobs, df.inc.sum())); print(out.drop('Intercept').to_string())
P = prep(pool, lambda x: x.inc)
fit(P, 'Table 3 primary model (check)')
zero = lambda x: pd.Series(0, index=x.index)
fit(pd.concat([P, prep(tp, zero, True)], ignore_index=True), 'Table 3 model plus the coded set technical-method papers that have a design code')
fit(pd.concat([P, prep(tp, zero)], ignore_index=True), 'same, technical-method papers with no design code put in the other design group')
CT = prep(ctl, lambda x: x.inc); N = prep(new, lambda x: x.id.isin(conf).astype(int))
A = pd.concat([P, CT, N], ignore_index=True)
fit(A, 'all empirical studies (check against the post hoc model of all empirical studies)')
fit(pd.concat([A, prep(tp, zero), prep(tc, zero), prep(tn, zero)], ignore_index=True), 'all empirical studies plus all technical-method papers (design none or unclear put in the other group)')
