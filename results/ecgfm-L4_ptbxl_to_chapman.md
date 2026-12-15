# ecgfm-L4 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L4 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.982 [0.967, 0.994] | 0.773 | 2223 | 0.992 [0.991, 0.993] | 0.783 | 7581 | 0.981 [0.979, 0.983] | 0.781 | 0.010 [-0.002, 0.025] | -0.001 [-0.013, 0.014] |
| SR | 1666 | 0.900 [0.881, 0.915] | 0.621 | 1803 | 0.897 [0.891, 0.903] | 0.647 | 5948 | 0.874 [0.870, 0.879] | 0.653 | -0.003 [-0.020, 0.016] | -0.025 [-0.042, -0.007] |
| SB | 64 | 0.958 [0.931, 0.977] | 0.569 | 3870 | 0.982 [0.980, 0.984] | 0.605 | 12540 | 0.962 [0.960, 0.964] | 0.592 | 0.024 [0.004, 0.050] | 0.004 [-0.016, 0.030] |
| STach | 82 | 0.992 [0.983, 0.998] | 0.598 | 1481 | 0.990 [0.988, 0.992] | 0.463 | 4917 | 0.991 [0.990, 0.993] | 0.452 | -0.002 [-0.008, 0.008] | -0.001 [-0.007, 0.008] |
| SA | 72 | 0.908 [0.870, 0.940] | 0.657 | 0 | n/a | n/a | 1849 | 0.927 [0.921, 0.932] | 0.678 | n/a | 0.019 [-0.015, 0.058] |
| IAVB | 79 | 0.967 [0.948, 0.981] | 0.782 | 246 | 0.933 [0.918, 0.947] | 0.677 | 881 | 0.925 [0.918, 0.932] | 0.694 | -0.033 [-0.054, -0.009] | -0.041 [-0.057, -0.022] |
| RBBB | 54 | 0.998 [0.996, 0.999] | 0.746 | 449 | 0.982 [0.975, 0.988] | 0.704 | 1276 | 0.993 [0.991, 0.995] | 0.727 | -0.016 [-0.023, -0.009] | -0.005 [-0.008, -0.003] |
| LVH | 233 | 0.901 [0.883, 0.919] | 0.641 | 15 | n/a | n/a | 627 | 0.878 [0.865, 0.892] | 0.698 | n/a | -0.023 [-0.044, -0.001] |
| PVC | 114 | 0.990 [0.986, 0.994] | 0.676 | 293 | 0.949 [0.933, 0.963] | 0.685 | 1067 | 0.942 [0.933, 0.951] | 0.688 | -0.041 [-0.058, -0.027] | -0.048 [-0.059, -0.039] |
| PAC | 39 | 0.970 [0.954, 0.984] | 0.684 | 257 | 0.904 [0.879, 0.926] | 0.709 | 1037 | 0.899 [0.888, 0.909] | 0.729 | -0.067 [-0.095, -0.039] | -0.071 [-0.088, -0.053] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.970 [0.964, 0.974] | 0.681 |  | 0.954 [0.949, 0.958] | 0.659 |  |  |  | -0.016 [-0.023, -0.009] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.957 [0.950, 0.962] | 0.675 |  |  |  |  | 0.937 [0.935, 0.940] | 0.669 |  | -0.019 [-0.025, -0.013] |
| macro, all three (8 labels) |  | 0.970 [0.964, 0.974] | 0.681 |  | 0.954 [0.949, 0.958] | 0.659 |  | 0.946 [0.944, 0.948] | 0.664 | -0.016 [-0.023, -0.009] | -0.024 [-0.029, -0.018] |

Macro AUROC over labels scored in all three test sets is 0.970 [0.964, 0.974] on ptbxl_fold10, 0.954 [0.949, 0.958] on chapman_shaoxing, 0.946 [0.944, 0.948] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.016 [-0.023, -0.009] over 8 labels; chapman_ningbo -0.019 [-0.025, -0.013] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.067), PVC (-0.041), IAVB (-0.033); chapman_ningbo: PAC (-0.071), PVC (-0.048), IAVB (-0.041).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
