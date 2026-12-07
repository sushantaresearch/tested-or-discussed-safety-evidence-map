"""Posterior predictive intervals for the number of system-level privacy tests among the 68 studies
in which both full-text models coded privacy (post hoc, computed after the results were seen).

Human check of the LLM reader's sorting (60 quoted passages; 28 privacy and dependency passages):
 - the reader sorted 12 of the 68 privacy findings as tests of the system; 6 of them were sampled and
   read by the two human coders: 4 were judged system tests from the quoted text (5 of 6 counting one
   study whose coder B noted an audit of 87 chatbots);
 - the reader sorted 55 findings as reported concerns; 9 were sampled and none was a system test;
 - the reader sorted 1 finding as no measurement; it was checked (every finding of that stratum) and was a reported concern.
Model: beta-binomial with a Jeffreys prior Beta(0.5, 0.5) for each stratum, independent strata,
equal-tailed 95% interval of the sum of the two predictive counts.
 strict: the 56 other findings hold no system test (no uncertainty from that stratum);
 relaxed: the 46 unchecked findings come from the 55-stratum (9 checked, 0 system tests): Beta(0.5, 9.5).
Run: python3 t13_privacy_extrapolation_intervals.py
"""
import numpy as np
from scipy.stats import betabinom


def pmf_sum(a_pmf, b_pmf):
    return np.convolve(a_pmf, b_pmf)


def interval(pmf, level=0.95):
    cdf = np.cumsum(pmf)
    lo = int(np.searchsorted(cdf, (1 - level) / 2))
    hi = int(np.searchsorted(cdf, 1 - (1 - level) / 2))
    return lo, hi, float((np.arange(len(pmf)) * pmf).sum())


def scenario(k_conf, n_samp, k_audit=0, relaxed=False, n_reader_sys=12, n_other_unchecked=46, n_obs_other=9):
    # reader-sorted system tests: 12 findings, 6 sampled, k_conf confirmed -> predict the 6 unsampled
    n_unsamp = n_reader_sys - n_samp
    a, b = 0.5 + k_conf, 0.5 + n_samp - k_conf
    sys_pmf = betabinom.pmf(np.arange(n_unsamp + 1), n_unsamp, a, b)
    sys_pmf = np.concatenate([np.zeros(k_conf), sys_pmf])  # add the confirmed ones already read
    if relaxed:
        oth = betabinom.pmf(np.arange(n_other_unchecked + 1), n_other_unchecked, 0.5, 0.5 + n_obs_other)
        sys_pmf = pmf_sum(sys_pmf, oth)
    return interval(sys_pmf)


if __name__ == "__main__":
    print("strict, 4 of 6        :", scenario(4, 6))
    print("strict, 5 of 6 (audit):", scenario(5, 6))
    print("relaxed, 10 observations pooled (earlier text, superseded):", scenario(4, 6, relaxed=True, n_obs_other=10))
    print("relaxed, 10 pooled, audit (superseded):", scenario(5, 6, relaxed=True, n_obs_other=10))
    print("relaxed, 9 observations of the 55-stratum, 4 of 6 :", scenario(4, 6, relaxed=True))
    print("relaxed, 9 observations of the 55-stratum, 5 of 6 :", scenario(5, 6, relaxed=True))
