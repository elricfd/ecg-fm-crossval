# ecgfm linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](ecgfm_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.969 [0.945, 0.987] | 0.773 | 2223 | 0.948 [0.944, 0.953] | 0.783 | 7581 | 0.931 [0.928, 0.934] | 0.781 | 13 | n/a | n/a | -0.020 [-0.039, 0.003] | -0.037 [-0.056, -0.013] | n/a |
| SR | 1666 | 0.876 [0.856, 0.895] | 0.621 | 1803 | 0.881 [0.874, 0.888] | 0.647 | 5948 | 0.859 [0.854, 0.864] | 0.653 | n/a | n/a | n/a | 0.005 [-0.015, 0.027] | -0.017 [-0.037, 0.005] | n/a |
| SB | 64 | 0.942 [0.909, 0.968] | 0.569 | 3870 | 0.839 [0.830, 0.847] | 0.605 | 12540 | 0.816 [0.811, 0.820] | 0.592 | 15 | n/a | n/a | -0.104 [-0.130, -0.068] | -0.127 [-0.153, -0.093] | n/a |
| STach | 82 | 0.989 [0.971, 0.997] | 0.598 | 1481 | 0.955 [0.949, 0.961] | 0.463 | 4917 | 0.951 [0.948, 0.955] | 0.452 | 37 | 0.997 [0.994, 0.999] | 0.491 | -0.033 [-0.045, -0.014] | -0.037 [-0.048, -0.019] | 0.009 [-0.001, 0.026] |
| SA | 72 | 0.828 [0.780, 0.870] | 0.657 | 0 | n/a | n/a | 1849 | 0.700 [0.690, 0.711] | 0.678 | n/a | n/a | n/a | n/a | -0.127 [-0.173, -0.079] | n/a |
| IAVB | 79 | 0.980 [0.973, 0.987] | 0.782 | 246 | 0.920 [0.905, 0.933] | 0.677 | 881 | 0.909 [0.902, 0.918] | 0.694 | 28 | 0.979 [0.965, 0.990] | 0.693 | -0.060 [-0.077, -0.045] | -0.071 [-0.081, -0.060] | -0.001 [-0.016, 0.013] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.894 [0.876, 0.913] | 0.704 | 1276 | 0.927 [0.919, 0.936] | 0.727 | 34 | 0.982 [0.954, 0.999] | 0.728 | -0.103 [-0.120, -0.084] | -0.070 [-0.078, -0.061] | -0.016 [-0.044, 0.002] |
| LVH | 233 | 0.880 [0.856, 0.901] | 0.641 | 15 | n/a | n/a | 627 | 0.852 [0.836, 0.868] | 0.698 | n/a | n/a | n/a | n/a | -0.028 [-0.054, -0.000] | n/a |
| PVC | 114 | 0.938 [0.909, 0.960] | 0.676 | 293 | 0.756 [0.729, 0.784] | 0.685 | 1067 | 0.743 [0.728, 0.758] | 0.688 | n/a | n/a | n/a | -0.182 [-0.217, -0.142] | -0.195 [-0.222, -0.164] | n/a |
| PAC | 39 | 0.893 [0.840, 0.934] | 0.684 | 257 | 0.757 [0.727, 0.784] | 0.709 | 1037 | 0.752 [0.737, 0.767] | 0.729 | n/a | n/a | n/a | -0.136 [-0.187, -0.076] | -0.141 [-0.184, -0.085] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.948 [0.938, 0.956] | 0.681 |  | 0.869 [0.863, 0.875] | 0.659 |  |  |  |  |  |  | -0.079 [-0.090, -0.068] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.929 [0.920, 0.937] | 0.675 |  |  |  |  | 0.844 [0.841, 0.848] | 0.669 |  |  |  |  | -0.085 [-0.094, -0.075] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.948 [0.938, 0.956] | 0.681 |  | 0.869 [0.863, 0.875] | 0.659 |  | 0.861 [0.858, 0.864] | 0.664 |  |  |  | -0.079 [-0.090, -0.068] | -0.087 [-0.096, -0.077] |  |
| macro, all four (3 labels) |  | 0.989 [0.982, 0.993] | 0.709 |  | 0.923 [0.916, 0.931] | 0.615 |  | 0.929 [0.925, 0.933] | 0.624 |  | 0.986 [0.975, 0.994] | 0.637 | -0.066 [-0.075, -0.056] | -0.059 [-0.065, -0.052] | -0.003 [-0.014, 0.008] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
