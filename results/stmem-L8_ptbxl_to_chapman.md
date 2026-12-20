# stmem-L8 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](stmem-L8_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.988 [0.978, 0.995] | 0.773 | 2223 | 0.996 [0.995, 0.996] | 0.783 | 7581 | 0.995 [0.994, 0.995] | 0.781 | 13 | n/a | n/a | 0.008 [0.000, 0.017] | 0.007 [-0.001, 0.016] | n/a |
| SR | 1666 | 0.910 [0.893, 0.926] | 0.621 | 1803 | 0.873 [0.866, 0.880] | 0.647 | 5948 | 0.851 [0.847, 0.856] | 0.653 | n/a | n/a | n/a | -0.037 [-0.054, -0.019] | -0.059 [-0.075, -0.041] | n/a |
| SB | 64 | 0.961 [0.939, 0.978] | 0.569 | 3870 | 0.958 [0.955, 0.962] | 0.605 | 12540 | 0.927 [0.924, 0.930] | 0.592 | 15 | n/a | n/a | -0.003 [-0.021, 0.019] | -0.035 [-0.052, -0.013] | n/a |
| STach | 82 | 0.992 [0.983, 0.998] | 0.598 | 1481 | 0.993 [0.991, 0.995] | 0.463 | 4917 | 0.989 [0.988, 0.991] | 0.452 | 37 | 0.946 [0.928, 0.965] | 0.491 | 0.001 [-0.005, 0.010] | -0.003 [-0.009, 0.006] | -0.046 [-0.066, -0.027] |
| SA | 72 | 0.949 [0.928, 0.965] | 0.657 | 0 | n/a | n/a | 1849 | 0.966 [0.963, 0.969] | 0.678 | n/a | n/a | n/a | n/a | 0.017 [0.000, 0.037] | n/a |
| IAVB | 79 | 0.985 [0.978, 0.990] | 0.782 | 246 | 0.973 [0.967, 0.978] | 0.677 | 881 | 0.973 [0.970, 0.977] | 0.694 | 28 | 0.964 [0.946, 0.978] | 0.693 | -0.012 [-0.020, -0.004] | -0.011 [-0.017, -0.004] | -0.021 [-0.039, -0.005] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.979 [0.972, 0.986] | 0.704 | 1276 | 0.991 [0.988, 0.995] | 0.727 | 34 | 0.996 [0.992, 0.999] | 0.728 | -0.018 [-0.026, -0.011] | -0.007 [-0.010, -0.003] | -0.001 [-0.006, 0.002] |
| LVH | 233 | 0.924 [0.908, 0.939] | 0.641 | 15 | n/a | n/a | 627 | 0.824 [0.808, 0.839] | 0.698 | n/a | n/a | n/a | n/a | -0.100 [-0.120, -0.079] | n/a |
| PVC | 114 | 0.993 [0.990, 0.996] | 0.676 | 293 | 0.974 [0.961, 0.985] | 0.685 | 1067 | 0.977 [0.971, 0.981] | 0.688 | n/a | n/a | n/a | -0.020 [-0.033, -0.008] | -0.017 [-0.023, -0.011] | n/a |
| PAC | 39 | 0.973 [0.962, 0.982] | 0.684 | 257 | 0.953 [0.936, 0.967] | 0.709 | 1037 | 0.942 [0.934, 0.949] | 0.729 | n/a | n/a | n/a | -0.020 [-0.041, -0.002] | -0.031 [-0.044, -0.017] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.975 [0.971, 0.979] | 0.681 |  | 0.962 [0.959, 0.965] | 0.659 |  |  |  |  |  |  | -0.013 [-0.018, -0.007] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.967 [0.963, 0.971] | 0.675 |  |  |  |  | 0.944 [0.941, 0.946] | 0.669 |  |  |  |  | -0.024 [-0.028, -0.019] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.975 [0.971, 0.979] | 0.681 |  | 0.962 [0.959, 0.965] | 0.659 |  | 0.956 [0.954, 0.957] | 0.664 |  |  |  | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] |  |
| macro, all four (3 labels) |  | 0.992 [0.988, 0.994] | 0.709 |  | 0.982 [0.979, 0.985] | 0.615 |  | 0.985 [0.983, 0.986] | 0.624 |  | 0.969 [0.960, 0.977] | 0.637 | -0.010 [-0.014, -0.005] | -0.007 [-0.010, -0.003] | -0.023 [-0.032, -0.014] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
