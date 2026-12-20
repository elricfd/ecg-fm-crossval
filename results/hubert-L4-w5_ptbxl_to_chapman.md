# hubert-L4-w5 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](hubert-L4-w5_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.964 [0.942, 0.982] | 0.773 | 2223 | 0.961 [0.957, 0.964] | 0.783 | 7581 | 0.962 [0.960, 0.964] | 0.781 | 13 | n/a | n/a | -0.003 [-0.022, 0.019] | -0.002 [-0.019, 0.020] | n/a |
| SR | 1666 | 0.844 [0.821, 0.865] | 0.621 | 1803 | 0.904 [0.897, 0.911] | 0.647 | 5948 | 0.877 [0.872, 0.881] | 0.653 | n/a | n/a | n/a | 0.060 [0.038, 0.082] | 0.033 [0.012, 0.056] | n/a |
| SB | 64 | 0.956 [0.935, 0.974] | 0.569 | 3870 | 0.979 [0.976, 0.982] | 0.605 | 12540 | 0.951 [0.948, 0.953] | 0.592 | 15 | n/a | n/a | 0.022 [0.005, 0.045] | -0.006 [-0.023, 0.017] | n/a |
| STach | 82 | 0.994 [0.990, 0.997] | 0.598 | 1481 | 0.984 [0.981, 0.987] | 0.463 | 4917 | 0.958 [0.954, 0.963] | 0.452 | 37 | 0.996 [0.992, 0.999] | 0.491 | -0.010 [-0.014, -0.005] | -0.036 [-0.041, -0.030] | 0.002 [-0.003, 0.007] |
| SA | 72 | 0.720 [0.663, 0.783] | 0.657 | 0 | n/a | n/a | 1849 | 0.693 [0.681, 0.704] | 0.678 | n/a | n/a | n/a | n/a | -0.027 [-0.091, 0.034] | n/a |
| IAVB | 79 | 0.916 [0.881, 0.943] | 0.782 | 246 | 0.849 [0.824, 0.871] | 0.677 | 881 | 0.848 [0.836, 0.860] | 0.694 | 28 | 0.908 [0.872, 0.940] | 0.693 | -0.067 [-0.103, -0.028] | -0.067 [-0.097, -0.031] | -0.008 [-0.055, 0.043] |
| RBBB | 54 | 0.996 [0.994, 0.998] | 0.746 | 449 | 0.980 [0.973, 0.987] | 0.704 | 1276 | 0.993 [0.991, 0.994] | 0.727 | 34 | 0.994 [0.988, 0.998] | 0.728 | -0.016 [-0.024, -0.009] | -0.003 [-0.006, -0.000] | -0.002 [-0.009, 0.003] |
| LVH | 233 | 0.860 [0.834, 0.885] | 0.641 | 15 | n/a | n/a | 627 | 0.921 [0.911, 0.930] | 0.698 | n/a | n/a | n/a | n/a | 0.061 [0.034, 0.088] | n/a |
| PVC | 114 | 0.934 [0.902, 0.963] | 0.676 | 293 | 0.903 [0.882, 0.923] | 0.685 | 1067 | 0.906 [0.894, 0.917] | 0.688 | n/a | n/a | n/a | -0.032 [-0.068, 0.006] | -0.029 [-0.060, 0.006] | n/a |
| PAC | 39 | 0.720 [0.629, 0.795] | 0.684 | 257 | 0.685 [0.652, 0.720] | 0.709 | 1037 | 0.700 [0.683, 0.717] | 0.729 | n/a | n/a | n/a | -0.035 [-0.117, 0.053] | -0.020 [-0.096, 0.066] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.916 [0.903, 0.928] | 0.681 |  | 0.906 [0.900, 0.911] | 0.659 |  |  |  |  |  |  | -0.010 [-0.023, 0.005] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.890 [0.879, 0.902] | 0.675 |  |  |  |  | 0.881 [0.878, 0.883] | 0.669 |  |  |  |  | -0.010 [-0.022, 0.002] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.916 [0.903, 0.928] | 0.681 |  | 0.906 [0.900, 0.911] | 0.659 |  | 0.899 [0.896, 0.902] | 0.664 |  |  |  | -0.010 [-0.023, 0.005] | -0.016 [-0.028, -0.004] |  |
| macro, all four (3 labels) |  | 0.969 [0.957, 0.978] | 0.709 |  | 0.938 [0.929, 0.946] | 0.615 |  | 0.933 [0.929, 0.937] | 0.624 |  | 0.966 [0.954, 0.976] | 0.637 | -0.031 [-0.043, -0.018] | -0.036 [-0.046, -0.023] | -0.003 [-0.019, 0.014] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
