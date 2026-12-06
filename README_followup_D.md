# Follow-up D: full-text recode of the 318 empirical studies (post hoc)

**Status.** Post hoc and exploratory. This recode was not part of the retrospective registration of 5 December 2026 (https://doi.org/10.17605/OSF.IO/5HWT7). It was planned and run on 6 December 2026, after the first-pass codes and the registered follow-up checks were known. The decision rules in `README_kit_as_written_before_the_run.md` (section "Fixed before the run") were written, and the scripts were tested offline, before any paper was sent to a model. That file is kept exactly as it was then, including its instructions to the author. Its timestamps are those of the author's computer and are not independent proof.

**Question.** The paper's main figure, 169 of 318 empirical studies (53.1%) testing at least one of nine safety dimensions, comes from titles and abstracts. This recode reads the full text of all 318 studies. Tier 1 is the 169 included studies. Tier 3 is the 149 other first-pass empirical studies. For each paper it asks which dimensions the paper itself tested, and requires one exact quote per dimension.

**Method.**
- **Text.** Text was extracted from each PDF with PyMuPDF (`20_extract_fulltext.py`). The reference list was removed when its heading came after 35% of the text, and the first 12,000 words were kept. All 318 PDFs gave usable text, and 27 were cut at the word limit.
- **Models.** GPT-6.1 Sol (`openai/gpt-6.1-sol`) and Gemini 4 Argon (`google/gemini-4-argon`) were called through OpenRouter (`21_run_recode.py`). Each paper was sent alone, with temperature 0, no reasoning hint and a 1,500-token limit. The models saw a blind identifier (G001 to G318, shuffled with seed 20261206), the title, the year and the text, but no file name and no earlier code.
- **Prompt.** `codebook_fulltext_recode.md`, with a one-paragraph request appended by the runner. Its SHA-256 is bdaec51ee54bf0170f57f2ac722851eef324b864941b67f94e87aaa05fa85a65, recorded for every run in `ft_recode_out/manifest.json`.
- **Quote check.** A dimension counts as verified only when its quote is found in the extracted text. The match ignores case, punctuation, ligatures and line-end hyphens, and each fragment of a quote split by an ellipsis must occur.
- **Testing.** A study counts as testing when a model coded it relevant (`rel` 1) and as `empirical_safety`, with at least one verified dimension.

**Run record.**
- GPT-6.1 Sol coded 3 papers as a test and then the other 315. All 318 were coded on the first attempt, with a normal stop, for $9.71.
- Gemini 4 Argon coded 3 papers as a test and then the other 315, for $16.00 in all. OpenRouter refused 33 calls and then 12 calls for lack of available credit (HTTP 402, given the in-flight requests). Those papers were sent again later with the same prompt and settings, as recorded in the logs and the manifest. All 318 papers have one usable answer, on its first accepted attempt, with a normal stop.
- In the logs, the lines that showed the account's credit balance were replaced with a note. Nothing else was changed, apart from converting the encoding to UTF-8.

**Results** (`ft_recode_results.txt`, `output_23_posthoc_fulltext_models.txt`)
- **Testing at least one dimension.** First pass: 169 of 318 (53.1%, Wilson 95% CI 47.7 to 58.6). GPT-6.1 Sol: 245 (77.0%, 72.1 to 81.3). Gemini 4 Argon: 219 (68.9%, 63.6 to 73.7). Both models: 217 (68.2%, 62.9 to 73.1). Either model: 247 (77.7%, 72.8 to 81.9). The two models agreed on 288 of the 318 studies (90.6%, kappa 0.76).
- **Tiers.** In tier 1, both models confirmed 154 of 169 (91.1%). In tier 3, both counted 63 of 149 (42.3%) as testing. Against the first pass, both models dropped 15 studies and added 63 (exact McNemar P<0.001).
- **Dimensions.** The dimension counts are in section 4 of the results file. Privacy rose most: from 21 studies in the first pass to 68 by both models.
- **Quote sorting.** One LLM reader sorted the privacy and dependency quotes (`quote_check/`). Of the 68 privacy studies, 55 rest on participants' reported concerns or experiences and 12 on tests of the system. Of the 62 dependency studies, 31 rest on reported concerns, 19 on measured user outcomes and 12 on system tests. The reader was Claude Opus 5.5 (`claude-opus-5-5`); no human checked these readings.
- **Design.** In the Table 3 model refitted with the codes of both models, the OR for survey and interview designs was 1.39 (95% CI 0.61 to 3.19), against 0.24 on abstracts. The OR per year was 1.28 (0.99 to 1.65).

**Reproduce.**
- `python 22_analyse_recode.py` in this folder rewrites `ft_recode_results.txt`, `ft_recode_merged.csv` and `ft_recode_disagreements.csv` from the model answers. It uses the standard library only. On 6 December 2026 a run from a clean copy gave the same three files, apart from line endings: the stored files were written on Windows.
- `python 23_posthoc_fulltext_models.py <path to data/coded_records_all.csv>` rewrites `output_23_posthoc_fulltext_models.txt`. The CSV is in `safety_evidence_map_zenodo_v1.6.zip` in the main Zenodo deposit (https://doi.org/10.5281/zenodo.24887966), and the script needs pandas and statsmodels. A clean run gave an identical file.
- `python selftest_recode.py` tests the three scripts offline with a mocked API and synthetic PDFs. It needs reportlab and pypdf.
- Running `21_run_recode.py` again needs the PDFs and an OpenRouter key, read from the environment and never written to a file. A new run will not reproduce the answers exactly.

**Limits.**
- Each paper was read once by each of two LLMs, without a human check.
- A quote that is found shows that the passage exists in the paper, not that it shows a measurement.
- The codebook counts participants' reports as measurements when a study presents them as findings. That is why the privacy and dependency counts rise most.
- 27 papers were cut at 12,000 words.
- The first pass and the recode differ in both text and coder, so their difference cannot be split between the two.

**Not here.** The extracted full texts (`ft_recode_input.jsonl`) are not redistributed. `ft_recode_key.csv` names each paper's PDF file, and `20_extract_fulltext.py` rebuilds the input from the PDFs. `ft_recode_notfound.txt` is empty because every PDF was found and read.
