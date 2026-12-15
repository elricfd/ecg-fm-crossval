# stmem-patch linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen stmem-patch embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.753 [0.714, 0.789] | 0.773 | 2223 | 0.696 [0.684, 0.707] | 0.783 | 7581 | 0.729 [0.723, 0.735] | 0.781 | -0.057 [-0.094, -0.015] | -0.024 [-0.061, 0.016] |
| SR | 1666 | 0.667 [0.640, 0.694] | 0.621 | 1803 | 0.626 [0.613, 0.639] | 0.647 | 5948 | 0.604 [0.597, 0.611] | 0.653 | -0.041 [-0.071, -0.012] | -0.063 [-0.090, -0.034] |
| SB | 64 | 0.665 [0.598, 0.722] | 0.569 | 3870 | 0.628 [0.617, 0.639] | 0.605 | 12540 | 0.581 [0.574, 0.587] | 0.592 | -0.037 [-0.093, 0.030] | -0.084 [-0.141, -0.016] |
| STach | 82 | 0.811 [0.756, 0.859] | 0.598 | 1481 | 0.751 [0.738, 0.763] | 0.463 | 4917 | 0.769 [0.762, 0.776] | 0.452 | -0.061 [-0.109, -0.008] | -0.042 [-0.090, 0.011] |
| SA | 72 | 0.560 [0.494, 0.628] | 0.657 | 0 | n/a | n/a | 1849 | 0.543 [0.529, 0.556] | 0.678 | n/a | -0.017 [-0.086, 0.049] |
| IAVB | 79 | 0.735 [0.676, 0.786] | 0.782 | 246 | 0.647 [0.608, 0.681] | 0.677 | 881 | 0.607 [0.589, 0.626] | 0.694 | -0.088 [-0.152, -0.021] | -0.128 [-0.183, -0.066] |
| RBBB | 54 | 0.739 [0.641, 0.820] | 0.746 | 449 | 0.761 [0.738, 0.784] | 0.704 | 1276 | 0.760 [0.747, 0.772] | 0.727 | 0.023 [-0.064, 0.120] | 0.021 [-0.062, 0.121] |
| LVH | 233 | 0.690 [0.655, 0.727] | 0.641 | 15 | n/a | n/a | 627 | 0.798 [0.782, 0.814] | 0.698 | n/a | 0.108 [0.068, 0.146] |
| PVC | 114 | 0.713 [0.669, 0.754] | 0.676 | 293 | 0.719 [0.692, 0.747] | 0.685 | 1067 | 0.736 [0.723, 0.750] | 0.688 | 0.007 [-0.039, 0.060] | 0.024 [-0.018, 0.071] |
| PAC | 39 | 0.564 [0.485, 0.649] | 0.684 | 257 | 0.566 [0.533, 0.598] | 0.709 | 1037 | 0.573 [0.555, 0.590] | 0.729 | 0.002 [-0.091, 0.090] | 0.009 [-0.074, 0.087] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.706 [0.682, 0.726] | 0.681 |  | 0.674 [0.666, 0.683] | 0.659 |  |  |  | -0.032 [-0.054, -0.007] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.690 [0.670, 0.707] | 0.675 |  |  |  |  | 0.670 [0.666, 0.674] | 0.669 |  | -0.020 [-0.037, 0.000] |
| macro, all three (8 labels) |  | 0.706 [0.682, 0.726] | 0.681 |  | 0.674 [0.666, 0.683] | 0.659 |  | 0.670 [0.665, 0.674] | 0.664 | -0.032 [-0.054, -0.007] | -0.036 [-0.055, -0.012] |

Macro AUROC over labels scored in all three test sets is 0.706 [0.682, 0.726] on ptbxl_fold10, 0.674 [0.666, 0.683] on chapman_shaoxing, 0.670 [0.665, 0.674] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.032 [-0.054, -0.007] over 8 labels; chapman_ningbo -0.020 [-0.037, 0.000] over 10 labels.
Largest per-label drops: chapman_shaoxing: IAVB (-0.088), STach (-0.061), AF_AFL (-0.057); chapman_ningbo: IAVB (-0.128), SB (-0.084), SR (-0.063).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for AF_AFL on ptbxl_fold10, SA on ptbxl_fold10, IAVB on ptbxl_fold10, RBBB on ptbxl_fold10, PAC on ptbxl_fold10, AF_AFL on chapman_shaoxing, SR on chapman_shaoxing, IAVB on chapman_shaoxing, PAC on chapman_shaoxing, AF_AFL on chapman_ningbo, SR on chapman_ningbo, SB on chapman_ningbo, SA on chapman_ningbo, IAVB on chapman_ningbo, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ST-MEM was pretrained, without labels, on Chapman, Ningbo and CODE-15 and not on PTB-XL: Chapman is seen data and the PTB-XL training and test records are not.
