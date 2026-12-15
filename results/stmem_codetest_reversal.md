# ST-MEM on CODE-test: why L12 beats the validation-chosen block 8

Question: on CODE-test (n=823 after age exclusion; STach 37, IAVB 28, RBBB 34 positives) ST-MEM's last layer L12 scores 0.980 on the 3-label macro and block 8 scores 0.969. On every other test set block 8 is equal or better. Code: `ecgxval/stmem_reversal.py`, numbers: `stmem_codetest_reversal.csv`. Probes are refit exactly as in `probe.py`. The script asserts that its CODE-test bootstrap AUROCs equal those stored in `stmem_ptbxl_to_chapman_boots.npz` and `stmem-L8_ptbxl_to_chapman_boots.npz`. CIs are 95% percentile intervals over the same 1000 record resamples.

## 1. Noise

Paired bootstrap, L12 minus L8:

| | STach | IAVB | RBBB | macro (3) |
|---|---|---|---|---|
| L8 | 0.946 | 0.964 | 0.996 | 0.969 |
| L12 | 0.962 | 0.986 | 0.992 | 0.980 |
| L12 - L8 | +0.016 [+0.009, +0.024] | +0.023 [+0.014, +0.033] | -0.005 [-0.010, -0.000] | +0.011 [+0.007, +0.016] |

The CI excludes zero, so the gap is not resampling noise. The other taps relative to L8 on the macro: L4 +0.013, L6 +0.008, L10 +0.007, L12 +0.011 (all CIs exclude zero). On CODE-test, L8 sits below its neighbours, and L12 is no higher than they are.

## 2. Record length

Short = 538 records under 10 s (537 of 2934 samples = 7.3 s, one of 7.8 s). Full = 285 records of 10 s. Subset CIs come from the same resamples restricted to the subset.

| subset | n | pos STach/IAVB/RBBB | L8 macro | L12 macro | L12 - L8 |
|---|---|---|---|---|---|
| short | 538 | 29 / 19 / 23 | 0.993 | 0.993 | -0.000 [-0.002, +0.002] |
| full | 285 | 8 / 9 / 11 | 0.997 | 0.997 | +0.000 [-0.001, +0.003] |
| pooled | 823 | 37 / 28 / 34 | 0.969 | 0.980 | +0.011 [+0.007, +0.016] |

Within each subset the two taps are equal. Both subsets score higher than the pooled set, so the pooled loss comes from pairs that cross subsets. Probe score shift, short minus long records, in units of the negatives' score SD:

| | STach neg / pos | IAVB neg / pos | RBBB neg / pos | AUROC, short positives vs long negatives (STach, IAVB, RBBB) |
|---|---|---|---|---|
| L8 | -1.10 / -2.24 | -1.11 / -1.95 | +0.08 / -0.83 | 0.816, 0.868, 0.996 |
| L12 | -0.81 / -1.41 | -0.47 / -0.89 | -0.98 / -1.45 | 0.877, 0.959, 0.977 |

Scores of short (padded) records fall at both taps. At L8 they fall more for STach and IAVB, so short-record positives rank below long-record negatives. RBBB goes the other way, which matches its sign in section 1. The stratified AUROC counts only pairs within one length group. Its 3-label mean is 0.994 for both taps.

## 3. Controlled mixed-padding test

`padding_check.md` padded every record, so it measured discrimination among padded records only. Here a random 65% (538/823) of PTB-XL fold 10 and Shaoxing records get their existing `-pad7` embedding (zeroed after 7.336 s) and the rest stay original. The probes are trained on unmodified PTB-XL. The interval is over 50 random assignments, the same assignments for both taps.

| test set | L12 - L8, none padded | all padded | 65% padded | STach | IAVB | RBBB |
|---|---|---|---|---|---|---|
| PTB-XL fold 10 | -0.000 | +0.001 | +0.012 [+0.010, +0.015] | +0.015 | +0.023 | -0.001 |
| Shaoxing | -0.001 | -0.001 | +0.011 [+0.009, +0.012] | +0.008 | +0.028 | -0.004 |
| CODE-test (observed) | | | +0.011 [+0.007, +0.016] | +0.016 | +0.023 | -0.005 |

The mix alone reproduces the size of the CODE-test gap and its per-label pattern on two other datasets.

## 4. Other checks

- Input match: in the preprocessed 9 s ST-MEM window, 200 real 2934-sample CODE-test records and 200 PTB-XL records padded as in padcheck both hold 6.836 s of signal and 2.164 s of near-zero tail. After the global z-score the signal part has SD 1.147 vs 1.146. Tail SD is 0.044 vs 0.071, and the tail maximum is 0.41 vs 0.78, because the hard cut in PTB-XL leaves a larger filter transient. The controlled padding is a close match.
- Probe C: the same C is chosen at both taps (STach 0.01, IAVB 0.001, RBBB 0.01), none at the grid edge. L8's CODE-test macro depends on C (0.980 at 1e-4 down to 0.928 at 0.1; IAVB 0.972 to 0.850). L12 is above L8 at every C (by 0.008 to 0.046), so C choice does not explain the gap.
- Pre-norm vs post-norm: per-sample normalisation of the L8 embedding works like LayerNorm without the affine part, which the StandardScaler absorbs. It changes the L8 macro by -0.002 [-0.003, -0.001], and L12 minus normalised L8 is +0.013. The final norm does not explain the gap.
- Not run: resampling PTB-XL through 400 Hz. Within each length group the taps are already equal, so nothing is left for a sampling or amplitude effect to explain.

## Verdict

Facts: the L12 minus L8 macro gap on CODE-test is +0.011 [+0.007, +0.016]. Within the short records and within the full-length records it is zero (-0.000 and +0.000). The L8 probe's STach and IAVB scores shift more between padded and unpadded records than L12's do. Padding a random 65% of PTB-XL fold 10 or Shaoxing reproduces the gap (+0.012 and +0.011), while padding none or all of them gives at most 0.001. Interpretation: the reversal does not show better discrimination at L12. It comes from CODE-test mixing zero-padded and full-length records, combined with a length-dependent offset in L8's probe scores that is larger than at L12. The earlier all-records padding test could not detect this effect.
