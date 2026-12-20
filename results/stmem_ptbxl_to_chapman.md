# stmem linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](stmem_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.988 [0.979, 0.996] | 0.773 | 2223 | 0.994 [0.993, 0.995] | 0.783 | 7581 | 0.989 [0.987, 0.990] | 0.781 | 13 | n/a | n/a | 0.006 [-0.002, 0.015] | 0.000 [-0.007, 0.010] | n/a |
| SR | 1666 | 0.908 [0.891, 0.923] | 0.621 | 1803 | 0.889 [0.882, 0.895] | 0.647 | 5948 | 0.864 [0.860, 0.869] | 0.653 | n/a | n/a | n/a | -0.019 [-0.035, -0.002] | -0.044 [-0.059, -0.026] | n/a |
| SB | 64 | 0.962 [0.936, 0.979] | 0.569 | 3870 | 0.989 [0.987, 0.991] | 0.605 | 12540 | 0.969 [0.967, 0.971] | 0.592 | 15 | n/a | n/a | 0.027 [0.009, 0.052] | 0.007 [-0.010, 0.031] | n/a |
| STach | 82 | 0.992 [0.985, 0.997] | 0.598 | 1481 | 0.992 [0.990, 0.994] | 0.463 | 4917 | 0.983 [0.981, 0.985] | 0.452 | 37 | 0.962 [0.945, 0.977] | 0.491 | -0.000 [-0.006, 0.007] | -0.010 [-0.015, -0.002] | -0.030 [-0.048, -0.014] |
| SA | 72 | 0.947 [0.925, 0.964] | 0.657 | 0 | n/a | n/a | 1849 | 0.957 [0.953, 0.961] | 0.678 | n/a | n/a | n/a | n/a | 0.011 [-0.007, 0.033] | n/a |
| IAVB | 79 | 0.985 [0.979, 0.990] | 0.782 | 246 | 0.972 [0.966, 0.977] | 0.677 | 881 | 0.975 [0.972, 0.978] | 0.694 | 28 | 0.986 [0.977, 0.994] | 0.693 | -0.013 [-0.021, -0.005] | -0.010 [-0.016, -0.003] | 0.001 [-0.009, 0.011] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.979 [0.971, 0.985] | 0.704 | 1276 | 0.992 [0.989, 0.995] | 0.727 | 34 | 0.992 [0.983, 0.999] | 0.728 | -0.019 [-0.026, -0.012] | -0.005 [-0.009, -0.002] | -0.006 [-0.015, 0.002] |
| LVH | 233 | 0.915 [0.898, 0.930] | 0.641 | 15 | n/a | n/a | 627 | 0.802 [0.785, 0.819] | 0.698 | n/a | n/a | n/a | n/a | -0.114 [-0.137, -0.089] | n/a |
| PVC | 114 | 0.993 [0.990, 0.996] | 0.676 | 293 | 0.970 [0.957, 0.981] | 0.685 | 1067 | 0.959 [0.951, 0.966] | 0.688 | n/a | n/a | n/a | -0.023 [-0.037, -0.011] | -0.034 [-0.042, -0.026] | n/a |
| PAC | 39 | 0.970 [0.956, 0.981] | 0.684 | 257 | 0.936 [0.919, 0.952] | 0.709 | 1037 | 0.925 [0.914, 0.934] | 0.729 | n/a | n/a | n/a | -0.034 [-0.054, -0.012] | -0.045 [-0.061, -0.029] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.974 [0.969, 0.978] | 0.681 |  | 0.965 [0.962, 0.968] | 0.659 |  |  |  |  |  |  | -0.009 [-0.014, -0.004] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.966 [0.961, 0.970] | 0.675 |  |  |  |  | 0.941 [0.939, 0.944] | 0.669 |  |  |  |  | -0.024 [-0.029, -0.019] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.974 [0.969, 0.978] | 0.681 |  | 0.965 [0.962, 0.968] | 0.659 |  | 0.957 [0.955, 0.959] | 0.664 |  |  |  | -0.009 [-0.014, -0.004] | -0.017 [-0.022, -0.012] |  |
| macro, all four (3 labels) |  | 0.992 [0.988, 0.994] | 0.709 |  | 0.981 [0.978, 0.984] | 0.615 |  | 0.983 [0.982, 0.985] | 0.624 |  | 0.980 [0.973, 0.987] | 0.637 | -0.011 [-0.015, -0.006] | -0.008 [-0.011, -0.005] | -0.012 [-0.019, -0.004] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
