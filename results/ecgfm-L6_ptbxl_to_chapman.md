# ecgfm-L6 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L6 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.980 [0.963, 0.994] | 0.773 | 2223 | 0.993 [0.991, 0.994] | 0.783 | 7581 | 0.987 [0.986, 0.989] | 0.781 | 0.012 [-0.001, 0.030] | 0.007 [-0.007, 0.024] |
| SR | 1666 | 0.897 [0.878, 0.913] | 0.621 | 1803 | 0.839 [0.831, 0.846] | 0.647 | 5948 | 0.825 [0.820, 0.830] | 0.653 | -0.058 [-0.076, -0.037] | -0.072 [-0.088, -0.052] |
| SB | 64 | 0.965 [0.945, 0.980] | 0.569 | 3870 | 0.986 [0.984, 0.988] | 0.605 | 12540 | 0.969 [0.967, 0.971] | 0.592 | 0.022 [0.006, 0.041] | 0.004 [-0.012, 0.024] |
| STach | 82 | 0.992 [0.984, 0.997] | 0.598 | 1481 | 0.981 [0.979, 0.984] | 0.463 | 4917 | 0.990 [0.988, 0.992] | 0.452 | -0.010 [-0.016, -0.002] | -0.002 [-0.007, 0.007] |
| SA | 72 | 0.921 [0.888, 0.947] | 0.657 | 0 | n/a | n/a | 1849 | 0.937 [0.932, 0.941] | 0.678 | n/a | 0.016 [-0.010, 0.049] |
| IAVB | 79 | 0.977 [0.968, 0.984] | 0.782 | 246 | 0.957 [0.947, 0.966] | 0.677 | 881 | 0.949 [0.942, 0.954] | 0.694 | -0.020 [-0.032, -0.008] | -0.028 [-0.038, -0.018] |
| RBBB | 54 | 0.998 [0.997, 0.999] | 0.746 | 449 | 0.980 [0.973, 0.988] | 0.704 | 1276 | 0.992 [0.988, 0.995] | 0.727 | -0.018 [-0.026, -0.010] | -0.006 [-0.010, -0.003] |
| LVH | 233 | 0.903 [0.884, 0.922] | 0.641 | 15 | n/a | n/a | 627 | 0.863 [0.850, 0.877] | 0.698 | n/a | -0.040 [-0.063, -0.018] |
| PVC | 114 | 0.991 [0.988, 0.994] | 0.676 | 293 | 0.955 [0.939, 0.968] | 0.685 | 1067 | 0.951 [0.943, 0.959] | 0.688 | -0.036 [-0.052, -0.023] | -0.040 [-0.048, -0.032] |
| PAC | 39 | 0.976 [0.960, 0.988] | 0.684 | 257 | 0.869 [0.843, 0.894] | 0.709 | 1037 | 0.879 [0.868, 0.890] | 0.729 | -0.107 [-0.137, -0.078] | -0.096 [-0.113, -0.079] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.972 [0.967, 0.976] | 0.681 |  | 0.945 [0.941, 0.949] | 0.659 |  |  |  | -0.027 [-0.033, -0.020] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.960 [0.954, 0.965] | 0.675 |  |  |  |  | 0.934 [0.932, 0.937] | 0.669 |  | -0.026 [-0.031, -0.020] |
| macro, all three (8 labels) |  | 0.972 [0.967, 0.976] | 0.681 |  | 0.945 [0.941, 0.949] | 0.659 |  | 0.943 [0.941, 0.945] | 0.664 | -0.027 [-0.033, -0.020] | -0.029 [-0.034, -0.024] |

Macro AUROC over labels scored in all three test sets is 0.972 [0.967, 0.976] on ptbxl_fold10, 0.945 [0.941, 0.949] on chapman_shaoxing, 0.943 [0.941, 0.945] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.027 [-0.033, -0.020] over 8 labels; chapman_ningbo -0.026 [-0.031, -0.020] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.107), SR (-0.058), PVC (-0.036); chapman_ningbo: PAC (-0.096), SR (-0.072), LVH (-0.040).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
