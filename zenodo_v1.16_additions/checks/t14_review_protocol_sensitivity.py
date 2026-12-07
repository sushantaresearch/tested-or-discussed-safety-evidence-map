"""Post hoc (7 Dec 2026): sensitivity of the tested-versus-discussed comparison (Results, Tested versus discussed; Table 2) to two review protocols.
Study flow (paper): two review protocols, R0624 and R0941, stay among the reviews because a review protocol discusses the topics it plans to chart.
This script repeats the comparison of t2.py (Newcombe-Wilson interval, Fisher exact test, Holm adjustment over the nine dimensions) with and without them
and prints, for each dimension, the change in the difference in percentage points.
Usage: python3 -I t14_review_protocol_sensitivity.py <coded_records_all.csv>
  <coded_records_all.csv> is the corrected file (data/coded_records_all.csv of corrected_rerun_v2_2026-12-07.zip, version 1.14 and later).
Needs numpy, pandas, scipy and statsmodels. Written afresh for version 1.16: the check was first run inline (round 22) and its script was not kept."""
import sys
import numpy as np, pandas as pd
from scipy import stats
from statsmodels.stats.multitest import multipletests
d = pd.read_csv(sys.argv[1]).rename(columns={'Folder record kind': 'kind', 'Relevant': 'rel', 'Type': 'type'})
d['T'] = d['Dimensions tested'].fillna('').map(lambda s: set(x.strip() for x in str(s).replace(';', ',').split(',') if x.strip()))
d['D'] = d['Dimensions discussed'].fillna('').map(lambda s: set(x.strip() for x in str(s).replace(';', ',').split(',') if x.strip()))
DD = ['harm', 'crisis', 'dependency', 'bias', 'adverse', 'guardrail', 'privacy', 'halluc', 'oversight']   # order of Table 2
pool = d[d.kind == 'pool']
inc = pool[(pool.rel == 1) & (pool.type == 'empirical_safety')]
rv_all = pool[(pool.rel == 1) & pool.type.isin(['review', 'conceptual_ethics'])]
PROT = ['R0624', 'R0941']
assert set(PROT) <= set(rv_all.ID), 'the two review protocols are not among the reviews'
rv_wo = rv_all[~rv_all.ID.isin(PROT)]

def wil(x, n, z=1.959964):
    p = x / n; den = 1 + z * z / n; c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return c - h, c + h

def compare(rv):
    rows = []
    n1, n2 = len(inc), len(rv)
    for k in DD:
        t = sum(k in s for s in inc['T']); dsc = sum(k in s for s in rv['D'])
        p1, p2 = t / n1, dsc / n2; diff = p1 - p2
        l1, u1 = wil(t, n1); l2, u2 = wil(dsc, n2)
        nl = diff - np.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2); nu = diff + np.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
        pf = stats.fisher_exact([[t, n1 - t], [dsc, n2 - dsc]])[1]
        rows.append((k, t, dsc, 100 * p1, 100 * p2, 100 * diff, 100 * nl, 100 * nu, pf))
    df = pd.DataFrame(rows, columns=['dim', 'tested', 'discussed', 'tested%', 'disc%', 'diff', 'newc_lo', 'newc_hi', 'p_fisher'])
    df['holm'] = multipletests(df.p_fisher, method='holm')[1]
    return df

pd.set_option('display.width', 250)
a = compare(rv_all); b = compare(rv_wo)
print('included studies %d | reviews and conceptual papers: all %d, without %s %d' % (len(inc), len(rv_all), ' and '.join(PROT), len(rv_wo)))
print('\nAll reviews and conceptual papers (as in Table 2):'); print(a.round(4).to_string(index=False))
print('\nWithout the two review protocols:'); print(b.round(4).to_string(index=False))
ch = pd.DataFrame({'dim': a.dim, 'diff_all': a['diff'].round(1), 'diff_without': b['diff'].round(1), 'change_points': (b['diff'] - a['diff']).round(2),
                   'holm_all': a.holm.round(3), 'holm_without': b.holm.round(3)})
print('\nChange from leaving them out:'); print(ch.to_string(index=False))
print('\nlargest absolute change in a difference: %.2f points' % ch.change_points.abs().max())
print('dimensions whose Holm-adjusted P crosses 0.05: %s' % (list(ch.dim[(ch.holm_all < 0.05) != (ch.holm_without < 0.05)]) or 'none'))
