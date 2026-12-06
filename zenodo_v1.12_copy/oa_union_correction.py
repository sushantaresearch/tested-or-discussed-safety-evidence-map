#!/usr/bin/env python3
"""Corrects the size of the union frame in the OpenAlex analysis (Zenodo version 1.8).

oa_analyse.py (versions 1.5 to 1.7) counts an OpenAlex hit that is also a PubMed hit and lies in the corpus a second time when the
PubMed hit is in the corpus but not among the coded records: the PubMed side then has the key 'F?pm<pmid>' and the OpenAlex side the key
'F:<file>', so the same study entered the union twice. The printed union line (11,830 OpenAlex records added, 14,792 in the union frame)
was therefore too high. This script applies the one-line change to oa_analyse.py in memory (an OpenAlex record that is already a
PubMed hit is skipped in the union) and runs it. Every other printed result is unchanged (checked line by line).

Usage (same layout as oa_analyse.py: the unzipped deposit in dep/, oa_hits_table.csv and oa_v2/ in the working folder; see README_union_correction.md):
    python oa_union_correction.py dep/openalex/oa_analyse.py > oa_result_union_corrected.txt
"""
import sys, io, contextlib
path = sys.argv[1] if len(sys.argv) > 1 else 'dep/openalex/oa_analyse.py'
src = open(path, encoding='utf-8').read()
old = "    if r.in_pubmed == '1' and r.in_corpus == '0': continue\n"
new = "    if r.in_pubmed == '1': continue   # already counted as a PubMed hit; its corpus key can differ from the OpenAlex file key\n"
assert src.count(old) == 1, 'oa_analyse.py is not the deposited version'
exec(compile(src.replace(old, new), path, 'exec'), {'__name__': '__main__'})
