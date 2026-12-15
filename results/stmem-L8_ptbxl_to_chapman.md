# stmem-L8 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem-L8 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.988 [0.978, 0.995] | 0.773 | 2223 | 0.996 [0.995, 0.996] | 0.783 | 7581 | 0.995 [0.994, 0.995] | 0.781 | 0.008 [0.000, 0.017] | 0.007 [-0.001, 0.016] |
| SR | 1666 | 0.910 [0.893, 0.926] | 0.621 | 1803 | 0.873 [0.866, 0.880] | 0.647 | 5948 | 0.851 [0.847, 0.856] | 0.653 | -0.037 [-0.054, -0.019] | -0.059 [-0.075, -0.041] |
| SB | 64 | 0.961 [0.939, 0.978] | 0.569 | 3870 | 0.958 [0.955, 0.962] | 0.605 | 12540 | 0.927 [0.924, 0.930] | 0.592 | -0.003 [-0.021, 0.019] | -0.035 [-0.052, -0.013] |
| STach | 82 | 0.992 [0.983, 0.998] | 0.598 | 1481 | 0.993 [0.991, 0.995] | 0.463 | 4917 | 0.989 [0.988, 0.991] | 0.452 | 0.001 [-0.005, 0.010] | -0.003 [-0.009, 0.006] |
| SA | 72 | 0.949 [0.928, 0.965] | 0.657 | 0 | n/a | n/a | 1849 | 0.966 [0.963, 0.969] | 0.678 | n/a | 0.017 [0.000, 0.037] |
| IAVB | 79 | 0.985 [0.978, 0.990] | 0.782 | 246 | 0.973 [0.967, 0.978] | 0.677 | 881 | 0.973 [0.970, 0.977] | 0.694 | -0.012 [-0.020, -0.004] | -0.011 [-0.017, -0.004] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.979 [0.972, 0.986] | 0.704 | 1276 | 0.991 [0.988, 0.995] | 0.727 | -0.018 [-0.026, -0.011] | -0.007 [-0.010, -0.003] |
| LVH | 233 | 0.924 [0.908, 0.939] | 0.641 | 15 | n/a | n/a | 627 | 0.824 [0.808, 0.839] | 0.698 | n/a | -0.100 [-0.120, -0.079] |
| PVC | 114 | 0.993 [0.990, 0.996] | 0.676 | 293 | 0.974 [0.961, 0.985] | 0.685 | 1067 | 0.977 [0.971, 0.981] | 0.688 | -0.020 [-0.033, -0.008] | -0.017 [-0.023, -0.011] |
| PAC | 39 | 0.973 [0.962, 0.982] | 0.684 | 257 | 0.953 [0.936, 0.967] | 0.709 | 1037 | 0.942 [0.934, 0.949] | 0.729 | -0.020 [-0.041, -0.002] | -0.031 [-0.044, -0.017] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.975 [0.971, 0.979] | 0.681 |  | 0.962 [0.959, 0.965] | 0.659 |  |  |  | -0.013 [-0.018, -0.007] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.967 [0.963, 0.971] | 0.675 |  |  |  |  | 0.944 [0.941, 0.946] | 0.669 |  | -0.024 [-0.028, -0.019] |
| macro, all three (8 labels) |  | 0.975 [0.971, 0.979] | 0.681 |  | 0.962 [0.959, 0.965] | 0.659 |  | 0.956 [0.954, 0.957] | 0.664 | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] |

Macro AUROC over labels scored in all three test sets is 0.975 [0.971, 0.979] on ptbxl_fold10, 0.962 [0.959, 0.965] on chapman_shaoxing, 0.956 [0.954, 0.957] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.013 [-0.018, -0.007] over 8 labels; chapman_ningbo -0.024 [-0.028, -0.019] over 10 labels.
Largest per-label drops: chapman_shaoxing: SR (-0.037), PAC (-0.020), PVC (-0.020); chapman_ningbo: LVH (-0.100), SR (-0.059), SB (-0.035).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.
