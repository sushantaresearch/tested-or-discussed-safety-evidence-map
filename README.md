# Follow-up D: post hoc full-text recode of the 318 empirical studies

This repository holds one supplementary package for the scoping review "Tested or Discussed? Safety Testing of Mental Health Artificial Intelligence: Scoping Review of Open-Access Studies" (Sushanta Paul, National Board of Revenue, Dhaka; ORCID 0009-0007-8071-6971).

- **Main deposit (coded dataset, codebook, scripts, earlier follow-up checks):** Zenodo. Concept DOI 10.5281/zenodo.23937004; latest published version 1.12, DOI 10.5281/zenodo.24887966.
- **Retrospective registration of the review:** Open Science Framework, DOI 10.17605/OSF.IO/5HWT7 (5 December 2026). The recode here is post hoc and not part of that registration.
- **This package:** `followup_D_fulltext_recode_318.zip`, SHA-256 fcba7897b462b0b5fb9bb949cb49762cb8e7a80e9e21ff3cfaccc4ec1801d913. `README_followup_D.md` is the README inside the zip, also shown here for convenience.

**Why it is on GitHub.** On 6 December 2026 Zenodo returned gateway time-out errors for several hours (and OSF project creation was switched off), so the package is published here first. GitHub gives no DOI; the citable archive is the Zenodo record. The same zip is planned to be added to the Zenodo record as version 1.13.

**Summary.** GPT-6.1 Sol and Gemini 4 Argon read the full text of all 318 empirical studies (6 December 2026). Each model listed the safety dimensions each paper tested and gave a verbatim quote for each one, which a script checked against the paper text.
- Both models counted 217 of the 318 studies (68.2%, Wilson 95% CI 62.9 to 73.1) as testing at least one dimension, against 169 (53.1%) coded from titles and abstracts.
- The increase came mostly from privacy and dependency findings that reported participants' concerns.
- The extracted full texts are not redistributed.

Licence: CC BY 4.0, as for the Zenodo deposit.
