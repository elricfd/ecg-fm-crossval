# hubert-L2 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen hubert-L2 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.973 [0.955, 0.987] | 0.773 | 2223 | 0.969 [0.966, 0.972] | 0.783 | 7581 | 0.963 [0.961, 0.965] | 0.781 | -0.004 [-0.018, 0.014] | -0.010 [-0.024, 0.008] |
| SR | 1666 | 0.852 [0.831, 0.874] | 0.621 | 1803 | 0.910 [0.903, 0.915] | 0.647 | 5948 | 0.877 [0.872, 0.882] | 0.653 | 0.057 [0.035, 0.081] | 0.024 [0.003, 0.047] |
| SB | 64 | 0.958 [0.937, 0.974] | 0.569 | 3870 | 0.982 [0.979, 0.984] | 0.605 | 12540 | 0.952 [0.949, 0.954] | 0.592 | 0.024 [0.008, 0.045] | -0.006 [-0.022, 0.015] |
| STach | 82 | 0.994 [0.990, 0.997] | 0.598 | 1481 | 0.987 [0.984, 0.990] | 0.463 | 4917 | 0.960 [0.955, 0.964] | 0.452 | -0.007 [-0.011, -0.002] | -0.034 [-0.040, -0.028] |
| SA | 72 | 0.699 [0.638, 0.766] | 0.657 | 0 | n/a | n/a | 1849 | 0.693 [0.683, 0.704] | 0.678 | n/a | -0.005 [-0.075, 0.057] |
| IAVB | 79 | 0.925 [0.897, 0.948] | 0.782 | 246 | 0.861 [0.839, 0.882] | 0.677 | 881 | 0.870 [0.860, 0.880] | 0.694 | -0.063 [-0.097, -0.029] | -0.054 [-0.081, -0.025] |
| RBBB | 54 | 0.996 [0.994, 0.998] | 0.746 | 449 | 0.983 [0.978, 0.988] | 0.704 | 1276 | 0.990 [0.988, 0.992] | 0.727 | -0.013 [-0.020, -0.008] | -0.006 [-0.009, -0.003] |
| LVH | 233 | 0.870 [0.846, 0.895] | 0.641 | 15 | n/a | n/a | 627 | 0.925 [0.916, 0.934] | 0.698 | n/a | 0.055 [0.029, 0.081] |
| PVC | 114 | 0.990 [0.985, 0.994] | 0.676 | 293 | 0.970 [0.957, 0.981] | 0.685 | 1067 | 0.965 [0.960, 0.970] | 0.688 | -0.019 [-0.033, -0.008] | -0.025 [-0.031, -0.018] |
| PAC | 39 | 0.732 [0.639, 0.821] | 0.684 | 257 | 0.709 [0.679, 0.740] | 0.709 | 1037 | 0.717 [0.701, 0.732] | 0.729 | -0.023 [-0.118, 0.071] | -0.016 [-0.102, 0.075] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.927 [0.915, 0.940] | 0.681 |  | 0.921 [0.916, 0.927] | 0.659 |  |  |  | -0.006 [-0.019, 0.008] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.899 [0.888, 0.910] | 0.675 |  |  |  |  | 0.891 [0.889, 0.894] | 0.669 |  | -0.008 [-0.020, 0.003] |
| macro, all three (8 labels) |  | 0.927 [0.915, 0.940] | 0.681 |  | 0.921 [0.916, 0.927] | 0.659 |  | 0.912 [0.909, 0.914] | 0.664 | -0.006 [-0.019, 0.008] | -0.016 [-0.028, -0.003] |

Macro AUROC over labels scored in all three test sets is 0.927 [0.915, 0.940] on ptbxl_fold10, 0.921 [0.916, 0.927] on chapman_shaoxing, 0.912 [0.909, 0.914] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.006 [-0.019, 0.008] over 8 labels; chapman_ningbo -0.008 [-0.020, 0.003] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.063), PAC (-0.023), PVC (-0.019); chapman_ningbo: IAVB (-0.054), STach (-0.034), PVC (-0.025).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) was pretrained, without labels, on PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG, so neither test set is unseen data for this model.
