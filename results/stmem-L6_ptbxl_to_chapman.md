# stmem-L6 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem-L6 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.985 [0.973, 0.995] | 0.773 | 2223 | 0.995 [0.994, 0.996] | 0.783 | 7581 | 0.996 [0.995, 0.996] | 0.781 | 0.009 [0.000, 0.021] | 0.010 [0.001, 0.022] |
| SR | 1666 | 0.905 [0.886, 0.921] | 0.621 | 1803 | 0.905 [0.899, 0.911] | 0.647 | 5948 | 0.883 [0.880, 0.888] | 0.653 | 0.001 [-0.017, 0.021] | -0.021 [-0.037, -0.001] |
| SB | 64 | 0.957 [0.933, 0.976] | 0.569 | 3870 | 0.969 [0.966, 0.972] | 0.605 | 12540 | 0.934 [0.931, 0.937] | 0.592 | 0.012 [-0.007, 0.035] | -0.023 [-0.042, 0.001] |
| STach | 82 | 0.993 [0.987, 0.997] | 0.598 | 1481 | 0.993 [0.992, 0.995] | 0.463 | 4917 | 0.988 [0.987, 0.990] | 0.452 | 0.000 [-0.004, 0.007] | -0.005 [-0.010, 0.002] |
| SA | 72 | 0.949 [0.928, 0.965] | 0.657 | 0 | n/a | n/a | 1849 | 0.964 [0.960, 0.968] | 0.678 | n/a | 0.016 [-0.002, 0.035] |
| IAVB | 79 | 0.983 [0.977, 0.988] | 0.782 | 246 | 0.968 [0.963, 0.973] | 0.677 | 881 | 0.972 [0.969, 0.975] | 0.694 | -0.015 [-0.023, -0.006] | -0.011 [-0.018, -0.005] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.985 [0.979, 0.991] | 0.704 | 1276 | 0.995 [0.992, 0.997] | 0.727 | -0.013 [-0.019, -0.007] | -0.003 [-0.006, -0.001] |
| LVH | 233 | 0.920 [0.905, 0.935] | 0.641 | 15 | n/a | n/a | 627 | 0.828 [0.812, 0.844] | 0.698 | n/a | -0.092 [-0.112, -0.070] |
| PVC | 114 | 0.993 [0.990, 0.996] | 0.676 | 293 | 0.976 [0.965, 0.985] | 0.685 | 1067 | 0.965 [0.958, 0.971] | 0.688 | -0.018 [-0.029, -0.008] | -0.028 [-0.036, -0.021] |
| PAC | 39 | 0.976 [0.966, 0.984] | 0.684 | 257 | 0.956 [0.939, 0.970] | 0.709 | 1037 | 0.949 [0.941, 0.956] | 0.729 | -0.019 [-0.039, -0.002] | -0.026 [-0.038, -0.014] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.974 [0.969, 0.978] | 0.681 |  | 0.968 [0.965, 0.971] | 0.659 |  |  |  | -0.005 [-0.010, 0.000] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.966 [0.961, 0.970] | 0.675 |  |  |  |  | 0.947 [0.945, 0.950] | 0.669 |  | -0.019 [-0.023, -0.013] |
| macro, all three (8 labels) |  | 0.974 [0.969, 0.978] | 0.681 |  | 0.968 [0.965, 0.971] | 0.659 |  | 0.960 [0.959, 0.962] | 0.664 | -0.005 [-0.010, 0.000] | -0.014 [-0.018, -0.009] |

Macro AUROC over labels scored in all three test sets is 0.974 [0.969, 0.978] on ptbxl_fold10, 0.968 [0.965, 0.971] on chapman_shaoxing, 0.960 [0.959, 0.962] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.005 [-0.010, 0.000] over 8 labels; chapman_ningbo -0.019 [-0.023, -0.013] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.019), PVC (-0.018), IAVB (-0.015); chapman_ningbo: LVH (-0.092), PVC (-0.028), PAC (-0.026).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.
