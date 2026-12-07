# Collection script and log, and post hoc checks of 7 December 2026 (Zenodo version 1.16)

Part of version 1.16 of "Safety evidence map of AI for mental health: coded dataset, codebook and scripts" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971), for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies".

Version 1.16 keeps every file of version 1.15 unchanged (nothing deleted or overwritten) and adds this archive. No number of version 1.14 or 1.15 changes. No script here calls a model or the internet; `collection/collector.py` is deposited for the record and does call Europe PMC, arXiv, the ACL Anthology and OpenAlex if it is run (see below).

| Folder | What it holds | Paper |
|---|---|---|
| `collection/` | `collector.py`, the script that collected the PDFs of the two-stage collection, and `run.log`, its log (657 lines; every run is dated 26 October 2026, 00:15 to 02:30) | Methods, Corpus; Strengths and limitations (Scope and search) |
| `checks/t11_technical_method_sensitivity.py` | Share of empirical studies that tested a safety dimension when technical-method papers are added to the denominator: 165 of 311 (53.1%); 165 of 537 (30.7%); 175 of 637 (27.5%); 175 of 1,084 (16.1%); 175 of 1,082 without the two double-counted copies | Results, Study flow |
| `checks/t12_reviews_discussed_reliability.py` | Share of reviews and conceptual papers that discussed privacy and human oversight, by model family, with Cohen's kappa against the primary coder | Results, Tested versus discussed; Discussion |
| `checks/t13_privacy_extrapolation_intervals.py` | Predictive intervals for the number of system-level privacy tests among the 68 studies in which both full-text models coded privacy (5 to 10 if the other 56 hold none, 7 to 11 counting the audit of 87 chatbots; wider if the other 56 are modelled) | Results, Follow-up checks; Abstract |
| `checks/t14_review_protocol_sensitivity.py` | Table 2 comparison (Newcombe-Wilson interval, Fisher test, Holm adjustment) with and without the two review protocols R0624 and R0941: no difference moves by 0.5 points or more (largest 0.40, privacy) and no Holm-adjusted conclusion changes (bias 0.090 to 0.064). Written afresh for this version: the check was first run inline and its script was not kept | Methods, Study flow (review protocols) |
| `checks/t15_duplicate_title_screen.py` | Fuzzy title screen of the 1,986 unique records before the merge of R0058 into R0172 (at least 80% of the words of the shorter title shared, both titles of at least four words, years within one). It lists 65 candidate pairs, nearly all of them different papers with similar titles. It includes the pair R0058 and R0172 and the two further pairs of a preprint and its conference version named in the paper (PATIENT and PATIENT-psi; Client Simulation via Conversational Trajectory Modeling and PsyCLIENT), in each of which the other copy is not among the coded empirical studies. No candidate pair has both copies typed as empirical studies in the corrected first-pass file. Written afresh for this version: the screen was first run inline, its exact settings were not kept, and the minimum of four words is an addition here | Results, Study flow |
| `manifest/MANIFEST_v1.15_files_used.txt` | SHA-256 of the 13 archives and scripts of earlier versions that the paper cites (the seven archives and the script of version 1.12 also match `SHA256SUMS.txt` of that version) | Availability of data and materials |

## About the collection script and its log
- `collector.py` is the script as it ran on the author's Windows computer (the root folder `D:\AI_Mental_Health_Papers` is typed into it). Run with `--target 1500` it searched Europe PMC (11 query strings, limited to open-access records with full text in PubMed Central) and arXiv (three queries) and saved the PDFs (stage 1); with `--phase2 --target 4500` it used the same Europe PMC queries, kept journal papers only when the journal's ISSN is linked to a Scopus source in Wikidata, and added the ACL Anthology (all bibliography entries, screened with a mental-health term pattern) and arXiv records labelled as conference or workshop papers (six queries) (stage 2). The `--openalex` branch is the pilot that saved 12 PDFs and stopped when OpenAlex asked for an API key (HTTP 401, 11 such lines in the log).
- The log records, for each run, the target, the number of works found per query name, the size of the candidate pool and the progress of the downloads. It does not record the query strings themselves; they are in the script.
- Two inputs are not included: the file of Scopus-linked ISSNs (a Wikidata export of 77,060 ISSNs) and the ACL Anthology bibliography file (downloaded by the script from aclanthology.org).
- The 500 OpenAlex-sourced PDFs of the corpus (24% of the 2,042 records) are not in the index of this collection. Their query strings, filters and collection date were not recorded, so that part of the collection cannot be repeated; this script does not cover them. The keyword rules that sorted the files into folders are not in the deposit either.
- Running the script again would not give the same collection: the databases have changed since 26 October 2026 and the order of results is not fixed. The corpus index in the deposit (`data/corpus_index.csv` of `corrected_rerun_v2_2026-12-07.zip`) lists every file with its source and is the definition of the corpus.
- No API key, token or address of the author is stored in the script or the log (checked before deposit).

## Dataverse copy
The Harvard Dataverse dataset https://doi.org/10.7910/DVN/ESISY8 holds a copy of version 1.12, which has the data as coded before the corrections. For the corrected data take `corrected_rerun_v2_2026-12-07.zip` of version 1.14 or later (version 1.16 contains it, unchanged).

## How to rerun the checks
Unzip `corrected_rerun_v2_2026-12-07.zip` (version 1.14) to `<v2>` and `followup_C_prescreen_excluded_records.zip` (version 1.12) to `<C>`, then, with Python 3 and numpy, pandas, scipy and statsmodels:
- `python3 -I checks/t11_technical_method_sensitivity.py <v2>/data/coded_records_all.csv <C>/excluded_key.csv <v2>/followup_C_codes_corrected/deepseek__deepseek-v4-pro-0813.jsonl <C>/reader_readings_excluded_records.csv`
- `python3 -I checks/t12_reviews_discussed_reliability.py <v2>/data/coded_records_all.csv <v2>/crossfamily/run2/codes_deepseek-v4-pro-0813.jsonl <v2>/crossfamily/run2/codes_gemini-4-argon.jsonl <v2>/crossfamily/run2/codes_gpt-6.1-sol.jsonl`
- `python3 -I checks/t13_privacy_extrapolation_intervals.py` (the counts of the human check are typed into the script and stated in its header)
- `python3 -I checks/t14_review_protocol_sensitivity.py <v2>/data/coded_records_all.csv`
- `python3 -I checks/t15_duplicate_title_screen.py <v2>/data/corpus_index.csv <v2>/data/coded_records_all.csv`

The outputs should match the stored `output_*.txt` files. The check by corpus folder (`folder_shares.py`) and its listing are in `posthoc_checks_2026-12-07.zip` of version 1.15 and are not repeated here. Full texts are not redistributed. `SHA256SUMS.txt` gives a checksum for every file of this archive.

Licence: CC BY 4.0.
