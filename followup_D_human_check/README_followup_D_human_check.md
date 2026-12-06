# Follow-up D: human check of the full-text recode (post hoc, 6 December 2026)

Two human coders, the author (coder A) and SR (coder B), checked a stratified random sample of 60 passages that the full-text recode had quoted (54 studies; one item = one study and one dimension; seed 20261206). The check was not registered and is post hoc. It checks a sample of quoted passages, not the full-text coding as a whole, and it sampled findings that the models had listed, so it estimates how often listed findings hold, not what the models missed.

## Strata
| Stratum | Items |
|---|---|
| S1 privacy listed by both models (LLM reader: 6 system test, 9 reported concern, 1 no measurement) | 16 |
| S2 dependency listed by both models (4 system test, 4 user outcome measured, 4 reported concern) | 12 |
| S3 a dimension of a study that only the full text counted (one per study) | 14 |
| S4 human oversight listed by GPT-6.1 Sol (7 also by Gemini 4 Argon, 5 GPT only) | 12 |
| S5 a dimension listed by one model only | 6 |

## Procedure
Each coder saw the study title, year and dimension, the quoted passage(s) and the PDF file name, but no model name, first-pass code, stratum or LLM-reader category (`blank_form_coder_A.docx`, `blank_form_coder_B.docx`; built by `build_fulltext_check.py` and `build_fulltext_check_docx.py`; `pdf_list_54.txt` lists the PDFs). Questions: H, was the dimension measured in this study as one of its results (Yes / No / Unclear); I, if Yes, the kind of measurement (system test / user outcome measured / reported concerns or experiences / other); J, PDF opened; K, note. Both coders reported coding alone and without an AI tool and marked every item as checked against the PDF; their time was not recorded. The returned forms (`CODER_A_filled.docx`, `CODER_B_filled.docx`) no longer contain the instructions page and the closing table for hours and AI use. The coders settled the 12 items on which they differed together (`adjudication_list.csv`, `Adjudication_filled.docx`, built by `build_adjudication_docx.py`).

## Rules fixed before the forms were filled
Confirmed = H is Yes (Unclear and blank count as not confirmed; sensitivity without Unclear). Shares by stratum with Wilson 95% CIs, per coder, for both coders and for the adjudicated answer; Cohen kappa between the coders on H; agreement and kappa between the coders' kind of measurement and the LLM reader's category for the privacy and dependency items. The adjudicated answer is the coders' common answer where they agreed and the settled answer where they differed (a scorer bug that would have counted agreed items as not confirmed was fixed before the adjudication was filled).

## Results (`score_results.txt`)
- Confirmed after adjudication: 52 of 60 (87%, 95% CI 76 to 93); items listed by both models 46 of 49 (94%, 83 to 98): privacy 15/16, dependency 11/12, newly counted studies 13/14, oversight 7/7; oversight listed by GPT-6.1 Sol only 1/5; single-model dimensions 5/6.
- Before adjudication: coder A 51 (85%), coder B 51 (85%), both 49 (82%); agreement on H 93%, kappa 0.74.
- Kind of measurement against the LLM reader (28 items): 79% agreement, kappa 0.66 (coder A 0.71, coder B 0.66). Of the 10 passages the reader sorted as system tests, 7 were system tests and 3 reported concerns; of the 13 sorted as reported concerns, 11 were concerns and 2 not a measurement; the 4 user outcomes agreed.

## Rerun
`python score_fulltext_check.py --a CODER_A_filled.docx --b CODER_B_filled.docx --adjudicated Adjudication_filled.docx` (needs openpyxl and python-docx; `item_key.csv` holds the model codes, strata and reader categories of the 60 items). Full texts are not redistributed.

## Design checks (Round 7, 6 December 2026)
`design_checks.py` (output `design_checks_output.txt`; usage `python design_checks.py <folder with ft_recode_key.csv, ft_recode_out/, quote_check/>`) gives the frame of each stratum (privacy 68, dependency 62, newly counted studies 40, GPT-6.1 Sol oversight census 12, single-model pairs 76; no study and dimension sampled twice), confirmation weighted by the LLM reader's categories (privacy 91.0%, dependency 87.5%), items per study (6 of 54 studies gave two items) and a study-level bootstrap interval for 52 of 60 (78 to 95), kappa on H as yes against no/unclear (0.74, bootstrap 0.42 to 0.94) and with three answers (0.75), agreement between the coders on the kind of measurement (41 of 49, kappa 0.76; all 8 differences on oversight items) and the reader-weighted estimate of system-level privacy tests (4 of 6 sampled x 12 = about 8, Wilson 3.6 to 10.8). For oversight items the coders judged whether a human step was measured, not whether it met the codebook's definition of a safety control.

## Further summaries (7 December 2026)
`design_checks_r11.py` (output `output_design_checks_r11.txt`; usage `python design_checks_r11.py <folder with ft_recode_out/>`, run from this folder; it reads `item_key.csv`, the two filled forms and the adjudication form with `score_fulltext_check.py`) adds a study-level (cluster) bootstrap of the kappa on H as yes against no/unclear (0.74, 95% interval 0.42 to 0.94; the 54 studies resampled with all their items) and the confirmation weighted by the frame of every stratum and LLM-reader category: 87.1% over all strata (stratified bootstrap 95% interval 74.7 to 97.3) and 88.1% without the oversight stratum (74.6 to 98.8), against 52 of 60 (86.7%) and 44 of 48 (91.7%) unweighted. Like the rest of this check, it uses the codes of the recode as they were assigned (318 studies).
