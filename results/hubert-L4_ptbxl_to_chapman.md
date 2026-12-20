# hubert-L4 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](hubert-L4_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.972 [0.954, 0.986] | 0.773 | 2223 | 0.969 [0.966, 0.972] | 0.783 | 7581 | 0.975 [0.973, 0.977] | 0.781 | 13 | n/a | n/a | -0.002 [-0.017, 0.015] | 0.003 [-0.011, 0.021] | n/a |
| SR | 1666 | 0.861 [0.840, 0.881] | 0.621 | 1803 | 0.913 [0.907, 0.919] | 0.647 | 5948 | 0.884 [0.881, 0.889] | 0.653 | n/a | n/a | n/a | 0.052 [0.031, 0.075] | 0.023 [0.003, 0.045] | n/a |
| SB | 64 | 0.962 [0.941, 0.977] | 0.569 | 3870 | 0.983 [0.980, 0.985] | 0.605 | 12540 | 0.954 [0.952, 0.956] | 0.592 | 15 | n/a | n/a | 0.021 [0.006, 0.042] | -0.008 [-0.023, 0.013] | n/a |
| STach | 82 | 0.995 [0.991, 0.998] | 0.598 | 1481 | 0.987 [0.983, 0.989] | 0.463 | 4917 | 0.959 [0.954, 0.964] | 0.452 | 37 | 0.984 [0.975, 0.992] | 0.491 | -0.008 [-0.012, -0.004] | -0.036 [-0.041, -0.030] | -0.010 [-0.020, -0.003] |
| SA | 72 | 0.746 [0.683, 0.813] | 0.657 | 0 | n/a | n/a | 1849 | 0.708 [0.697, 0.719] | 0.678 | n/a | n/a | n/a | n/a | -0.037 [-0.105, 0.029] | n/a |
| IAVB | 79 | 0.932 [0.899, 0.957] | 0.782 | 246 | 0.861 [0.836, 0.883] | 0.677 | 881 | 0.867 [0.855, 0.878] | 0.694 | 28 | 0.854 [0.773, 0.919] | 0.693 | -0.071 [-0.108, -0.033] | -0.065 [-0.093, -0.029] | -0.078 [-0.163, -0.004] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.980 [0.972, 0.987] | 0.704 | 1276 | 0.994 [0.992, 0.995] | 0.727 | 34 | 0.992 [0.984, 0.998] | 0.728 | -0.017 [-0.025, -0.010] | -0.003 [-0.006, -0.001] | -0.004 [-0.013, 0.002] |
| LVH | 233 | 0.873 [0.849, 0.896] | 0.641 | 15 | n/a | n/a | 627 | 0.930 [0.921, 0.939] | 0.698 | n/a | n/a | n/a | n/a | 0.058 [0.034, 0.084] | n/a |
| PVC | 114 | 0.992 [0.988, 0.995] | 0.676 | 293 | 0.976 [0.964, 0.985] | 0.685 | 1067 | 0.973 [0.968, 0.978] | 0.688 | n/a | n/a | n/a | -0.016 [-0.028, -0.006] | -0.019 [-0.025, -0.013] | n/a |
| PAC | 39 | 0.762 [0.669, 0.846] | 0.684 | 257 | 0.716 [0.684, 0.748] | 0.709 | 1037 | 0.723 [0.707, 0.739] | 0.729 | n/a | n/a | n/a | -0.047 [-0.134, 0.050] | -0.040 [-0.122, 0.053] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.934 [0.921, 0.946] | 0.681 |  | 0.923 [0.918, 0.929] | 0.659 |  |  |  |  |  |  | -0.011 [-0.024, 0.003] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.909 [0.897, 0.921] | 0.675 |  |  |  |  | 0.897 [0.894, 0.899] | 0.669 |  |  |  |  | -0.012 [-0.024, -0.001] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.934 [0.921, 0.946] | 0.681 |  | 0.923 [0.918, 0.929] | 0.659 |  | 0.916 [0.913, 0.919] | 0.664 |  |  |  | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] |  |
| macro, all four (3 labels) |  | 0.975 [0.964, 0.983] | 0.709 |  | 0.943 [0.934, 0.951] | 0.615 |  | 0.940 [0.936, 0.944] | 0.624 |  | 0.944 [0.916, 0.966] | 0.637 | -0.032 [-0.044, -0.020] | -0.035 [-0.044, -0.022] | -0.031 [-0.060, -0.006] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
