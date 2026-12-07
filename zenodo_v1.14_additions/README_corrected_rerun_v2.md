# Corrected data and full rerun, second correction (7 December 2026)

Part of Zenodo version 1.14 of "Safety evidence map of AI for mental health: coded dataset, codebook and scripts" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971), for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies".

This folder replaces `corrected_rerun_2026-12-07.zip` of version 1.13 as the basis of the paper's estimates. That archive is kept unchanged, and so are the as-coded files in `safety_evidence_map_zenodo_v1.6.zip` and the other archives of this deposit. Nothing in them was overwritten.

## Why this folder exists
Version 1.13 corrected two first-pass errors found when the included studies were listed: R0122, a study protocol without results that had been coded as an empirical safety study, and R0058, a preprint copy of R0172 that the deduplication had missed. After that correction the author searched the titles and coder notes of every empirical study for the word "protocol" and read every hit (`checks_2026-12-07/protocol_search.py` and its output; 12 hits). Eight more protocols without results were found:

- **R0444** and **R0845**, which the first pass had included (empirical safety studies);
- **R0448**, **R0555** and **R0642**, empirical studies without a safety dimension;
- **X0149**, **X0213** and **X0563**, among the records that DeepSeek V4 Pro coded later (follow-up C).

All are now type "other" with no dimensions, for the first pass and for every other coder whose codes enter an estimate (the three models of the cross-family recoding, run 2; the DeepSeek codes of the PubMed abstracts of corpus studies used by variant C of the PubMed check; and the follow-up C codes). A feasibility study that reports results (R0585) and two studies that use the word in another sense (R0038, R0741) keep their codes.

Every estimation analysis of the paper was rerun on the corrected data. Agreement and validation analyses keep the codes as they were assigned, because they measure agreement with those codes (the human check of 117 records and its weights, the cross-family agreement statistics, the run-to-run comparison, the 43-record full-text check, the calibration of the PubMed coder, Additional file 8 and the human check of the 60 full-text findings). No model was called again for this folder.

## Counts before and after
| Quantity | As coded | First correction (v1.13) | Second correction (this folder) |
|---|---|---|---|
| Unique studies in the corpus (of 2,042 files) | 1,986 | 1,985 | 1,985 |
| Coded records (lexicon-matched + controls) | 997 (942 + 55) | 996 (941 + 55) | 996 (941 + 55) |
| First-pass empirical studies (with a year) | 318 (317) | 316 (315) | 311 (310) |
| Included studies (primary definition) | 169 (53.1%) | 167 (52.8%) | 165 (53.1%, Wilson 95% CI 47.5 to 58.5) |
| Strict / lenient definition | 157 / 178 | 156 / 176 | 156 / 174 |
| Corpus-wide share, including records coded later | 179 of 647 (27.7%) | 177 of 645 (27.4%) | 175 of 637 (27.5%) |
| Harmful output / crisis handling / privacy among included | 39.1% / 25.4% / 12.4% | 38.9% / 25.7% / 12.6% | 39.4% / 26.1% / 12.7% |
| Primary model: OR per year; survey or interview design | 1.47 (1.11 to 1.93); 0.24 (0.11 to 0.54) | 1.44 (1.09 to 1.90); 0.25 (0.11 to 0.55) | 1.41 (1.07 to 1.87); 0.25 (0.11 to 0.55) |
| Likelihood-ratio test for year, Holm-adjusted P | 0.020 | 0.030 | 0.050 |
| Full text, both models / at least one model | 217 / 247 of 318 | 216 / 246 of 316 | 216 / 246 of 311 |
| Full-text oversight check (papers; included confirmed, two registered models) | 205; 4 of 169 | 203; 3 of 167 | 201; 3 of 165 |
| PubMed, variant A: corpus share of safety-testing hits | 63 of 228 | 62 of 227 | 61 of 226 |
| PubMed, variant C: share of empirical corpus studies testing a dimension | 51.7% | 51.7% | 53.2% (74 of 139) |
| OpenAlex: corpus share of safety-testing hits | 127 of 953 | 126 of 952 | 126 of 952 |

## Files
| Path | What it holds |
|---|---|
| `build_corrected_data_v2.py` | Builds every corrected input of this folder from the as-coded files (usage in the script). |
| `data/` | The corrected `coded_records_all.csv` (996 records), `included_studies.csv` (165), `second_coder_codes.csv` (481; codes as assigned, R0058 removed) and `corpus_index.csv` (R0058 marked as not unique: 1,985 unique). |
| `crossfamily/run2/` | The cross-family codes of run 2 with the six corpus protocols set to "other" (DeepSeek 2 records changed, Gemini 5, GPT 0). `crossfamily_headline_corrected.py` gives Tables 4 and 5 from them (`table4_table5_corrected_v2.csv` and its printed output). |
| `followup_C_codes_corrected/` | The follow-up C codes (DeepSeek V4 Pro, records coded later) with X0149, X0213 and X0563 set to "other". |
| `post_hoc_rounds_4_5/` | Outputs of the scripts of `post_hoc_analyses_rounds_4_5.zip` run on the corrected data (`outputs_corrected/`; t6 is the human check and keeps the codes as assigned). Scripts whose printed labels held fixed counts are given as corrected copies (`t3c_corrected.py`, `t7_all_empirical_corrected.py`, `t8_design_cross_and_reviews_corrected.py`, `t9_student_dependence_sensitivity_corrected.py`, `t10_oversight_difference_corrected_v2.py`, and `common.py`, of which only comments changed); the others ran unchanged. |
| `run_analysis_A/` | `regression_sensitivity.csv` and `year_shape_tests.txt` (Additional file 7) from `run_analysis_A.py` on the corrected data. |
| `followup_A_calibration/` | `03_analyse_calibration.py` with the corrected corpus constants (165 included, 311 empirical, combined column 991) and its outputs (Table 9). |
| `followup_B_oversight/` | The full-text oversight check without the protocols and the duplicate copy: the key of 201 papers, and the results and review lists with three models and with the two models fixed by the registration. |
| `followup_D_recode/` | The post hoc full-text recode without the removed papers: the key and target list of 311 studies, the model outputs (`ft_recode_out/`, unchanged), the quote check, the merged codes and disagreements, `22_analyse_recode.py` and its results, and scripts 23 to 26 with their outputs (printed labels now computed from the data). |
| `pubmed/` | The PubMed coverage analysis rerun with the corrected data, the corrected cross-family DeepSeek codes (variant B) and the corrected calibration codes (`calibration_codes_corrected/`, variant C). |
| `openalex/` | The OpenAlex coverage analysis, alone and in union with PubMed, rerun on the corrected data. |
| `checks_2026-12-07/` | `protocol_search.py` (the search that found the protocols, with each decision), `factor_lr_tests.py` (one likelihood-ratio test per factor of the primary model; outputs for the corrected and the as-coded data) and `firth_gemini.py` (Firth-penalised model for the Gemini column of Table 5). |
| `figures/` | Figures 1 and 2 of the paper and `make_figures.py`. |
| `SHA256SUMS.txt` | Checksums of every file in this folder. |

## How to rerun
1. Unzip `safety_evidence_map_zenodo_v1.6.zip` and `followup_C_prescreen_excluded_records.zip`, then run
   `python3 -I build_corrected_data_v2.py --data <v1.6>/data --out corrected --crossfamily <v1.6>/crossfamily/run2 --excluded <followup_C>/excluded_out/deepseek__deepseek-v4-pro-0813.jsonl --pubmed-calib <v1.6>/pubmed/pm_calib_out/deepseek__deepseek-v4-pro-0813.jsonl`.
   The files written should be identical to `data/`, `crossfamily/run2/`, `followup_C_codes_corrected/` and `pubmed/calibration_codes_corrected/` here.
2. Run each script as its own README says, giving it the corrected files in place of the as-coded ones. Scripts that read a whole deposit folder (scripts 24 to 26 of follow-up D) can be given this folder, which has `data/` and `crossfamily/run2/` in the same places; for example `python3 -I followup_D_recode/24_within_model_and_attribution.py . followup_D_recode`. For the PubMed check, set `CALIB_DIR` to `pubmed/calibration_codes_corrected` and give `analyse_pubmed.py` a folder holding `crossfamily/run2/codes_deepseek-v4-pro-0813.jsonl` saved as `deepseek__deepseek-v4-pro-0813.jsonl`.
3. The outputs should match the files here. Bootstraps use the fixed seeds of the scripts.

Python 3 with numpy, pandas, scipy, statsmodels, patsy, matplotlib, openpyxl and python-docx. Nothing here calls a model or the internet, and no key is needed. Full texts and abstracts are not redistributed.

Licence: CC BY 4.0.
