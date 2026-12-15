# hubert-L6 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L6 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.973 [0.956, 0.986] | 0.773 | 2223 | 0.965 [0.962, 0.968] | 0.783 | 7581 | 0.970 [0.968, 0.972] | 0.781 | -0.007 [-0.022, 0.009] | -0.003 [-0.017, 0.014] |
| SR | 1666 | 0.863 [0.842, 0.883] | 0.621 | 1803 | 0.922 [0.916, 0.927] | 0.647 | 5948 | 0.889 [0.885, 0.893] | 0.653 | 0.059 [0.038, 0.081] | 0.026 [0.007, 0.048] |
| SB | 64 | 0.959 [0.937, 0.975] | 0.569 | 3870 | 0.983 [0.981, 0.986] | 0.605 | 12540 | 0.962 [0.960, 0.964] | 0.592 | 0.024 [0.008, 0.046] | 0.003 [-0.013, 0.024] |
| STach | 82 | 0.995 [0.991, 0.998] | 0.598 | 1481 | 0.987 [0.984, 0.990] | 0.463 | 4917 | 0.959 [0.955, 0.964] | 0.452 | -0.008 [-0.012, -0.004] | -0.036 [-0.041, -0.030] |
| SA | 72 | 0.753 [0.692, 0.819] | 0.657 | 0 | n/a | n/a | 1849 | 0.711 [0.699, 0.722] | 0.678 | n/a | -0.043 [-0.110, 0.019] |
| IAVB | 79 | 0.915 [0.883, 0.943] | 0.782 | 246 | 0.848 [0.823, 0.872] | 0.677 | 881 | 0.854 [0.843, 0.865] | 0.694 | -0.067 [-0.105, -0.030] | -0.061 [-0.091, -0.026] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.981 [0.974, 0.988] | 0.704 | 1276 | 0.994 [0.993, 0.995] | 0.727 | -0.016 [-0.023, -0.009] | -0.003 [-0.005, -0.001] |
| LVH | 233 | 0.878 [0.855, 0.900] | 0.641 | 15 | n/a | n/a | 627 | 0.926 [0.917, 0.935] | 0.698 | n/a | 0.047 [0.025, 0.072] |
| PVC | 114 | 0.991 [0.987, 0.994] | 0.676 | 293 | 0.977 [0.966, 0.985] | 0.685 | 1067 | 0.971 [0.965, 0.975] | 0.688 | -0.014 [-0.025, -0.005] | -0.020 [-0.027, -0.014] |
| PAC | 39 | 0.806 [0.722, 0.883] | 0.684 | 257 | 0.699 [0.667, 0.735] | 0.709 | 1037 | 0.712 [0.695, 0.728] | 0.729 | -0.107 [-0.191, -0.016] | -0.094 [-0.166, -0.011] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.937 [0.925, 0.949] | 0.681 |  | 0.920 [0.915, 0.926] | 0.659 |  |  |  | -0.017 [-0.029, -0.004] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.913 [0.902, 0.924] | 0.675 |  |  |  |  | 0.895 [0.892, 0.897] | 0.669 |  | -0.018 [-0.030, -0.006] |
| macro, all three (8 labels) |  | 0.937 [0.925, 0.949] | 0.681 |  | 0.920 [0.915, 0.926] | 0.659 |  | 0.914 [0.911, 0.916] | 0.664 | -0.017 [-0.029, -0.004] | -0.023 [-0.035, -0.012] |

Macro AUROC over labels scored in all three test sets is 0.937 [0.925, 0.949] on ptbxl_fold10, 0.920 [0.915, 0.926] on chapman_shaoxing, 0.914 [0.911, 0.916] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.017 [-0.029, -0.004] over 8 labels; chapman_ningbo -0.018 [-0.030, -0.006] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.107), IAVB (-0.067), RBBB (-0.016); chapman_ningbo: PAC (-0.094), IAVB (-0.061), SA (-0.043).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_shaoxing, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
