# Version 1.13: corrected data, full rerun and the post hoc full-text files

Zenodo version 1.13 of "Safety evidence map of AI for mental health: coded dataset, codebook and scripts" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971), for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies". All files of version 1.12 are kept; start with `README_followup_checks_v1.12.md` for them.

## New in version 1.13
| File | What it holds |
|---|---|
| `corrected_rerun_2026-12-07.zip` | Listing the included studies after the analyses showed two first-pass errors: a study protocol without results (R0122) and a preprint counted again in its conference version (R0058, a copy of R0172). The archive holds the corrected data, `build_corrected_data.py` (which builds it from the as-coded files of `safety_evidence_map_zenodo_v1.6.zip`), the outputs of every estimation analysis rerun on the corrected data, and the checks of 7 December 2026 (quotes split by an ellipsis, study-level and frame-weighted summaries of the human check of the recode, likelihood-ratio tests per factor). Start with its `README_corrected_rerun.md`. The paper reports the corrected results. |
| `followup_D_fulltext_recode_318.zip` | The post hoc full-text recode of the 318 first-pass empirical studies as coded (6 December 2026): scripts, offline self-test, prompt, model answers with verified quotes, logs, results, a refit of the regression and one LLM reader's sorting of the privacy and dependency quotes. Until now on Harvard Dataverse and GitHub only. SHA-256 02f0c1d55393604878da60624ddf4072742672feb779fa0bc713312d820c6b2b. |
| `followup_D_additions.zip` | Checks of the recode added after critiques of the draft by AI chat assistants: each full-text model against its own abstract-level codes, the study-level attribution of the increase, truncated papers, reduced models, the match between each full text and its record, and a scan for instruction-like text (scripts 24 to 28 with their stored outputs). |
| `followup_D_human_check.zip` | The post hoc human check of 60 quoted findings of the recode by two human coders: blank and filled forms, item key, adjudication, scoring and design scripts and results, and `design_checks_r11.py` with its output. |

## Rules of the rerun
Estimation analyses (shares, intervals, regressions, coverage) use the corrected data. Agreement and validation analyses keep the codes as they were assigned (the 117-record human check, cross-family agreement, run-to-run agreement, the 43-record full-text check, the calibration of the PubMed coder, the agreement over all 997 records and the human check of the 60 full-text findings).

## Not here
Full texts and abstracts are not redistributed; each record's identifier allows retrieval. No API key is stored in any file.

Licence: CC BY 4.0.
