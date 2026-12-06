# Correction to the union frame (Zenodo version 1.8)

Versions 1.5 to 1.7 give the union of the PubMed and OpenAlex hits as 14,792 records (2,962 PubMed hits counted for the corpus study plus 11,830 OpenAlex records) in `openalex/results/oa_result.txt`. That number is too high by 111. The corrected union is 14,681 records (2,962 + 11,719).

## Cause
In `openalex/oa_analyse.py` the union is a dictionary of records. PubMed hits that lie in the corpus are keyed by their corpus file (`F:<file>`) when they carry a coded record id, and as `F?pm<pmid>` when they do not (123 of the 455 PubMed hits in the corpus have none; these are corpus records outside the 997 coded ones). An OpenAlex hit in the corpus is keyed `F:<file>`. The script skipped an OpenAlex hit that was also a PubMed hit only when it lay outside the corpus, so for 115 hits that were in both the corpus and the PubMed set the two keys differed and the same study entered twice. Four of the 115 file keys were already present through another PubMed record, so the union grew by 111, not 115.

## Correction
An OpenAlex hit that is already a PubMed hit is skipped (all 427 such hits in the corpus and all 2,040 outside it have their PubMed record counted, so nothing is lost). Every other line of the printed result is identical to the deposited `oa_result.txt`: the shares 49.2% and 13.3%, the counts 129 of 969, 17 of 144 and 112 of 825, and the dimension table. The 111 duplicates are corpus records that carry no safety code, so no percentage changes.

## Files added in 1.8
- `oa_union_correction.py`: applies the one-line change to the deposited `openalex/oa_analyse.py` in memory and runs it.
- `oa_result_union_corrected.txt`: its printed output (the script prints two header lines and an end marker that the deposited `oa_result.txt` leaves out).
- `union_double_counted.csv`: the 115 OpenAlex hits whose two keys differ (OpenAlex id, PMID, corpus file, the two keys).
- `VERSION_NOTES_v1.8.txt`.

## To reproduce
Unzip the version 1.6 archive into `dep/`. In the working folder place `oa_hits_table.csv` (from `openalex/results/`) and `oa_v2/` (from `openalex/results/oa_v2/`); copy `oa_v2/codes_deepseek__deepseek-v4-pro-0813.jsonl` to `oa_v2/deepseek__deepseek-v4-pro-0813.jsonl`, the name `oa_analyse.py` expects. Then run `python oa_union_correction.py dep/openalex/oa_analyse.py`.

The manuscript reports 14,681 distinct records for the union. The files of versions 1.5 to 1.7, including the deposited `oa_result.txt`, are left as they were.
