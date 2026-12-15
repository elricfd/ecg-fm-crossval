# hubert-cnn linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-cnn embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.966 [0.947, 0.981] | 0.773 | 2223 | 0.957 [0.953, 0.961] | 0.783 | 7581 | 0.972 [0.970, 0.974] | 0.781 | -0.009 [-0.023, 0.010] | 0.007 [-0.008, 0.025] |
| SR | 1666 | 0.848 [0.825, 0.868] | 0.621 | 1803 | 0.900 [0.894, 0.906] | 0.647 | 5948 | 0.867 [0.863, 0.872] | 0.653 | 0.053 [0.030, 0.076] | 0.020 [-0.002, 0.042] |
| SB | 64 | 0.952 [0.926, 0.971] | 0.569 | 3870 | 0.978 [0.975, 0.980] | 0.605 | 12540 | 0.945 [0.942, 0.947] | 0.592 | 0.025 [0.006, 0.052] | -0.008 [-0.027, 0.018] |
| STach | 82 | 0.994 [0.989, 0.998] | 0.598 | 1481 | 0.987 [0.984, 0.990] | 0.463 | 4917 | 0.964 [0.960, 0.968] | 0.452 | -0.007 [-0.011, -0.001] | -0.030 [-0.036, -0.023] |
| SA | 72 | 0.649 [0.582, 0.717] | 0.657 | 0 | n/a | n/a | 1849 | 0.687 [0.675, 0.698] | 0.678 | n/a | 0.038 [-0.032, 0.105] |
| IAVB | 79 | 0.928 [0.902, 0.948] | 0.782 | 246 | 0.888 [0.868, 0.907] | 0.677 | 881 | 0.882 [0.872, 0.891] | 0.694 | -0.040 [-0.069, -0.008] | -0.046 [-0.070, -0.017] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.980 [0.973, 0.987] | 0.704 | 1276 | 0.990 [0.989, 0.992] | 0.727 | -0.017 [-0.024, -0.009] | -0.006 [-0.009, -0.003] |
| LVH | 233 | 0.872 [0.848, 0.895] | 0.641 | 15 | n/a | n/a | 627 | 0.921 [0.910, 0.931] | 0.698 | n/a | 0.050 [0.024, 0.077] |
| PVC | 114 | 0.990 [0.987, 0.993] | 0.676 | 293 | 0.964 [0.948, 0.976] | 0.685 | 1067 | 0.962 [0.956, 0.968] | 0.688 | -0.026 [-0.042, -0.013] | -0.028 [-0.036, -0.021] |
| PAC | 39 | 0.648 [0.564, 0.731] | 0.684 | 257 | 0.689 [0.656, 0.720] | 0.709 | 1037 | 0.713 [0.698, 0.728] | 0.729 | 0.042 [-0.049, 0.133] | 0.065 [-0.023, 0.146] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.915 [0.903, 0.927] | 0.681 |  | 0.918 [0.912, 0.923] | 0.659 |  |  |  | 0.003 [-0.011, 0.016] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.884 [0.872, 0.896] | 0.675 |  |  |  |  | 0.890 [0.888, 0.893] | 0.669 |  | 0.006 [-0.006, 0.018] |
| macro, all three (8 labels) |  | 0.915 [0.903, 0.927] | 0.681 |  | 0.918 [0.912, 0.923] | 0.659 |  | 0.912 [0.909, 0.915] | 0.664 | 0.003 [-0.011, 0.016] | -0.003 [-0.015, 0.009] |

Macro AUROC over labels scored in all three test sets is 0.915 [0.903, 0.927] on ptbxl_fold10, 0.918 [0.912, 0.923] on chapman_shaoxing, 0.912 [0.909, 0.915] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing 0.003 [-0.011, 0.016] over 8 labels; chapman_ningbo 0.006 [-0.006, 0.018] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.040), PVC (-0.026), RBBB (-0.017); chapman_ningbo: IAVB (-0.046), STach (-0.030), PVC (-0.028).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for SA on ptbxl_fold10, PAC on ptbxl_fold10, PAC on chapman_shaoxing, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
