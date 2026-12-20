# hubert linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](hubert_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.971 [0.956, 0.984] | 0.773 | 2223 | 0.961 [0.957, 0.964] | 0.783 | 7581 | 0.960 [0.958, 0.963] | 0.781 | 13 | n/a | n/a | -0.010 [-0.023, 0.005] | -0.011 [-0.023, 0.005] | n/a |
| SR | 1666 | 0.846 [0.823, 0.868] | 0.621 | 1803 | 0.912 [0.906, 0.918] | 0.647 | 5948 | 0.884 [0.880, 0.888] | 0.653 | n/a | n/a | n/a | 0.066 [0.044, 0.091] | 0.038 [0.016, 0.061] | n/a |
| SB | 64 | 0.948 [0.921, 0.969] | 0.569 | 3870 | 0.977 [0.973, 0.980] | 0.605 | 12540 | 0.963 [0.961, 0.965] | 0.592 | 15 | n/a | n/a | 0.028 [0.008, 0.055] | 0.014 [-0.006, 0.041] | n/a |
| STach | 82 | 0.994 [0.990, 0.997] | 0.598 | 1481 | 0.986 [0.983, 0.988] | 0.463 | 4917 | 0.983 [0.981, 0.985] | 0.452 | 37 | 0.955 [0.934, 0.973] | 0.491 | -0.008 [-0.012, -0.003] | -0.010 [-0.014, -0.006] | -0.039 [-0.060, -0.021] |
| SA | 72 | 0.725 [0.654, 0.791] | 0.657 | 0 | n/a | n/a | 1849 | 0.701 [0.690, 0.713] | 0.678 | n/a | n/a | n/a | n/a | -0.023 [-0.092, 0.045] | n/a |
| IAVB | 79 | 0.862 [0.817, 0.901] | 0.782 | 246 | 0.794 [0.766, 0.819] | 0.677 | 881 | 0.770 [0.756, 0.784] | 0.694 | 28 | 0.806 [0.712, 0.889] | 0.693 | -0.068 [-0.116, -0.017] | -0.092 [-0.135, -0.044] | -0.055 [-0.161, 0.042] |
| RBBB | 54 | 0.996 [0.993, 0.998] | 0.746 | 449 | 0.977 [0.969, 0.983] | 0.704 | 1276 | 0.989 [0.987, 0.991] | 0.727 | 34 | 0.964 [0.907, 0.993] | 0.728 | -0.020 [-0.028, -0.012] | -0.007 [-0.010, -0.004] | -0.032 [-0.089, -0.003] |
| LVH | 233 | 0.867 [0.843, 0.889] | 0.641 | 15 | n/a | n/a | 627 | 0.911 [0.902, 0.922] | 0.698 | n/a | n/a | n/a | n/a | 0.045 [0.020, 0.070] | n/a |
| PVC | 114 | 0.989 [0.985, 0.993] | 0.676 | 293 | 0.967 [0.951, 0.979] | 0.685 | 1067 | 0.963 [0.956, 0.970] | 0.688 | n/a | n/a | n/a | -0.022 [-0.038, -0.010] | -0.026 [-0.035, -0.018] | n/a |
| PAC | 39 | 0.732 [0.646, 0.803] | 0.684 | 257 | 0.687 [0.655, 0.718] | 0.709 | 1037 | 0.701 [0.686, 0.716] | 0.729 | n/a | n/a | n/a | -0.045 [-0.126, 0.045] | -0.031 [-0.105, 0.055] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.917 [0.904, 0.929] | 0.681 |  | 0.907 [0.902, 0.913] | 0.659 |  |  |  |  |  |  | -0.010 [-0.023, 0.004] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.893 [0.881, 0.905] | 0.675 |  |  |  |  | 0.883 [0.880, 0.885] | 0.669 |  |  |  |  | -0.010 [-0.023, 0.002] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.917 [0.904, 0.929] | 0.681 |  | 0.907 [0.902, 0.913] | 0.659 |  | 0.902 [0.899, 0.904] | 0.664 |  |  |  | -0.010 [-0.023, 0.004] | -0.016 [-0.027, -0.003] |  |
| macro, all four (3 labels) |  | 0.951 [0.935, 0.963] | 0.709 |  | 0.919 [0.909, 0.928] | 0.615 |  | 0.914 [0.909, 0.919] | 0.624 |  | 0.908 [0.871, 0.942] | 0.637 | -0.032 [-0.048, -0.015] | -0.036 [-0.050, -0.021] | -0.042 [-0.082, -0.005] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
