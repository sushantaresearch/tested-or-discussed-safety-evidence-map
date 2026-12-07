# Tested or Discussed? Safety testing of mental health AI: data, code and follow-up files

Public repository for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971).

## Where the files are
| Location | What it holds |
|---|---|
| `zenodo_v1.12_copy/` | A copy of the 22 files deposited as Zenodo version 1.12 (https://doi.org/10.5281/zenodo.24887966), made from the author's deposit files: coded dataset, codebook, lexicon, search hits, human check, registered follow-up checks A to C, the second human coder and the post hoc analysis scripts. `SHA256SUMS.txt` lists a checksum for every file. Start with `README_followup_checks_v1.12.md`; the coded dataset and the main README are inside `safety_evidence_map_zenodo_v1.6.zip`. These files are kept unchanged in Zenodo version 1.13. |
| `zenodo_v1.13_additions/` | The files that Zenodo version 1.13 (https://doi.org/10.5281/zenodo.24907327, 7 December 2026) adds. `corrected_rerun_2026-12-07.zip`: listing the included studies after the analyses showed two first-pass errors, a study protocol without results (R0122) and a preprint counted again in its conference version (R0058, a copy of R0172); the archive holds the corrected data, the script that builds it from the as-coded files, the outputs of every estimation analysis rerun on the corrected data (167 of 316 empirical studies tested a safety dimension, against 169 of 318 as coded) and the checks of 7 December 2026 (SHA-256 c41c76da12d42c62a0d39321ba6a3f59553123dba710e766f2d82f2391c3aed4). Start with `README_followup_checks_v1.13.md`. Kept unchanged in Zenodo version 1.14; its estimates are replaced by those of `zenodo_v1.14_additions/`. |
| `zenodo_v1.14_additions/` | The files that Zenodo version 1.14 (https://doi.org/10.5281/zenodo.24912042, 7 December 2026) adds. `corrected_rerun_v2_2026-12-07.zip`: after the first correction, a search of the titles and coder notes of every empirical study for the word "protocol", with every hit read, found eight more protocols without results (R0444, R0845, R0448, R0555 and R0642 among the coded records; X0149, X0213 and X0563 among the records coded later); all are now type "other" for the first pass and for every coder whose codes enter an estimate. The archive holds the script that builds the corrected files from the as-coded ones, the corrected data and codes, the outputs of every estimation analysis rerun on them and the protocol search (165 of 311 empirical studies tested a safety dimension; SHA-256 e8723eb96e2bfd61df9ac9da1bc3070baa16165f1e17c830fe88b16754ea893e). Start with `README_followup_checks_v1.14.md`. |
| `followup_D_fulltext_recode_318.zip` with `README_followup_D.md` | The post hoc full-text recode of the 318 first-pass empirical studies as coded (6 December 2026): scripts, an offline self-test, the prompt, the model answers with verified quotes, logs, results, a refit of the regression and one LLM reader's sorting of the privacy and dependency quotes. SHA-256 02f0c1d55393604878da60624ddf4072742672feb779fa0bc713312d820c6b2b. Also in Zenodo version 1.13. |
| `followup_D_additions/` | Checks of the recode added after critiques of the draft (scripts 24 to 28 with stored outputs and README; no model was called again). Also in Zenodo version 1.13 as `followup_D_additions.zip`. |
| `followup_D_human_check/` | The post hoc human check of 60 quoted findings of the recode by two human coders: forms, item key, adjudication, scoring and design scripts and results, and `design_checks_r11.py` (7 December 2026) with its output. Also in Zenodo version 1.13 as `followup_D_human_check.zip`. |

The paper reports the results of the second correction (`zenodo_v1.14_additions/`). Estimation analyses use the corrected data; agreement and validation statistics keep the codes as assigned.

## Identifiers
- **Zenodo (DOI, all versions):** https://doi.org/10.5281/zenodo.23937004. This DOI always opens the newest Zenodo version. Version 1.14 is https://doi.org/10.5281/zenodo.24912042, version 1.13 is https://doi.org/10.5281/zenodo.24907327 and version 1.12 is https://doi.org/10.5281/zenodo.24887966.
- **Retrospective registration:** Open Science Framework, https://doi.org/10.17605/OSF.IO/5HWT7 (5 December 2026). The registration fixed follow-up checks A to C; follow-up D is post hoc.
- **Harvard Dataverse (DOI):** https://doi.org/10.7910/DVN/ESISY8 holds a copy of Zenodo version 1.12 and `followup_D_fulltext_recode_318.zip`.
- **This repository** (no DOI): https://github.com/sushantaresearch/tested-or-discussed-safety-evidence-map
- **To cite the data:** Paul S. Safety evidence map of AI for mental health: coded dataset, codebook and scripts. Zenodo. 2026. https://doi.org/10.5281/zenodo.23937004 (version 1.14: https://doi.org/10.5281/zenodo.24912042).

## Not here
- The full texts and abstracts of the studies are not redistributed. Each record's identifier allows retrieval.
- The coders' Word forms of the 117-record human check are not included (the forms of the 60-item check of the recode are in `followup_D_human_check/`).
- No API key is stored anywhere in these files.

Licence: CC BY 4.0, as for the Zenodo deposit.
