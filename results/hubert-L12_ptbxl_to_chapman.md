# hubert-L12 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L12 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.971 [0.956, 0.984] | 0.773 | 2223 | 0.961 [0.957, 0.964] | 0.783 | 7581 | 0.960 [0.958, 0.963] | 0.781 | -0.010 [-0.023, 0.005] | -0.011 [-0.023, 0.005] |
| SR | 1666 | 0.846 [0.823, 0.868] | 0.621 | 1803 | 0.912 [0.906, 0.918] | 0.647 | 5948 | 0.884 [0.880, 0.888] | 0.653 | 0.066 [0.044, 0.091] | 0.038 [0.016, 0.061] |
| SB | 64 | 0.948 [0.921, 0.969] | 0.569 | 3870 | 0.977 [0.973, 0.980] | 0.605 | 12540 | 0.963 [0.961, 0.965] | 0.592 | 0.028 [0.008, 0.055] | 0.014 [-0.006, 0.041] |
| STach | 82 | 0.994 [0.990, 0.997] | 0.598 | 1481 | 0.986 [0.983, 0.988] | 0.463 | 4917 | 0.983 [0.981, 0.985] | 0.452 | -0.008 [-0.012, -0.003] | -0.010 [-0.014, -0.006] |
| SA | 72 | 0.725 [0.654, 0.791] | 0.657 | 0 | n/a | n/a | 1849 | 0.701 [0.690, 0.713] | 0.678 | n/a | -0.023 [-0.092, 0.045] |
| IAVB | 79 | 0.862 [0.817, 0.901] | 0.782 | 246 | 0.794 [0.766, 0.819] | 0.677 | 881 | 0.770 [0.756, 0.784] | 0.694 | -0.068 [-0.116, -0.017] | -0.092 [-0.135, -0.044] |
| RBBB | 54 | 0.996 [0.993, 0.998] | 0.746 | 449 | 0.977 [0.969, 0.983] | 0.704 | 1276 | 0.989 [0.987, 0.991] | 0.727 | -0.020 [-0.028, -0.012] | -0.007 [-0.010, -0.004] |
| LVH | 233 | 0.867 [0.843, 0.889] | 0.641 | 15 | n/a | n/a | 627 | 0.911 [0.902, 0.922] | 0.698 | n/a | 0.045 [0.020, 0.070] |
| PVC | 114 | 0.989 [0.985, 0.993] | 0.676 | 293 | 0.967 [0.951, 0.979] | 0.685 | 1067 | 0.963 [0.956, 0.970] | 0.688 | -0.022 [-0.038, -0.010] | -0.026 [-0.035, -0.018] |
| PAC | 39 | 0.732 [0.646, 0.803] | 0.684 | 257 | 0.687 [0.655, 0.718] | 0.709 | 1037 | 0.701 [0.686, 0.716] | 0.729 | -0.045 [-0.126, 0.045] | -0.031 [-0.105, 0.055] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.917 [0.904, 0.929] | 0.681 |  | 0.907 [0.902, 0.913] | 0.659 |  |  |  | -0.010 [-0.023, 0.004] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.893 [0.881, 0.905] | 0.675 |  |  |  |  | 0.883 [0.880, 0.885] | 0.669 |  | -0.010 [-0.023, 0.002] |
| macro, all three (8 labels) |  | 0.917 [0.904, 0.929] | 0.681 |  | 0.907 [0.902, 0.913] | 0.659 |  | 0.902 [0.899, 0.904] | 0.664 | -0.010 [-0.023, 0.004] | -0.016 [-0.027, -0.003] |

Macro AUROC over labels scored in all three test sets is 0.917 [0.904, 0.929] on ptbxl_fold10, 0.907 [0.902, 0.913] on chapman_shaoxing, 0.902 [0.899, 0.904] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.010 [-0.023, 0.004] over 8 labels; chapman_ningbo -0.010 [-0.023, 0.002] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.068), PAC (-0.045), PVC (-0.022); chapman_ningbo: IAVB (-0.092), PAC (-0.031), PVC (-0.026).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_shaoxing, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
