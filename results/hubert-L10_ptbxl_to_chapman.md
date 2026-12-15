# hubert-L10 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L10 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.974 [0.959, 0.986] | 0.773 | 2223 | 0.959 [0.955, 0.962] | 0.783 | 7581 | 0.966 [0.963, 0.968] | 0.781 | -0.015 [-0.028, -0.001] | -0.008 [-0.020, 0.006] |
| SR | 1666 | 0.849 [0.826, 0.870] | 0.621 | 1803 | 0.919 [0.913, 0.925] | 0.647 | 5948 | 0.894 [0.890, 0.897] | 0.653 | 0.070 [0.048, 0.095] | 0.045 [0.024, 0.069] |
| SB | 64 | 0.950 [0.924, 0.971] | 0.569 | 3870 | 0.980 [0.978, 0.983] | 0.605 | 12540 | 0.965 [0.963, 0.967] | 0.592 | 0.030 [0.009, 0.058] | 0.014 [-0.006, 0.042] |
| STach | 82 | 0.994 [0.989, 0.997] | 0.598 | 1481 | 0.986 [0.984, 0.989] | 0.463 | 4917 | 0.972 [0.969, 0.975] | 0.452 | -0.007 [-0.012, -0.002] | -0.021 [-0.026, -0.015] |
| SA | 72 | 0.754 [0.695, 0.813] | 0.657 | 0 | n/a | n/a | 1849 | 0.702 [0.691, 0.714] | 0.678 | n/a | -0.052 [-0.114, 0.009] |
| IAVB | 79 | 0.877 [0.834, 0.913] | 0.782 | 246 | 0.819 [0.794, 0.842] | 0.677 | 881 | 0.791 [0.778, 0.805] | 0.694 | -0.057 [-0.101, -0.009] | -0.085 [-0.125, -0.041] |
| RBBB | 54 | 0.996 [0.993, 0.998] | 0.746 | 449 | 0.973 [0.964, 0.981] | 0.704 | 1276 | 0.992 [0.990, 0.993] | 0.727 | -0.023 [-0.032, -0.015] | -0.004 [-0.007, -0.001] |
| LVH | 233 | 0.876 [0.853, 0.897] | 0.641 | 15 | n/a | n/a | 627 | 0.918 [0.908, 0.927] | 0.698 | n/a | 0.042 [0.018, 0.066] |
| PVC | 114 | 0.990 [0.986, 0.993] | 0.676 | 293 | 0.969 [0.955, 0.980] | 0.685 | 1067 | 0.966 [0.960, 0.972] | 0.688 | -0.021 [-0.036, -0.009] | -0.024 [-0.032, -0.017] |
| PAC | 39 | 0.783 [0.697, 0.854] | 0.684 | 257 | 0.701 [0.669, 0.733] | 0.709 | 1037 | 0.706 [0.690, 0.723] | 0.729 | -0.082 [-0.157, 0.005] | -0.077 [-0.148, 0.009] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.927 [0.914, 0.938] | 0.681 |  | 0.913 [0.908, 0.919] | 0.659 |  |  |  | -0.013 [-0.026, 0.000] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.904 [0.893, 0.916] | 0.675 |  |  |  |  | 0.887 [0.885, 0.890] | 0.669 |  | -0.017 [-0.029, -0.005] |
| macro, all three (8 labels) |  | 0.927 [0.914, 0.938] | 0.681 |  | 0.913 [0.908, 0.919] | 0.659 |  | 0.906 [0.904, 0.909] | 0.664 | -0.013 [-0.026, 0.000] | -0.020 [-0.031, -0.007] |

Macro AUROC over labels scored in all three test sets is 0.927 [0.914, 0.938] on ptbxl_fold10, 0.913 [0.908, 0.919] on chapman_shaoxing, 0.906 [0.904, 0.909] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.013 [-0.026, 0.000] over 8 labels; chapman_ningbo -0.017 [-0.029, -0.005] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.082), IAVB (-0.057), RBBB (-0.023); chapman_ningbo: IAVB (-0.085), PAC (-0.077), SA (-0.052).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_shaoxing, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
