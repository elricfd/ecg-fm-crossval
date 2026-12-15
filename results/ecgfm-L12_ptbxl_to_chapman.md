# ecgfm-L12 linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-L12 embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.969 [0.945, 0.987] | 0.773 | 2223 | 0.948 [0.944, 0.953] | 0.783 | 7581 | 0.931 [0.928, 0.934] | 0.781 | -0.020 [-0.039, 0.003] | -0.037 [-0.056, -0.013] |
| SR | 1666 | 0.876 [0.856, 0.895] | 0.621 | 1803 | 0.881 [0.874, 0.888] | 0.647 | 5948 | 0.859 [0.854, 0.864] | 0.653 | 0.005 [-0.015, 0.027] | -0.017 [-0.037, 0.005] |
| SB | 64 | 0.942 [0.909, 0.968] | 0.569 | 3870 | 0.839 [0.830, 0.847] | 0.605 | 12540 | 0.816 [0.811, 0.820] | 0.592 | -0.104 [-0.130, -0.068] | -0.127 [-0.153, -0.093] |
| STach | 82 | 0.989 [0.971, 0.997] | 0.598 | 1481 | 0.955 [0.949, 0.961] | 0.463 | 4917 | 0.951 [0.948, 0.955] | 0.452 | -0.033 [-0.045, -0.014] | -0.037 [-0.048, -0.019] |
| SA | 72 | 0.828 [0.780, 0.870] | 0.657 | 0 | n/a | n/a | 1849 | 0.700 [0.690, 0.711] | 0.678 | n/a | -0.127 [-0.173, -0.079] |
| IAVB | 79 | 0.980 [0.973, 0.987] | 0.782 | 246 | 0.920 [0.905, 0.933] | 0.677 | 881 | 0.909 [0.902, 0.918] | 0.694 | -0.060 [-0.077, -0.045] | -0.071 [-0.081, -0.060] |
| RBBB | 54 | 0.997 [0.995, 0.999] | 0.746 | 449 | 0.894 [0.876, 0.913] | 0.704 | 1276 | 0.927 [0.919, 0.936] | 0.727 | -0.103 [-0.120, -0.084] | -0.070 [-0.078, -0.061] |
| LVH | 233 | 0.880 [0.856, 0.901] | 0.641 | 15 | n/a | n/a | 627 | 0.852 [0.836, 0.868] | 0.698 | n/a | -0.028 [-0.054, -0.000] |
| PVC | 114 | 0.938 [0.909, 0.960] | 0.676 | 293 | 0.756 [0.729, 0.784] | 0.685 | 1067 | 0.743 [0.728, 0.758] | 0.688 | -0.182 [-0.217, -0.142] | -0.195 [-0.222, -0.164] |
| PAC | 39 | 0.893 [0.840, 0.934] | 0.684 | 257 | 0.757 [0.727, 0.784] | 0.709 | 1037 | 0.752 [0.737, 0.767] | 0.729 | -0.136 [-0.187, -0.076] | -0.141 [-0.184, -0.085] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.948 [0.938, 0.956] | 0.681 |  | 0.869 [0.863, 0.875] | 0.659 |  |  |  | -0.079 [-0.090, -0.068] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.929 [0.920, 0.937] | 0.675 |  |  |  |  | 0.844 [0.841, 0.848] | 0.669 |  | -0.085 [-0.094, -0.075] |
| macro, all three (8 labels) |  | 0.948 [0.938, 0.956] | 0.681 |  | 0.869 [0.863, 0.875] | 0.659 |  | 0.861 [0.858, 0.864] | 0.664 | -0.079 [-0.090, -0.068] | -0.087 [-0.096, -0.077] |

Macro AUROC over labels scored in all three test sets is 0.948 [0.938, 0.956] on ptbxl_fold10, 0.869 [0.863, 0.875] on chapman_shaoxing, 0.861 [0.858, 0.864] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.079 [-0.090, -0.068] over 8 labels; chapman_ningbo -0.085 [-0.094, -0.075] over 10 labels.
Largest per-label drops: chapman_shaoxing: PVC (-0.182), PAC (-0.136), SB (-0.104); chapman_ningbo: PVC (-0.195), PAC (-0.141), SA (-0.127).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; the probe beats them for every scored label.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
