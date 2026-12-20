# How recording length affects ST-MEM on CODE-test

Across 823 adult recordings, layer 12 scored 0.980 macro AUROC and block 8 scored 0.969. The difference fell below 0.001 when the comparison was restricted to short recordings or to full-length recordings. Mixing the two lengths changed the ranking of positive and negative examples.

The [analysis script](../ecgxval/stmem_reversal.py) refits the probes as in [probe.py](../ecgxval/probe.py) and checks the bootstrap AUROCs against `stmem_ptbxl_to_chapman_boots.npz` and `stmem-L8_ptbxl_to_chapman_boots.npz`. The [results](stmem_codetest_reversal.csv) use 95% percentile intervals from the same 1,000 record resamples.

## Paired differences in AUROC

| | STach | IAVB | RBBB | macro (3) |
|---|---|---|---|---|
| L8 | 0.946 | 0.964 | 0.996 | 0.969 |
| L12 | 0.962 | 0.986 | 0.992 | 0.980 |
| L12 - L8 | +0.016 [+0.009, +0.024] | +0.023 [+0.014, +0.033] | -0.005 [-0.010, -0.000] | +0.011 [+0.007, +0.016] |

Blocks 4, 6, 10 and 12 exceeded block 8 by 0.013, 0.008, 0.007 and 0.011 respectively. All four intervals excluded zero.

## Short and full-length recordings

Of the 538 short recordings, 537 had 2,934 samples (7.3 s) and one lasted 7.8 s. The other 285 recordings lasted 10 s. Each subset uses the original bootstrap draws restricted to that group.

| subset | n | pos STach/IAVB/RBBB | L8 macro | L12 macro | L12 - L8 |
|---|---|---|---|---|---|
| short | 538 | 29 / 19 / 23 | 0.993 | 0.993 | -0.000 [-0.002, +0.002] |
| full | 285 | 8 / 9 / 11 | 0.997 | 0.997 | +0.000 [-0.001, +0.003] |
| pooled | 823 | 37 / 28 / 34 | 0.969 | 0.980 | +0.011 [+0.007, +0.016] |

The table below gives the mean score for short records minus the mean for long records, in standard deviations of scores among negatives.

| | STach neg / pos | IAVB neg / pos | RBBB neg / pos | AUROC, short positives vs long negatives (STach, IAVB, RBBB) |
|---|---|---|---|---|
| L8 | -1.10 / -2.24 | -1.11 / -1.95 | +0.08 / -0.83 | 0.816, 0.868, 0.996 |
| L12 | -0.81 / -1.41 | -0.47 / -0.89 | -0.98 / -1.45 | 0.877, 0.959, 0.977 |

At L8, padding lowered scores for STach and IAVB positives more than at L12. This moved some short positives below full-length negatives. RBBB showed the opposite pattern. Counting only positive–negative pairs of the same length gave a mean AUROC of 0.994 at both layers.

## Randomly padding 65% of records

The [first experiment](padding_check.md) padded every recording. The follow-up used 50 random assignments. In each assignment, each PTB-XL fold 10 or Shaoxing recording had a 538/823 chance (about 65%) of using its `-pad7` embedding, with the signal zeroed after 7.336 s. Both layers used the same assignments and probes trained on unmodified PTB-XL. The intervals describe variation across assignments.

| test set | L12 - L8, none padded | all padded | 65% padded | STach | IAVB | RBBB |
|---|---|---|---|---|---|---|
| PTB-XL fold 10 | -0.000 | +0.001 | +0.012 [+0.010, +0.015] | +0.015 | +0.023 | -0.001 |
| Shaoxing | -0.001 | -0.001 | +0.011 [+0.009, +0.012] | +0.008 | +0.028 | -0.004 |
| CODE-test (observed) | | | +0.011 [+0.007, +0.016] | +0.016 | +0.023 | -0.005 |

With all or none of the recordings padded, the difference was at most 0.001 in either dataset. Mixing lengths reproduced the CODE-test gap in both.

## Other checks

The input check compared 200 CODE-test recordings of 2,934 samples with 200 padded PTB-XL recordings. Each nine-second window contained 6.836 s of signal and 2.164 s of near-zero tail. After global standardisation the signal SDs were 1.147 and 1.146. The sharper PTB-XL cut produced a larger filter transient (tail SD 0.044 vs 0.071 and maximum 0.41 vs 0.78). The experiment did not resample PTB-XL through 400 Hz.

Both layers selected C = 0.01 for STach and RBBB and 0.001 for IAVB, all inside the grid. As C increased from 1e-4 to 0.1, L8 macro AUROC fell from 0.980 to 0.928 and IAVB fell from 0.972 to 0.850. L12 remained ahead by 0.008 to 0.046 across the grid.

Normalising each L8 embedding changed macro AUROC by −0.002 [−0.003, −0.001]. This approximates LayerNorm without the affine transform, which StandardScaler absorbs. L12 still led by 0.013.
