# ecgfm-L12-w5 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](ecgfm-L12-w5_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.969 [0.948, 0.987] | 0.773 | 2223 | 0.963 [0.960, 0.967] | 0.783 | 7581 | 0.947 [0.944, 0.950] | 0.781 | 13 | n/a | n/a | -0.006 [-0.024, 0.016] | -0.023 [-0.040, -0.000] | n/a |
| SR | 1666 | 0.868 [0.846, 0.889] | 0.621 | 1803 | 0.887 [0.880, 0.894] | 0.647 | 5948 | 0.865 [0.860, 0.870] | 0.653 | n/a | n/a | n/a | 0.019 [-0.002, 0.042] | -0.003 [-0.024, 0.020] | n/a |
| SB | 64 | 0.957 [0.933, 0.976] | 0.569 | 3870 | 0.878 [0.871, 0.885] | 0.605 | 12540 | 0.862 [0.858, 0.866] | 0.592 | 15 | n/a | n/a | -0.079 [-0.099, -0.055] | -0.095 [-0.114, -0.071] | n/a |
| STach | 82 | 0.994 [0.989, 0.997] | 0.598 | 1481 | 0.971 [0.967, 0.976] | 0.463 | 4917 | 0.964 [0.962, 0.967] | 0.452 | 37 | 0.997 [0.992, 1.000] | 0.491 | -0.023 [-0.028, -0.016] | -0.030 [-0.034, -0.024] | 0.003 [-0.003, 0.009] |
| SA | 72 | 0.811 [0.764, 0.856] | 0.657 | 0 | n/a | n/a | 1849 | 0.679 [0.669, 0.690] | 0.678 | n/a | n/a | n/a | n/a | -0.132 [-0.180, -0.081] | n/a |
| IAVB | 79 | 0.980 [0.972, 0.986] | 0.782 | 246 | 0.920 [0.905, 0.933] | 0.677 | 881 | 0.909 [0.901, 0.918] | 0.694 | 28 | 0.980 [0.966, 0.991] | 0.693 | -0.060 [-0.076, -0.044] | -0.070 [-0.081, -0.059] | 0.000 [-0.016, 0.014] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.893 [0.875, 0.912] | 0.704 | 1276 | 0.927 [0.919, 0.936] | 0.727 | 34 | 0.974 [0.943, 0.996] | 0.728 | -0.104 [-0.122, -0.085] | -0.070 [-0.079, -0.062] | -0.023 [-0.055, -0.001] |
| LVH | 233 | 0.879 [0.855, 0.900] | 0.641 | 15 | n/a | n/a | 627 | 0.854 [0.838, 0.870] | 0.698 | n/a | n/a | n/a | n/a | -0.025 [-0.051, 0.004] | n/a |
| PVC | 114 | 0.904 [0.868, 0.937] | 0.676 | 293 | 0.771 [0.745, 0.797] | 0.685 | 1067 | 0.767 [0.752, 0.782] | 0.688 | n/a | n/a | n/a | -0.133 [-0.175, -0.086] | -0.137 [-0.172, -0.097] | n/a |
| PAC | 39 | 0.879 [0.823, 0.920] | 0.684 | 257 | 0.742 [0.711, 0.771] | 0.709 | 1037 | 0.733 [0.717, 0.748] | 0.729 | n/a | n/a | n/a | -0.137 [-0.190, -0.077] | -0.145 [-0.190, -0.086] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.943 [0.934, 0.951] | 0.681 |  | 0.878 [0.872, 0.885] | 0.659 |  |  |  |  |  |  | -0.065 [-0.076, -0.054] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.924 [0.914, 0.932] | 0.675 |  |  |  |  | 0.851 [0.848, 0.854] | 0.669 |  |  |  |  | -0.073 [-0.081, -0.063] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.943 [0.934, 0.951] | 0.681 |  | 0.878 [0.872, 0.885] | 0.659 |  | 0.872 [0.869, 0.875] | 0.664 |  |  |  | -0.065 [-0.076, -0.054] | -0.072 [-0.080, -0.061] |  |
| macro, all four (3 labels) |  | 0.990 [0.987, 0.993] | 0.709 |  | 0.928 [0.921, 0.936] | 0.615 |  | 0.934 [0.930, 0.938] | 0.624 |  | 0.984 [0.972, 0.992] | 0.637 | -0.062 [-0.070, -0.054] | -0.057 [-0.062, -0.052] | -0.007 [-0.018, 0.003] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
