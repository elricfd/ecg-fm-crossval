# hubert-L8 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L8 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.972 [0.955, 0.986] | 0.773 | 2223 | 0.962 [0.958, 0.965] | 0.783 | 7581 | 0.970 [0.968, 0.972] | 0.781 | -0.010 [-0.024, 0.006] | -0.002 [-0.016, 0.015] |
| SR | 1666 | 0.855 [0.833, 0.875] | 0.621 | 1803 | 0.924 [0.918, 0.929] | 0.647 | 5948 | 0.893 [0.889, 0.897] | 0.653 | 0.069 [0.048, 0.092] | 0.038 [0.018, 0.061] |
| SB | 64 | 0.959 [0.935, 0.976] | 0.569 | 3870 | 0.983 [0.980, 0.985] | 0.605 | 12540 | 0.964 [0.962, 0.966] | 0.592 | 0.024 [0.007, 0.048] | 0.005 [-0.012, 0.028] |
| STach | 82 | 0.995 [0.992, 0.998] | 0.598 | 1481 | 0.987 [0.984, 0.990] | 0.463 | 4917 | 0.961 [0.956, 0.965] | 0.452 | -0.008 [-0.012, -0.004] | -0.034 [-0.039, -0.028] |
| SA | 72 | 0.751 [0.692, 0.816] | 0.657 | 0 | n/a | n/a | 1849 | 0.713 [0.700, 0.724] | 0.678 | n/a | -0.038 [-0.103, 0.021] |
| IAVB | 79 | 0.894 [0.856, 0.925] | 0.782 | 246 | 0.841 [0.818, 0.863] | 0.677 | 881 | 0.832 [0.820, 0.844] | 0.694 | -0.053 [-0.095, -0.009] | -0.063 [-0.095, -0.020] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.982 [0.975, 0.987] | 0.704 | 1276 | 0.992 [0.991, 0.994] | 0.727 | -0.015 [-0.022, -0.009] | -0.005 [-0.007, -0.002] |
| LVH | 233 | 0.880 [0.857, 0.902] | 0.641 | 15 | n/a | n/a | 627 | 0.916 [0.906, 0.926] | 0.698 | n/a | 0.036 [0.014, 0.061] |
| PVC | 114 | 0.991 [0.988, 0.995] | 0.676 | 293 | 0.976 [0.965, 0.985] | 0.685 | 1067 | 0.971 [0.965, 0.975] | 0.688 | -0.015 [-0.027, -0.006] | -0.021 [-0.027, -0.015] |
| PAC | 39 | 0.785 [0.691, 0.864] | 0.684 | 257 | 0.709 [0.678, 0.742] | 0.709 | 1037 | 0.720 [0.704, 0.735] | 0.729 | -0.076 [-0.162, 0.017] | -0.065 [-0.141, 0.026] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.931 [0.918, 0.942] | 0.681 |  | 0.920 [0.915, 0.926] | 0.659 |  |  |  | -0.011 [-0.023, 0.003] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.908 [0.896, 0.919] | 0.675 |  |  |  |  | 0.893 [0.890, 0.896] | 0.669 |  | -0.015 [-0.026, -0.002] |
| macro, all three (8 labels) |  | 0.931 [0.918, 0.942] | 0.681 |  | 0.920 [0.915, 0.926] | 0.659 |  | 0.913 [0.910, 0.915] | 0.664 | -0.011 [-0.023, 0.003] | -0.018 [-0.029, -0.006] |

Macro AUROC over labels scored in all three test sets is 0.931 [0.918, 0.942] on ptbxl_fold10, 0.920 [0.915, 0.926] on chapman_shaoxing, 0.913 [0.910, 0.915] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.011 [-0.023, 0.003] over 8 labels; chapman_ningbo -0.015 [-0.026, -0.002] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.076), IAVB (-0.053), PVC (-0.015); chapman_ningbo: PAC (-0.065), IAVB (-0.063), SA (-0.038).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
