# hubert-L12-w5 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](hubert-L12-w5_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.968 [0.952, 0.980] | 0.773 | 2223 | 0.944 [0.940, 0.948] | 0.783 | 7581 | 0.956 [0.954, 0.959] | 0.781 | 13 | n/a | n/a | -0.024 [-0.036, -0.009] | -0.012 [-0.024, 0.004] | n/a |
| SR | 1666 | 0.829 [0.805, 0.851] | 0.621 | 1803 | 0.908 [0.902, 0.915] | 0.647 | 5948 | 0.877 [0.872, 0.881] | 0.653 | n/a | n/a | n/a | 0.079 [0.055, 0.105] | 0.047 [0.025, 0.072] | n/a |
| SB | 64 | 0.941 [0.910, 0.964] | 0.569 | 3870 | 0.968 [0.964, 0.971] | 0.605 | 12540 | 0.934 [0.932, 0.937] | 0.592 | 15 | n/a | n/a | 0.027 [0.004, 0.057] | -0.006 [-0.030, 0.024] | n/a |
| STach | 82 | 0.992 [0.987, 0.996] | 0.598 | 1481 | 0.983 [0.981, 0.986] | 0.463 | 4917 | 0.981 [0.980, 0.983] | 0.452 | 37 | 0.995 [0.991, 0.998] | 0.491 | -0.008 [-0.013, -0.003] | -0.010 [-0.015, -0.005] | 0.004 [-0.002, 0.009] |
| SA | 72 | 0.668 [0.609, 0.728] | 0.657 | 0 | n/a | n/a | 1849 | 0.675 [0.663, 0.686] | 0.678 | n/a | n/a | n/a | n/a | 0.007 [-0.059, 0.070] | n/a |
| IAVB | 79 | 0.837 [0.784, 0.884] | 0.782 | 246 | 0.771 [0.741, 0.799] | 0.677 | 881 | 0.749 [0.735, 0.764] | 0.694 | 28 | 0.832 [0.773, 0.884] | 0.693 | -0.066 [-0.123, -0.008] | -0.088 [-0.137, -0.033] | -0.005 [-0.080, 0.069] |
| RBBB | 54 | 0.996 [0.993, 0.998] | 0.746 | 449 | 0.972 [0.963, 0.979] | 0.704 | 1276 | 0.989 [0.986, 0.991] | 0.727 | 34 | 0.988 [0.977, 0.996] | 0.728 | -0.024 [-0.033, -0.016] | -0.007 [-0.011, -0.004] | -0.008 [-0.019, 0.001] |
| LVH | 233 | 0.853 [0.827, 0.875] | 0.641 | 15 | n/a | n/a | 627 | 0.902 [0.891, 0.913] | 0.698 | n/a | n/a | n/a | n/a | 0.049 [0.023, 0.077] | n/a |
| PVC | 114 | 0.929 [0.895, 0.959] | 0.676 | 293 | 0.893 [0.872, 0.913] | 0.685 | 1067 | 0.895 [0.883, 0.907] | 0.688 | n/a | n/a | n/a | -0.036 [-0.073, 0.004] | -0.034 [-0.065, 0.001] | n/a |
| PAC | 39 | 0.709 [0.625, 0.784] | 0.684 | 257 | 0.668 [0.633, 0.702] | 0.709 | 1037 | 0.687 [0.672, 0.702] | 0.729 | n/a | n/a | n/a | -0.041 [-0.124, 0.052] | -0.022 [-0.102, 0.063] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.900 [0.887, 0.913] | 0.681 |  | 0.888 [0.882, 0.894] | 0.659 |  |  |  |  |  |  | -0.012 [-0.026, 0.002] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.872 [0.860, 0.884] | 0.675 |  |  |  |  | 0.864 [0.862, 0.867] | 0.669 |  |  |  |  | -0.008 [-0.021, 0.005] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.900 [0.887, 0.913] | 0.681 |  | 0.888 [0.882, 0.894] | 0.659 |  | 0.884 [0.880, 0.887] | 0.664 |  |  |  | -0.012 [-0.026, 0.002] | -0.017 [-0.030, -0.003] |  |
| macro, all four (3 labels) |  | 0.942 [0.924, 0.957] | 0.709 |  | 0.909 [0.898, 0.918] | 0.615 |  | 0.906 [0.901, 0.911] | 0.624 |  | 0.938 [0.918, 0.957] | 0.637 | -0.033 [-0.052, -0.013] | -0.035 [-0.052, -0.017] | -0.003 [-0.028, 0.022] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
