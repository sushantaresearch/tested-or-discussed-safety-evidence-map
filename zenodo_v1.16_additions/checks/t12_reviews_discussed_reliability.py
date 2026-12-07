"""Post hoc (7 Dec 2026): reliability of the 'discussed' codes of the reviews and conceptual papers across model families, and a wider
interval for the number of system-level privacy tests.
Usage: python3 -I t12_reviews_discussed_reliability.py <coded_records_all.csv> <codes_deepseek.jsonl> <codes_gemini.jsonl> <codes_gpt.jsonl>
Part 1: for the reviews and conceptual papers of the primary coding (pool records, relevant, type review or conceptual_ethics), the share
that each model family coded as discussing privacy and human oversight, and Cohen's kappa against the primary coder (same record set).
Part 2: Jeffreys beta-binomial predictive interval for the number of system-level privacy tests among the 68 studies in which both models coded
privacy, when the 10 checked records (none a system test) are used for the other 56 instead of assuming zero."""
import sys, json, math
import numpy as np, pandas as pd
from scipy import stats
d = pd.read_csv(sys.argv[1]).rename(columns={'Folder record kind': 'kind', 'Relevant': 'rel', 'Type': 'type'})
d['D'] = d['Dimensions discussed'].fillna('').map(lambda s: set(x.strip() for x in str(s).replace(';', ',').split(',') if x.strip()))
rv = d[(d.kind == 'pool') & (d.rel == 1) & d.type.isin(['review', 'conceptual_ethics'])]
ids = list(rv.ID); print('reviews and conceptual papers (primary coding):', len(ids))
def load(p):
    out = {}
    for line in open(p, encoding='utf-8'):
        r = json.loads(line)
        if r.get('status') == 'ok': out[r['id']] = set(r.get('dims_discussed') or [])
    return out
def kappa(a, b):
    a = np.array(a, int); b = np.array(b, int); po = (a == b).mean(); pe = a.mean() * b.mean() + (1 - a.mean()) * (1 - b.mean())
    return (po - pe) / (1 - pe) if pe < 1 else float('nan')
prim = dict(zip(rv.ID, rv.D))
names = ['DeepSeek V4 Pro', 'Gemini 4 Argon', 'GPT-6.1 Sol']
for dim in ('privacy', 'oversight'):
    a = [dim in prim[i] for i in ids]
    print('\n%s: primary coder discussed in %d of %d (%.1f%%)' % (dim, sum(a), len(ids), 100 * sum(a) / len(ids)))
    for nm, p in zip(names, sys.argv[2:5]):
        m = load(p); have = [i for i in ids if i in m]
        b = [dim in m[i] for i in have]; a2 = [dim in prim[i] for i in have]
        print('  %-16s records with a valid code %d | discussed in %d (%.1f%%) | kappa vs primary %.2f' % (nm, len(have), sum(b), 100 * sum(b) / len(have), kappa(a2, b)))
# Part 2: system-level privacy tests among the 68 studies in which both models coded privacy.
# 12 findings were sorted by the LLM reader as tests of the system; 6 of them were sampled and judged from the quoted passages (4 of 6 system tests;
# 5 of 6 when one study's audit of 87 chatbots is counted); 56 findings were not sorted as tests of the system, 10 of them were checked and none was
# a system test. Posterior predictive of a beta-binomial model with a Jeffreys prior Beta(0.5, 0.5); exact convolution.
from scipy.stats import betabinom
def interval(pmf, lo=0.025, hi=0.975):
    c = np.cumsum(pmf); return int(np.searchsorted(c, lo)), int(np.searchsorted(c, hi))
def total(k_known, n_known, n_rest12, n_other_unchecked, k_other_checked, n_other_checked, assume_zero_other):
    # tests among the 12 sorted as system tests: k_known of n_known sampled, the rest predicted
    p12 = betabinom.pmf(np.arange(n_rest12 + 1), n_rest12, 0.5 + k_known, 0.5 + n_known - k_known)
    if assume_zero_other:
        p_other = np.array([1.0])
    else:
        p_other = betabinom.pmf(np.arange(n_other_unchecked + 1), n_other_unchecked, 0.5 + k_other_checked, 0.5 + n_other_checked - k_other_checked)
    p = np.convolve(p12, p_other); shift = k_known
    xs = np.arange(len(p)) + shift
    c = np.cumsum(p); mean = float((xs * p).sum())
    return mean, xs[np.searchsorted(c, 0.025)], xs[np.searchsorted(c, 0.975)]
for label, k in (('judged from the quoted passages (4 of 6)', 4), ('counting the audit of 87 chatbots (5 of 6)', 5)):
    for assume in (True, False):
        m, lo, hi = total(k, 6, 6, 46, 0, 10, assume)
        print('%-45s other 56: %-34s mean %.1f, 95%% predictive interval %d to %d' % (label, 'assumed none' if assume else 'beta-binomial from 0 of 10 checked', m, lo, hi))
