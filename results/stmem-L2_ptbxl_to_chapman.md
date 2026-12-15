# stmem-L2 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem-L2 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.967 [0.944, 0.984] | 0.773 | 2223 | 0.957 [0.953, 0.961] | 0.783 | 7581 | 0.972 [0.970, 0.973] | 0.781 | -0.010 [-0.027, 0.013] | 0.004 [-0.013, 0.028] |
| SR | 1666 | 0.826 [0.800, 0.849] | 0.621 | 1803 | 0.853 [0.845, 0.861] | 0.647 | 5948 | 0.823 [0.818, 0.828] | 0.653 | 0.028 [0.003, 0.055] | -0.002 [-0.026, 0.023] |
| SB | 64 | 0.947 [0.927, 0.964] | 0.569 | 3870 | 0.927 [0.922, 0.932] | 0.605 | 12540 | 0.883 [0.879, 0.886] | 0.592 | -0.019 [-0.037, 0.001] | -0.064 [-0.082, -0.044] |
| STach | 82 | 0.983 [0.968, 0.992] | 0.598 | 1481 | 0.965 [0.961, 0.969] | 0.463 | 4917 | 0.944 [0.939, 0.948] | 0.452 | -0.018 [-0.028, -0.003] | -0.040 [-0.050, -0.024] |
| SA | 72 | 0.640 [0.573, 0.704] | 0.657 | 0 | n/a | n/a | 1849 | 0.672 [0.660, 0.682] | 0.678 | n/a | 0.032 [-0.035, 0.101] |
| IAVB | 79 | 0.946 [0.929, 0.962] | 0.782 | 246 | 0.845 [0.820, 0.869] | 0.677 | 881 | 0.829 [0.817, 0.840] | 0.694 | -0.101 [-0.131, -0.072] | -0.118 [-0.138, -0.098] |
| RBBB | 54 | 0.996 [0.994, 0.998] | 0.746 | 449 | 0.960 [0.948, 0.971] | 0.704 | 1276 | 0.977 [0.972, 0.982] | 0.727 | -0.036 [-0.048, -0.025] | -0.019 [-0.024, -0.014] |
| LVH | 233 | 0.873 [0.850, 0.892] | 0.641 | 15 | n/a | n/a | 627 | 0.828 [0.811, 0.844] | 0.698 | n/a | -0.045 [-0.070, -0.017] |
| PVC | 114 | 0.902 [0.869, 0.931] | 0.676 | 293 | 0.855 [0.828, 0.879] | 0.685 | 1067 | 0.840 [0.825, 0.854] | 0.688 | -0.047 [-0.087, -0.005] | -0.061 [-0.097, -0.025] |
| PAC | 39 | 0.731 [0.662, 0.804] | 0.684 | 257 | 0.675 [0.641, 0.708] | 0.709 | 1037 | 0.670 [0.654, 0.687] | 0.729 | -0.055 [-0.138, 0.020] | -0.061 [-0.136, 0.010] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.912 [0.901, 0.924] | 0.681 |  | 0.880 [0.873, 0.886] | 0.659 |  |  |  | -0.032 [-0.046, -0.020] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.881 [0.870, 0.893] | 0.675 |  |  |  |  | 0.844 [0.840, 0.847] | 0.669 |  | -0.037 [-0.050, -0.026] |
| macro, all three (8 labels) |  | 0.912 [0.901, 0.924] | 0.681 |  | 0.880 [0.873, 0.886] | 0.659 |  | 0.867 [0.864, 0.871] | 0.664 | -0.032 [-0.046, -0.020] | -0.045 [-0.057, -0.034] |

Macro AUROC over labels scored in all three test sets is 0.912 [0.901, 0.924] on ptbxl_fold10, 0.880 [0.873, 0.886] on chapman_shaoxing, 0.867 [0.864, 0.871] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.032 [-0.046, -0.020] over 8 labels; chapman_ningbo -0.037 [-0.050, -0.026] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.101), PAC (-0.055), PVC (-0.047); chapman_ningbo: IAVB (-0.118), SB (-0.064), PVC (-0.061).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for SA on ptbxl_fold10, PAC on chapman_shaoxing, SA on chapman_ningbo, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.
