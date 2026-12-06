# Post hoc analyses added in version 1.7 (5 December 2026)

These analyses were run after the first results and are exploratory. They support Multimedia Appendices 5 and 6 of the manuscript.

## Files
- `run_analysis_A.py`: the script. Needs Python 3 with numpy, pandas, scipy, statsmodels and patsy. Seeds: bootstrap seed 42 (2,000 resamples of records).
- `regression_sensitivity.csv`: every term of five models of testing at least one safety dimension (primary model; without 2026; year in three groups; Firth penalised, all years; Firth penalised, without 2026), with odds ratios, Wald 95% intervals, p and Holm-adjusted p (intercept excluded; Holm over the terms of each model).
- `agreement_full_population.csv`: agreement of the first pass with each cross-family coder over all 997 coded records (counts, positive and negative agreement, kappa with a bootstrap 95% interval, and the kappa among records included by either coder).
- `year_shape_tests.txt`: AIC for the straight-line and three-group year models, and the nested likelihood-ratio test of a 2026 indicator.

## How to run
Put these files from the deposit in one folder: `data/coded_records_all.csv` and `crossfamily/run2/codes_deepseek-v4-pro-0813.jsonl`, `codes_gemini-4-argon.jsonl`, `codes_gpt-6.1-sol.jsonl`. Then:

    python run_analysis_A.py --data FOLDER_WITH_THE_FOUR_FILES/ --out OUTPUT_FOLDER

The three output files above are reproduced byte for byte.

## What it reports
- The primary model reproduces Table 3 of the manuscript (n=317).
- The year effect is concentrated in 2026 (2024 or earlier 25/61, 2025 46/107, 2026 98/149 testing at least one dimension).
- Agreement over all 997 records differs from agreement among records included by either coder by 0.09 or less, except for hallucination with Gemini 4 Argon (0.54 against 0.67) and GPT-6.1 Sol (0.58 against 0.80).
