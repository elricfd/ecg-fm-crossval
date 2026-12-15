# ecgfm-L2 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L2 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.983 [0.969, 0.994] | 0.773 | 2223 | 0.993 [0.992, 0.994] | 0.783 | 7581 | 0.992 [0.991, 0.993] | 0.781 | 0.010 [-0.002, 0.024] | 0.008 [-0.003, 0.023] |
| SR | 1666 | 0.893 [0.875, 0.909] | 0.621 | 1803 | 0.884 [0.877, 0.891] | 0.647 | 5948 | 0.864 [0.860, 0.869] | 0.653 | -0.009 [-0.027, 0.012] | -0.029 [-0.046, -0.010] |
| SB | 64 | 0.956 [0.932, 0.975] | 0.569 | 3870 | 0.983 [0.980, 0.985] | 0.605 | 12540 | 0.973 [0.971, 0.974] | 0.592 | 0.027 [0.008, 0.050] | 0.017 [-0.002, 0.041] |
| STach | 82 | 0.995 [0.990, 0.998] | 0.598 | 1481 | 0.990 [0.988, 0.992] | 0.463 | 4917 | 0.991 [0.989, 0.992] | 0.452 | -0.004 [-0.008, 0.001] | -0.004 [-0.007, 0.001] |
| SA | 72 | 0.876 [0.832, 0.916] | 0.657 | 0 | n/a | n/a | 1849 | 0.847 [0.838, 0.857] | 0.678 | n/a | -0.029 [-0.070, 0.015] |
| IAVB | 79 | 0.957 [0.943, 0.970] | 0.782 | 246 | 0.904 [0.884, 0.921] | 0.677 | 881 | 0.885 [0.873, 0.895] | 0.694 | -0.054 [-0.076, -0.031] | -0.073 [-0.090, -0.054] |
| RBBB | 54 | 0.998 [0.997, 0.999] | 0.746 | 449 | 0.984 [0.978, 0.989] | 0.704 | 1276 | 0.993 [0.990, 0.995] | 0.727 | -0.015 [-0.021, -0.009] | -0.006 [-0.009, -0.003] |
| LVH | 233 | 0.887 [0.866, 0.907] | 0.641 | 15 | n/a | n/a | 627 | 0.905 [0.894, 0.916] | 0.698 | n/a | 0.018 [-0.005, 0.041] |
| PVC | 114 | 0.986 [0.977, 0.993] | 0.676 | 293 | 0.950 [0.932, 0.964] | 0.685 | 1067 | 0.936 [0.925, 0.945] | 0.688 | -0.035 [-0.056, -0.018] | -0.050 [-0.063, -0.037] |
| PAC | 39 | 0.941 [0.912, 0.964] | 0.684 | 257 | 0.803 [0.772, 0.830] | 0.709 | 1037 | 0.803 [0.786, 0.817] | 0.729 | -0.138 [-0.177, -0.099] | -0.138 [-0.165, -0.108] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.964 [0.957, 0.969] | 0.681 |  | 0.936 [0.931, 0.941] | 0.659 |  |  |  | -0.027 [-0.035, -0.019] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.947 [0.941, 0.953] | 0.675 |  |  |  |  | 0.919 [0.916, 0.921] | 0.669 |  | -0.029 [-0.035, -0.021] |
| macro, all three (8 labels) |  | 0.964 [0.957, 0.969] | 0.681 |  | 0.936 [0.931, 0.941] | 0.659 |  | 0.929 [0.927, 0.932] | 0.664 | -0.027 [-0.035, -0.019] | -0.034 [-0.040, -0.028] |

Macro AUROC over labels scored in all three test sets is 0.964 [0.957, 0.969] on ptbxl_fold10, 0.936 [0.931, 0.941] on chapman_shaoxing, 0.929 [0.927, 0.932] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.027 [-0.035, -0.019] over 8 labels; chapman_ningbo -0.029 [-0.035, -0.021] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.138), IAVB (-0.054), PVC (-0.035); chapman_ningbo: PAC (-0.138), IAVB (-0.073), PVC (-0.050).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
