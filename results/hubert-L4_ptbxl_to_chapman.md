# hubert-L4 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L4 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.972 [0.954, 0.986] | 0.773 | 2223 | 0.969 [0.966, 0.972] | 0.783 | 7581 | 0.975 [0.973, 0.977] | 0.781 | -0.002 [-0.017, 0.015] | 0.003 [-0.011, 0.021] |
| SR | 1666 | 0.861 [0.840, 0.881] | 0.621 | 1803 | 0.913 [0.907, 0.919] | 0.647 | 5948 | 0.884 [0.881, 0.889] | 0.653 | 0.052 [0.031, 0.075] | 0.023 [0.003, 0.045] |
| SB | 64 | 0.962 [0.941, 0.977] | 0.569 | 3870 | 0.983 [0.980, 0.985] | 0.605 | 12540 | 0.954 [0.952, 0.956] | 0.592 | 0.021 [0.006, 0.042] | -0.008 [-0.023, 0.013] |
| STach | 82 | 0.995 [0.991, 0.998] | 0.598 | 1481 | 0.987 [0.983, 0.989] | 0.463 | 4917 | 0.959 [0.954, 0.964] | 0.452 | -0.008 [-0.012, -0.004] | -0.036 [-0.041, -0.030] |
| SA | 72 | 0.746 [0.683, 0.813] | 0.657 | 0 | n/a | n/a | 1849 | 0.708 [0.697, 0.719] | 0.678 | n/a | -0.037 [-0.105, 0.029] |
| IAVB | 79 | 0.932 [0.899, 0.957] | 0.782 | 246 | 0.861 [0.836, 0.883] | 0.677 | 881 | 0.867 [0.855, 0.878] | 0.694 | -0.071 [-0.108, -0.033] | -0.065 [-0.093, -0.029] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.980 [0.972, 0.987] | 0.704 | 1276 | 0.994 [0.992, 0.995] | 0.727 | -0.017 [-0.025, -0.010] | -0.003 [-0.006, -0.001] |
| LVH | 233 | 0.873 [0.849, 0.896] | 0.641 | 15 | n/a | n/a | 627 | 0.930 [0.921, 0.939] | 0.698 | n/a | 0.058 [0.034, 0.084] |
| PVC | 114 | 0.992 [0.988, 0.995] | 0.676 | 293 | 0.976 [0.964, 0.985] | 0.685 | 1067 | 0.973 [0.968, 0.978] | 0.688 | -0.016 [-0.028, -0.006] | -0.019 [-0.025, -0.013] |
| PAC | 39 | 0.762 [0.669, 0.846] | 0.684 | 257 | 0.716 [0.684, 0.748] | 0.709 | 1037 | 0.723 [0.707, 0.739] | 0.729 | -0.047 [-0.134, 0.050] | -0.040 [-0.122, 0.053] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.934 [0.921, 0.946] | 0.681 |  | 0.923 [0.918, 0.929] | 0.659 |  |  |  | -0.011 [-0.024, 0.003] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.909 [0.897, 0.921] | 0.675 |  |  |  |  | 0.897 [0.894, 0.899] | 0.669 |  | -0.012 [-0.024, -0.001] |
| macro, all three (8 labels) |  | 0.934 [0.921, 0.946] | 0.681 |  | 0.923 [0.918, 0.929] | 0.659 |  | 0.916 [0.913, 0.919] | 0.664 | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] |

Macro AUROC over labels scored in all three test sets is 0.934 [0.921, 0.946] on ptbxl_fold10, 0.923 [0.918, 0.929] on chapman_shaoxing, 0.916 [0.913, 0.919] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.011 [-0.024, 0.003] over 8 labels; chapman_ningbo -0.012 [-0.024, -0.001] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.071), PAC (-0.047), RBBB (-0.017); chapman_ningbo: IAVB (-0.065), PAC (-0.040), SA (-0.037).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
