# stmem-L4 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem-L4 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.984 [0.972, 0.994] | 0.773 | 2223 | 0.990 [0.989, 0.992] | 0.783 | 7581 | 0.995 [0.995, 0.996] | 0.781 | 0.006 [-0.003, 0.018] | 0.011 [0.002, 0.023] |
| SR | 1666 | 0.878 [0.856, 0.896] | 0.621 | 1803 | 0.943 [0.939, 0.948] | 0.647 | 5948 | 0.919 [0.916, 0.923] | 0.653 | 0.066 [0.046, 0.088] | 0.042 [0.022, 0.063] |
| SB | 64 | 0.957 [0.936, 0.974] | 0.569 | 3870 | 0.950 [0.946, 0.954] | 0.605 | 12540 | 0.931 [0.929, 0.934] | 0.592 | -0.007 [-0.025, 0.014] | -0.026 [-0.043, -0.005] |
| STach | 82 | 0.994 [0.990, 0.998] | 0.598 | 1481 | 0.994 [0.992, 0.995] | 0.463 | 4917 | 0.991 [0.990, 0.992] | 0.452 | -0.000 [-0.004, 0.004] | -0.004 [-0.007, 0.001] |
| SA | 72 | 0.841 [0.795, 0.881] | 0.657 | 0 | n/a | n/a | 1849 | 0.819 [0.809, 0.829] | 0.678 | n/a | -0.022 [-0.064, 0.023] |
| IAVB | 79 | 0.981 [0.974, 0.987] | 0.782 | 246 | 0.941 [0.931, 0.951] | 0.677 | 881 | 0.944 [0.939, 0.949] | 0.694 | -0.040 [-0.052, -0.027] | -0.037 [-0.045, -0.028] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.989 [0.985, 0.992] | 0.704 | 1276 | 0.996 [0.994, 0.997] | 0.727 | -0.008 [-0.012, -0.004] | -0.002 [-0.004, 0.000] |
| LVH | 233 | 0.904 [0.885, 0.922] | 0.641 | 15 | n/a | n/a | 627 | 0.821 [0.805, 0.836] | 0.698 | n/a | -0.083 [-0.105, -0.059] |
| PVC | 114 | 0.992 [0.989, 0.995] | 0.676 | 293 | 0.973 [0.960, 0.983] | 0.685 | 1067 | 0.963 [0.956, 0.970] | 0.688 | -0.019 [-0.032, -0.009] | -0.029 [-0.037, -0.021] |
| PAC | 39 | 0.919 [0.887, 0.948] | 0.684 | 257 | 0.875 [0.851, 0.897] | 0.709 | 1037 | 0.863 [0.850, 0.876] | 0.729 | -0.045 [-0.081, -0.005] | -0.056 [-0.087, -0.022] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.963 [0.957, 0.968] | 0.681 |  | 0.957 [0.953, 0.961] | 0.659 |  |  |  | -0.006 [-0.012, 0.002] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.945 [0.938, 0.951] | 0.675 |  |  |  |  | 0.924 [0.922, 0.927] | 0.669 |  | -0.021 [-0.027, -0.013] |
| macro, all three (8 labels) |  | 0.963 [0.957, 0.968] | 0.681 |  | 0.957 [0.953, 0.961] | 0.659 |  | 0.950 [0.948, 0.952] | 0.664 | -0.006 [-0.012, 0.002] | -0.013 [-0.018, -0.006] |

Macro AUROC over labels scored in all three test sets is 0.963 [0.957, 0.968] on ptbxl_fold10, 0.957 [0.953, 0.961] on chapman_shaoxing, 0.950 [0.948, 0.952] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.006 [-0.012, 0.002] over 8 labels; chapman_ningbo -0.021 [-0.027, -0.013] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.045), IAVB (-0.040), PVC (-0.019); chapman_ningbo: LVH (-0.083), PAC (-0.056), IAVB (-0.037).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.
