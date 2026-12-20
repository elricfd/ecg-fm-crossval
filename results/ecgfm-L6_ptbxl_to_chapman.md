# ecgfm-L6 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](ecgfm-L6_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.980 [0.963, 0.994] | 0.773 | 2223 | 0.993 [0.991, 0.994] | 0.783 | 7581 | 0.987 [0.986, 0.989] | 0.781 | 13 | n/a | n/a | 0.012 [-0.001, 0.030] | 0.007 [-0.007, 0.024] | n/a |
| SR | 1666 | 0.897 [0.878, 0.913] | 0.621 | 1803 | 0.839 [0.831, 0.846] | 0.647 | 5948 | 0.825 [0.820, 0.830] | 0.653 | n/a | n/a | n/a | -0.058 [-0.076, -0.037] | -0.072 [-0.088, -0.052] | n/a |
| SB | 64 | 0.965 [0.945, 0.980] | 0.569 | 3870 | 0.986 [0.984, 0.988] | 0.605 | 12540 | 0.969 [0.967, 0.971] | 0.592 | 15 | n/a | n/a | 0.022 [0.006, 0.041] | 0.004 [-0.012, 0.024] | n/a |
| STach | 82 | 0.992 [0.984, 0.997] | 0.598 | 1481 | 0.981 [0.979, 0.984] | 0.463 | 4917 | 0.990 [0.988, 0.992] | 0.452 | 37 | 0.955 [0.937, 0.972] | 0.491 | -0.010 [-0.016, -0.002] | -0.002 [-0.007, 0.007] | -0.036 [-0.056, -0.019] |
| SA | 72 | 0.921 [0.888, 0.947] | 0.657 | 0 | n/a | n/a | 1849 | 0.937 [0.932, 0.941] | 0.678 | n/a | n/a | n/a | n/a | 0.016 [-0.010, 0.049] | n/a |
| IAVB | 79 | 0.977 [0.968, 0.984] | 0.782 | 246 | 0.957 [0.947, 0.966] | 0.677 | 881 | 0.949 [0.942, 0.954] | 0.694 | 28 | 0.908 [0.864, 0.948] | 0.693 | -0.020 [-0.032, -0.008] | -0.028 [-0.038, -0.018] | -0.069 [-0.113, -0.027] |
| RBBB | 54 | 0.998 [0.997, 0.999] | 0.746 | 449 | 0.980 [0.973, 0.988] | 0.704 | 1276 | 0.992 [0.988, 0.995] | 0.727 | 34 | 0.994 [0.988, 0.998] | 0.728 | -0.018 [-0.026, -0.010] | -0.006 [-0.010, -0.003] | -0.004 [-0.010, -0.000] |
| LVH | 233 | 0.903 [0.884, 0.922] | 0.641 | 15 | n/a | n/a | 627 | 0.863 [0.850, 0.877] | 0.698 | n/a | n/a | n/a | n/a | -0.040 [-0.063, -0.018] | n/a |
| PVC | 114 | 0.991 [0.988, 0.994] | 0.676 | 293 | 0.955 [0.939, 0.968] | 0.685 | 1067 | 0.951 [0.943, 0.959] | 0.688 | n/a | n/a | n/a | -0.036 [-0.052, -0.023] | -0.040 [-0.048, -0.032] | n/a |
| PAC | 39 | 0.976 [0.960, 0.988] | 0.684 | 257 | 0.869 [0.843, 0.894] | 0.709 | 1037 | 0.879 [0.868, 0.890] | 0.729 | n/a | n/a | n/a | -0.107 [-0.137, -0.078] | -0.096 [-0.113, -0.079] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.972 [0.967, 0.976] | 0.681 |  | 0.945 [0.941, 0.949] | 0.659 |  |  |  |  |  |  | -0.027 [-0.033, -0.020] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.960 [0.954, 0.965] | 0.675 |  |  |  |  | 0.934 [0.932, 0.937] | 0.669 |  |  |  |  | -0.026 [-0.031, -0.020] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.972 [0.967, 0.976] | 0.681 |  | 0.945 [0.941, 0.949] | 0.659 |  | 0.943 [0.941, 0.945] | 0.664 |  |  |  | -0.027 [-0.033, -0.020] | -0.029 [-0.034, -0.024] |  |
| macro, all four (3 labels) |  | 0.989 [0.985, 0.992] | 0.709 |  | 0.973 [0.969, 0.977] | 0.615 |  | 0.977 [0.974, 0.979] | 0.624 |  | 0.952 [0.935, 0.967] | 0.637 | -0.016 [-0.022, -0.011] | -0.012 [-0.016, -0.008] | -0.037 [-0.053, -0.021] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
