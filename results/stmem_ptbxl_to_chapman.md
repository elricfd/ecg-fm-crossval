# stmem linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929), codetest (n=823). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman and CODE-test, which has one exam per patient), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman). CODE-test 827 records, 4 aged under 18 removed, 0 with missing age. CODE-test annotates 5 of the labels; the others are not annotated (n/a), never counted as negative.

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

Macro AUROC over the 8 labels scored in ptbxl_fold10, chapman_shaoxing, chapman_ningbo is 0.974 [0.969, 0.978] on ptbxl_fold10, 0.965 [0.962, 0.968] on chapman_shaoxing, 0.957 [0.955, 0.959] on chapman_ningbo.
Macro AUROC over the 3 labels scored in all four test sets (STach,IAVB,RBBB) is 0.992 [0.988, 0.994] on ptbxl_fold10, 0.981 [0.978, 0.984] on chapman_shaoxing, 0.983 [0.982, 0.985] on chapman_ningbo, 0.980 [0.973, 0.987] on codetest.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.009 [-0.014, -0.004] over 8 labels; chapman_ningbo -0.024 [-0.029, -0.019] over 10 labels; codetest -0.012 [-0.019, -0.004] over 3 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.034), PVC (-0.023), RBBB (-0.019); chapman_ningbo: LVH (-0.114), PAC (-0.045), SR (-0.044); codetest: STach (-0.030), RBBB (-0.006), IAVB (+0.001).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo, 0.637 on codetest over the same labels (the shared-label macro on codetest); the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored (fewer than 20 positives): SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives); AF_AFL on codetest (13 positives); SB on codetest (15 positives). Not annotated in codetest: SR, SA, LVH, PVC, PAC.
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not. CODE-test exams (April-September 2018) postdate the CODE-15 collection period (2010-2016); patient-level overlap with CODE-15 is not documented.
