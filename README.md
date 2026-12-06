# Tested or Discussed? Safety testing of mental health AI: data, code and follow-up files

Public repository for the scoping review "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: Scoping Review of Open-Access Studies" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971).

## Where the files are
| Location | What it holds |
|---|---|
| `zenodo_v1.12_copy/` | A copy of the 22 files deposited as Zenodo version 1.12 (https://doi.org/10.5281/zenodo.24887966), made from the author's deposit files. This is the main deposit: coded dataset, codebook, lexicon, search hits, human check, registered follow-up checks A to C, the second human coder and the post hoc analysis scripts. `SHA256SUMS.txt` lists a checksum for every file; the Zenodo record lists an MD5 checksum for each file, against which the copy can be compared. Start with `README_followup_checks_v1.12.md`; the coded dataset and the main README are inside `safety_evidence_map_zenodo_v1.6.zip`. |
| `followup_D_fulltext_recode_318.zip` with `README_followup_D.md` | Newer than Zenodo version 1.12: the post hoc full-text recode of the 318 empirical studies (6 December 2026). It holds the scripts, an offline self-test, the prompt, the model answers with verified quotes, logs, results, a refit of the regression and the reader's sorting of the privacy and dependency quotes. SHA-256 02f0c1d55393604878da60624ddf4072742672feb779fa0bc713312d820c6b2b. |
| `followup_D_additions/` | Checks of the recode added after an outside review (6 December 2026): each full-text model against its own abstract-level codes, the design association within model, the study-level attribution of the increase, truncation, and tested against discussed on full text. Script, stored output and README; no model was called again. |

## Identifiers
- **Zenodo (DOI, all versions):** https://doi.org/10.5281/zenodo.23937004. This DOI always opens the newest Zenodo version. Version 1.12 is https://doi.org/10.5281/zenodo.24887966. The newer files in this repository are planned to be added there as the next version.
- **Retrospective registration:** Open Science Framework, https://doi.org/10.17605/OSF.IO/5HWT7 (5 December 2026). The registration fixed follow-up checks A to C; follow-up D is post hoc.
- **Harvard Dataverse (DOI):** https://doi.org/10.7910/DVN/ESISY8 holds the same files as this repository.
- **This repository** (no DOI): https://github.com/sushantaresearch/tested-or-discussed-safety-evidence-map
- **To cite the data:** Paul S. Safety evidence map of AI for mental health: coded dataset, codebook and scripts. Zenodo. 2026. https://doi.org/10.5281/zenodo.23937004 (version 1.12: https://doi.org/10.5281/zenodo.24887966).

## Not here
- The full texts and abstracts of the studies are not redistributed. Each record's identifier allows retrieval.
- The coders' Word forms are not included.
- No API key is stored anywhere in these files.

Licence: CC BY 4.0, as for the Zenodo deposit.
