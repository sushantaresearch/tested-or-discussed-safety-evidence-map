# Version 1.14: second correction and full rerun

Zenodo version 1.14 of "Safety evidence map of AI for mental health: coded dataset, codebook and scripts" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971), for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies". All files of version 1.13 are kept; start with `README_followup_checks_v1.13.md` and `README_followup_checks_v1.12.md` for them.

## New in version 1.14
| File | What it holds |
|---|---|
| `corrected_rerun_v2_2026-12-07.zip` | After the first correction (version 1.13: the protocol R0122 and the duplicate copy R0058), a search of the titles and coder notes of every empirical study for the word "protocol", with every hit read, found eight more protocols without results: R0444 and R0845 (included in the first pass), R0448, R0555 and R0642 (empirical studies without a safety dimension) and X0149, X0213 and X0563 (records coded later by DeepSeek V4 Pro). All are now type "other" with no dimensions, for the first pass and for every other coder whose codes enter an estimate. The archive holds `build_corrected_data_v2.py` (which builds every corrected file from the as-coded files), the corrected data and codes, the outputs of every estimation analysis rerun on them, the protocol search and two further checks. 165 of 311 empirical studies tested a safety dimension (53.1%, Wilson 95% CI 47.5 to 58.5). Start with its `README_corrected_rerun_v2.md`. SHA-256 e8723eb96e2bfd61df9ac9da1bc3070baa16165f1e17c830fe88b16754ea893e. |
| `README_corrected_rerun_v2.md` | The README of the archive, with the table of counts as coded, after the first correction and after the second. |
| `VERSION_NOTES_v1.14.txt` | What this version adds. |

The paper reports the results of the second correction. `corrected_rerun_2026-12-07.zip` (version 1.13) is kept unchanged for the record.

## Rules of the rerun
Estimation analyses (shares, intervals, regressions, coverage) use the corrected data. Agreement and validation analyses keep the codes as they were assigned (the 117-record human check, cross-family agreement, run-to-run agreement, the 43-record full-text check, the calibration of the PubMed coder, the agreement over all 997 records and the human check of the 60 full-text findings). No model was called again.

## Not here
Full texts and abstracts are not redistributed; each record's identifier allows retrieval. No API key is stored in any file.

Licence: CC BY 4.0.
