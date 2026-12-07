"""Post hoc (7 Dec 2026): fuzzy title screen of the records of the corpus for further preprint / conference-version pairs (Results, Study flow).
Rule (paper): at least 80% of the words of the shorter title shared with the other title, and publication years within one.
Added here, because the original inline screen was not kept: both titles need at least 4 words (a title in Latin script with fewer words, or a title in
another script that leaves one or two Latin words, would otherwise match anything that contains them).
Usage: python3 -I t15_duplicate_title_screen.py <corpus_index.csv> <coded_records_all.csv>
  corpus_index.csv is data/corpus_index.csv of corrected_rerun_v2_2026-12-07.zip (version 1.14 and later; 2,042 files, 'unique_record' marks the
  1,985 unique records after the merge of R0058 into R0172). The screen of the paper ran on the 1,986 records before that merge, so the file of R0058
  is added back here (found through its record ID in coded_records_all.csv of the as-coded deposit, or, in the corrected file, through the file name below).
Optional third argument: a second file path is not needed; the type of each copy is read from coded_records_all.csv (column File) when it is there.
Needs pandas. Written afresh for version 1.16: the screen was first run inline and its script was not kept."""
import re, sys, itertools
import pandas as pd
c = pd.read_csv(sys.argv[1]); cod = pd.read_csv(sys.argv[2])
R0058_FILE_HINT = '2601.12392'          # arXiv identifier of R0058 (preprint of R0172, ACL Anthology 2026.emnlp-main.1133)
u = c[c.unique_record == True].copy()
extra = c[(c.unique_record == False) & c.file.str.contains(R0058_FILE_HINT, regex=False)]
print('unique records in the corrected index: %d; R0058 file(s) added back: %d' % (len(u), len(extra)))
u = pd.concat([u, extra]).reset_index(drop=True)
print('records screened: %d' % len(u))
def words(t):
    return [w for w in re.findall(r'[a-z0-9]+', str(t).lower()) if w]
W = [set(words(t)) for t in u.title]
Y = u.year.tolist()
pairs = []
for i, j in itertools.combinations(range(len(u)), 2):
    a, b = W[i], W[j]
    if len(a) < 4 or len(b) < 4: continue
    if pd.notna(Y[i]) and pd.notna(Y[j]) and abs(Y[i] - Y[j]) > 1: continue
    shared = len(a & b) / min(len(a), len(b))
    if shared >= 0.8: pairs.append((round(shared, 2), i, j))
pairs.sort(reverse=True)
info = {r.File: '%s %s' % (r.ID, r.Type) for r in cod.itertuples()}
print('pairs with at least 80%% of the words of the shorter title shared and years within one: %d' % len(pairs))
for s, i, j in pairs:
    print('\nshared %.2f | %s (%s, %s) | %s (%s, %s)' % (s, u.file[i][:70], u.source[i], Y[i], u.file[j][:70], u.source[j], Y[j]))
    print('   A: %s [%s]\n   B: %s [%s]' % (u.title[i], info.get(u.file[i], 'not in the first-pass set'), u.title[j], info.get(u.file[j], 'not in the first-pass set')))
both = [(i, j) for s, i, j in pairs if 'empirical' in info.get(u.file[i], '') and 'empirical' in info.get(u.file[j], '')]
print('\ncandidate pairs in which both copies are typed as empirical studies in the first-pass set: %d' % len(both))
