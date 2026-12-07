# Post hoc checks of 7 December 2026 (Zenodo version 1.15)

Part of version 1.15 of "Safety evidence map of AI for mental health: coded dataset, codebook and scripts" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971), for the paper "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: LLM-Assisted Evidence Map of Open-Access Studies".

Version 1.15 keeps every file of version 1.14 unchanged and adds this archive. It holds three checks made after version 1.14 was published, in answer to reviews of the manuscript. All three run on the corrected data of `corrected_rerun_v2_2026-12-07.zip` (version 1.14); none calls a model or the internet, and none changes a number of version 1.14.

| Folder | What it holds | Paper |
|---|---|---|
| `firth/` | `firth_check_all.py` and its output: the three Firth-penalised fits of the paper (the all-years and without-2026 models of Additional file 7 and the model fitted to the codes of Gemini 4 Argon, Table 5), refitted with the firthlogist package, version 0.5.0, beside the own implementation; largest absolute difference in an odds ratio or Wald limit 0.0004; profile-likelihood 95% CI of the separated "other design" term of the Gemini model 0.0002 to 0.31 | Methods, Analysis; Table 5; Additional files 4 (M7) and 7 |
| `protocol_bounds/` | `protocol_bounds.py` and its output: the combined shares of the PubMed and OpenAlex checks if the empirical studies outside the corpus held protocols at the rate found on the corpus side of PubMed variant C (4 of 143), coded in the same way: variant A 44.2% to 45.0%, variant C 41.6% to 42.5%, OpenAlex combined 50.2% to 51.4%, union 49.2% to 50.4% | Results, Coverage of the corpus |
| `folder/` | `folder_shares.py`, its output and `folder_listing_02_03.tsv` (folder, file name and last-modified date of every PDF in the two corpus folders on 7 December 2026): privacy and human oversight tested by included studies and discussed by reviews and conceptual papers, by folder. The corpus index does not record the folder and the working folders were re-sorted after coding, so each record is assigned to the folder that holds its file now; 164 of the 165 included studies and 189 of the 195 reviews and conceptual papers could be assigned, and the output lists the others | Discussion, Strengths and limitations (Scope and search) |

## How to rerun
Unzip `corrected_rerun_v2_2026-12-07.zip` (version 1.14) to `<v2>` and `safety_evidence_map_zenodo_v1.6.zip` to `<v1.6>`, then:
- `python3 -I firth/firth_check_all.py <v2>/data/coded_records_all.csv <v2>/run_analysis_A/regression_sensitivity.csv <v2>/crossfamily/run2`
- `python3 -I protocol_bounds/protocol_bounds.py <v1.6>/pubmed/pm_result.txt <v2>/pubmed/pm_result.txt <v2>/openalex/oa_result.txt <v2>/data/coded_records_all.csv`
- `python3 -I folder/folder_shares.py <v2>/data/coded_records_all.csv <v2>/data/corpus_index.csv folder/folder_listing_02_03.tsv`

The outputs should match the stored ones. Python 3 with numpy, pandas and patsy; the Firth check also needs scikit-learn and firthlogist 0.5.0, which declares Python below 3.11: it was installed with `pip install --ignore-requires-python firthlogist==0.5.0` and run under Python 3.13 with numpy 1.26.4, scikit-learn 1.9.1, pandas 3.0.5 and patsy 1.0.3 (the script adapts firthlogist to that scikit-learn version). Full texts are not redistributed. `SHA256SUMS.txt` gives a checksum for every file.

Licence: CC BY 4.0.
