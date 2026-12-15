# ecgfm-L10 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L10 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.981 [0.965, 0.994] | 0.773 | 2223 | 0.993 [0.991, 0.994] | 0.783 | 7581 | 0.985 [0.984, 0.987] | 0.781 | 0.011 [-0.001, 0.027] | 0.004 [-0.009, 0.021] |
| SR | 1666 | 0.895 [0.876, 0.913] | 0.621 | 1803 | 0.935 [0.930, 0.941] | 0.647 | 5948 | 0.919 [0.915, 0.922] | 0.653 | 0.040 [0.022, 0.060] | 0.024 [0.006, 0.043] |
| SB | 64 | 0.956 [0.937, 0.972] | 0.569 | 3870 | 0.979 [0.977, 0.981] | 0.605 | 12540 | 0.979 [0.977, 0.980] | 0.592 | 0.023 [0.007, 0.042] | 0.022 [0.006, 0.041] |
| STach | 82 | 0.986 [0.958, 0.998] | 0.598 | 1481 | 0.995 [0.993, 0.997] | 0.463 | 4917 | 0.993 [0.991, 0.994] | 0.452 | 0.010 [-0.003, 0.037] | 0.007 [-0.006, 0.035] |
| SA | 72 | 0.888 [0.849, 0.922] | 0.657 | 0 | n/a | n/a | 1849 | 0.807 [0.797, 0.816] | 0.678 | n/a | -0.081 [-0.116, -0.041] |
| IAVB | 79 | 0.983 [0.977, 0.988] | 0.782 | 246 | 0.977 [0.973, 0.982] | 0.677 | 881 | 0.969 [0.965, 0.972] | 0.694 | -0.006 [-0.013, 0.003] | -0.014 [-0.021, -0.007] |
| RBBB | 54 | 0.998 [0.997, 0.999] | 0.746 | 449 | 0.973 [0.964, 0.982] | 0.704 | 1276 | 0.997 [0.995, 0.998] | 0.727 | -0.025 [-0.034, -0.016] | -0.002 [-0.003, 0.000] |
| LVH | 233 | 0.895 [0.873, 0.914] | 0.641 | 15 | n/a | n/a | 627 | 0.845 [0.830, 0.861] | 0.698 | n/a | -0.050 [-0.074, -0.024] |
| PVC | 114 | 0.961 [0.940, 0.977] | 0.676 | 293 | 0.855 [0.832, 0.878] | 0.685 | 1067 | 0.842 [0.829, 0.855] | 0.688 | -0.105 [-0.136, -0.072] | -0.118 [-0.138, -0.095] |
| PAC | 39 | 0.911 [0.857, 0.954] | 0.684 | 257 | 0.703 [0.676, 0.729] | 0.709 | 1037 | 0.699 [0.686, 0.712] | 0.729 | -0.208 [-0.259, -0.146] | -0.213 [-0.257, -0.155] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.959 [0.950, 0.966] | 0.681 |  | 0.927 [0.922, 0.931] | 0.659 |  |  |  | -0.032 [-0.041, -0.022] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.945 [0.937, 0.953] | 0.675 |  |  |  |  | 0.903 [0.901, 0.906] | 0.669 |  | -0.042 [-0.049, -0.033] |
| macro, all three (8 labels) |  | 0.959 [0.950, 0.966] | 0.681 |  | 0.927 [0.922, 0.931] | 0.659 |  | 0.923 [0.920, 0.925] | 0.664 | -0.032 [-0.041, -0.022] | -0.036 [-0.044, -0.027] |

Macro AUROC over labels scored in all three test sets is 0.959 [0.950, 0.966] on ptbxl_fold10, 0.927 [0.922, 0.931] on chapman_shaoxing, 0.923 [0.920, 0.925] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.032 [-0.041, -0.022] over 8 labels; chapman_ningbo -0.042 [-0.049, -0.033] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.208), PVC (-0.105), RBBB (-0.025); chapman_ningbo: PAC (-0.213), PVC (-0.118), SA (-0.081).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_shaoxing, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
