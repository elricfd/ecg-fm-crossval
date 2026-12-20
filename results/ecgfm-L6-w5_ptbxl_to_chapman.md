# ecgfm-L6-w5 linear probes

AUROC with 95% intervals from 1,000 bootstrap samples. Drop is external AUROC minus PTB-XL fold 10. The baseline uses age and sex. Each label needs 20 positives per test set.

Test sample (ptbxl_fold10 2,185, chapman_shaoxing 10,090, chapman_ningbo 32,929, codetest 823). All probes fitted without convergence warnings.

PTB-XL excluded 133 minors from 21,799 records. Chapman excluded 2,131 of 45,150 (87 duplicates and 2,097 minors, with overlap). The analysis kept records with missing ages (293 in PTB-XL and 55 in Chapman).

CODE-test excluded 4 minors from 827 records. Age was missing for 0 records. Unannotated labels count as missing.

[Data](ecgfm-L6-w5_ptbxl_to_chapman.csv) · [Methods](../FINDINGS.md#probe-training-and-test-sets) · [Pretraining](../FINDINGS.md#pretraining-overlap)

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | codetest n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo | drop codetest |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.980 [0.965, 0.992] | 0.773 | 2223 | 0.991 [0.990, 0.992] | 0.783 | 7581 | 0.987 [0.986, 0.989] | 0.781 | 13 | n/a | n/a | 0.011 [-0.001, 0.026] | 0.007 [-0.005, 0.023] | n/a |
| SR | 1666 | 0.879 [0.859, 0.896] | 0.621 | 1803 | 0.834 [0.826, 0.843] | 0.647 | 5948 | 0.819 [0.814, 0.824] | 0.653 | n/a | n/a | n/a | -0.044 [-0.064, -0.022] | -0.060 [-0.079, -0.041] | n/a |
| SB | 64 | 0.963 [0.943, 0.979] | 0.569 | 3870 | 0.987 [0.985, 0.989] | 0.605 | 12540 | 0.970 [0.968, 0.972] | 0.592 | 15 | n/a | n/a | 0.024 [0.008, 0.044] | 0.007 [-0.009, 0.027] | n/a |
| STach | 82 | 0.990 [0.978, 0.996] | 0.598 | 1481 | 0.982 [0.979, 0.985] | 0.463 | 4917 | 0.990 [0.988, 0.991] | 0.452 | 37 | 0.995 [0.990, 0.999] | 0.491 | -0.008 [-0.015, 0.004] | -0.000 [-0.007, 0.011] | 0.005 [-0.003, 0.017] |
| SA | 72 | 0.880 [0.836, 0.920] | 0.657 | 0 | n/a | n/a | 1849 | 0.904 [0.897, 0.911] | 0.678 | n/a | n/a | n/a | n/a | 0.024 [-0.018, 0.069] | n/a |
| IAVB | 79 | 0.964 [0.952, 0.975] | 0.782 | 246 | 0.933 [0.920, 0.946] | 0.677 | 881 | 0.913 [0.905, 0.922] | 0.694 | 28 | 0.973 [0.944, 0.991] | 0.693 | -0.031 [-0.048, -0.013] | -0.051 [-0.065, -0.036] | 0.009 [-0.023, 0.032] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.982 [0.975, 0.989] | 0.704 | 1276 | 0.993 [0.990, 0.995] | 0.727 | 34 | 0.996 [0.992, 0.999] | 0.728 | -0.016 [-0.024, -0.009] | -0.005 [-0.009, -0.002] | -0.002 [-0.006, 0.002] |
| LVH | 233 | 0.893 [0.873, 0.912] | 0.641 | 15 | n/a | n/a | 627 | 0.887 [0.874, 0.899] | 0.698 | n/a | n/a | n/a | n/a | -0.006 [-0.028, 0.017] | n/a |
| PVC | 114 | 0.944 [0.916, 0.968] | 0.676 | 293 | 0.886 [0.861, 0.908] | 0.685 | 1067 | 0.898 [0.886, 0.910] | 0.688 | n/a | n/a | n/a | -0.058 [-0.092, -0.022] | -0.046 [-0.073, -0.016] | n/a |
| PAC | 39 | 0.942 [0.910, 0.970] | 0.684 | 257 | 0.823 [0.794, 0.850] | 0.709 | 1037 | 0.836 [0.822, 0.849] | 0.729 | n/a | n/a | n/a | -0.120 [-0.160, -0.076] | -0.107 [-0.138, -0.072] | n/a |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.958 [0.950, 0.964] | 0.681 |  | 0.927 [0.922, 0.932] | 0.659 |  |  |  |  |  |  | -0.030 [-0.039, -0.021] |  |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.943 [0.936, 0.950] | 0.675 |  |  |  |  | 0.920 [0.917, 0.922] | 0.669 |  |  |  |  | -0.024 [-0.031, -0.015] |  |
| macro, ptbxl_fold10 + Chapman sites (8 labels) |  | 0.958 [0.950, 0.964] | 0.681 |  | 0.927 [0.922, 0.932] | 0.659 |  | 0.926 [0.923, 0.928] | 0.664 |  |  |  | -0.030 [-0.039, -0.021] | -0.032 [-0.039, -0.024] |  |
| macro, all four (3 labels) |  | 0.984 [0.978, 0.989] | 0.709 |  | 0.966 [0.961, 0.971] | 0.615 |  | 0.965 [0.962, 0.968] | 0.624 |  | 0.988 [0.979, 0.995] | 0.637 | -0.018 [-0.025, -0.011] | -0.019 [-0.024, -0.013] | 0.004 [-0.007, 0.013] |

The four-dataset comparison averages AUROC over STach, IAVB, RBBB.
