# ecgfm-L8 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L8 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.983 [0.969, 0.994] | 0.773 | 2223 | 0.996 [0.995, 0.997] | 0.783 | 7581 | 0.986 [0.984, 0.988] | 0.781 | 0.013 [0.002, 0.027] | 0.004 [-0.008, 0.018] |
| SR | 1666 | 0.895 [0.876, 0.912] | 0.621 | 1803 | 0.891 [0.884, 0.898] | 0.647 | 5948 | 0.868 [0.864, 0.873] | 0.653 | -0.004 [-0.023, 0.016] | -0.027 [-0.044, -0.007] |
| SB | 64 | 0.964 [0.943, 0.979] | 0.569 | 3870 | 0.977 [0.975, 0.980] | 0.605 | 12540 | 0.958 [0.956, 0.960] | 0.592 | 0.013 [-0.001, 0.034] | -0.006 [-0.021, 0.015] |
| STach | 82 | 0.995 [0.988, 0.998] | 0.598 | 1481 | 0.994 [0.993, 0.996] | 0.463 | 4917 | 0.993 [0.991, 0.994] | 0.452 | -0.000 [-0.004, 0.006] | -0.002 [-0.006, 0.004] |
| SA | 72 | 0.911 [0.878, 0.939] | 0.657 | 0 | n/a | n/a | 1849 | 0.937 [0.932, 0.942] | 0.678 | n/a | 0.026 [-0.002, 0.059] |
| IAVB | 79 | 0.984 [0.977, 0.990] | 0.782 | 246 | 0.977 [0.972, 0.981] | 0.677 | 881 | 0.972 [0.968, 0.975] | 0.694 | -0.007 [-0.014, 0.001] | -0.012 [-0.019, -0.005] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.988 [0.983, 0.992] | 0.704 | 1276 | 0.993 [0.990, 0.995] | 0.727 | -0.010 [-0.016, -0.006] | -0.005 [-0.008, -0.003] |
| LVH | 233 | 0.912 [0.895, 0.929] | 0.641 | 15 | n/a | n/a | 627 | 0.839 [0.823, 0.855] | 0.698 | n/a | -0.074 [-0.097, -0.051] |
| PVC | 114 | 0.988 [0.984, 0.993] | 0.676 | 293 | 0.930 [0.911, 0.947] | 0.685 | 1067 | 0.921 [0.910, 0.932] | 0.688 | -0.059 [-0.078, -0.040] | -0.067 [-0.079, -0.056] |
| PAC | 39 | 0.965 [0.937, 0.984] | 0.684 | 257 | 0.836 [0.810, 0.861] | 0.709 | 1037 | 0.851 [0.838, 0.862] | 0.729 | -0.130 [-0.162, -0.092] | -0.115 [-0.138, -0.085] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.972 [0.966, 0.976] | 0.681 |  | 0.949 [0.944, 0.953] | 0.659 |  |  |  | -0.023 [-0.029, -0.016] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.960 [0.954, 0.965] | 0.675 |  |  |  |  | 0.932 [0.929, 0.934] | 0.669 |  | -0.028 [-0.034, -0.022] |
| macro, all three (8 labels) |  | 0.972 [0.966, 0.976] | 0.681 |  | 0.949 [0.944, 0.953] | 0.659 |  | 0.943 [0.940, 0.945] | 0.664 | -0.023 [-0.029, -0.016] | -0.029 [-0.034, -0.023] |

Macro AUROC over labels scored in all three test sets is 0.972 [0.966, 0.976] on ptbxl_fold10, 0.949 [0.944, 0.953] on chapman_shaoxing, 0.943 [0.940, 0.945] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.023 [-0.029, -0.016] over 8 labels; chapman_ningbo -0.028 [-0.034, -0.022] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.130), PVC (-0.059), RBBB (-0.010); chapman_ningbo: PAC (-0.115), LVH (-0.074), PVC (-0.067).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
