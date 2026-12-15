# ecgfm-cnn linear probes: PTB-XL -> Chapman (Shaoxing, Ningbo)

Frozen ecgfm-cnn embeddings, one logistic regression per label on standardised features. Train: PTB-XL folds 1-8; C per label from [0.0001, 0.001, 0.01, 0.1, 1.0, 10.0] by fold-9 AUROC; scaler and probe refit on folds 1-9. Test sets: ptbxl_fold10 (n=2185), chapman_shaoxing (n=10090), chapman_ningbo (n=32929). 95% CI: percentile bootstrap, 1000 resamples (patients for PTB-XL, records for Chapman), probe fixed; drop = external minus ptbxl_fold10 AUROC, CI from paired bootstrap replicates. A label is scored on a test set with at least 20 positives there. age+sex = logistic regression on age and sex alone, same splits. Convergence warnings: 0.

Exclusions (row masks, embeddings untouched): PTB-XL 21799 records, 133 aged under 18 removed. Chapman 45150 records, 87 byte-identical duplicates of an earlier record removed (first kept), 2097 aged under 18 removed, 2131 removed in total. Records with missing age are kept (PTB-XL 293, anonymised over 89; Chapman 55); age+sex fills them with 90 (PTB-XL) or the training median (Chapman).

| label | ptbxl_fold10 n_pos | AUROC [CI] | age+sex | chapman_shaoxing n_pos | AUROC [CI] | age+sex | chapman_ningbo n_pos | AUROC [CI] | age+sex | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 156 | 0.889 [0.860, 0.914] | 0.773 | 2223 | 0.817 [0.806, 0.827] | 0.783 | 7581 | 0.851 [0.846, 0.856] | 0.781 | -0.072 [-0.100, -0.040] | -0.038 [-0.064, -0.009] |
| SR | 1666 | 0.724 [0.695, 0.753] | 0.621 | 1803 | 0.679 [0.667, 0.689] | 0.647 | 5948 | 0.645 [0.639, 0.651] | 0.653 | -0.046 [-0.076, -0.016] | -0.080 [-0.109, -0.050] |
| SB | 64 | 0.933 [0.906, 0.956] | 0.569 | 3870 | 0.959 [0.955, 0.963] | 0.605 | 12540 | 0.929 [0.926, 0.931] | 0.592 | 0.026 [0.003, 0.053] | -0.004 [-0.028, 0.023] |
| STach | 82 | 0.962 [0.951, 0.972] | 0.598 | 1481 | 0.886 [0.879, 0.893] | 0.463 | 4917 | 0.938 [0.935, 0.940] | 0.452 | -0.077 [-0.088, -0.063] | -0.025 [-0.035, -0.013] |
| SA | 72 | 0.649 [0.587, 0.713] | 0.657 | 0 | n/a | n/a | 1849 | 0.552 [0.538, 0.565] | 0.678 | n/a | -0.097 [-0.164, -0.033] |
| IAVB | 79 | 0.757 [0.704, 0.805] | 0.782 | 246 | 0.640 [0.602, 0.672] | 0.677 | 881 | 0.628 [0.609, 0.647] | 0.694 | -0.117 [-0.182, -0.054] | -0.129 [-0.181, -0.072] |
| RBBB | 54 | 0.996 [0.993, 0.999] | 0.746 | 449 | 0.974 [0.965, 0.982] | 0.704 | 1276 | 0.990 [0.987, 0.992] | 0.727 | -0.023 [-0.032, -0.014] | -0.007 [-0.010, -0.003] |
| LVH | 233 | 0.837 [0.807, 0.865] | 0.641 | 15 | n/a | n/a | 627 | 0.820 [0.805, 0.835] | 0.698 | n/a | -0.017 [-0.049, 0.016] |
| PVC | 114 | 0.909 [0.881, 0.934] | 0.676 | 293 | 0.837 [0.814, 0.860] | 0.685 | 1067 | 0.842 [0.829, 0.853] | 0.688 | -0.072 [-0.107, -0.037] | -0.067 [-0.096, -0.038] |
| PAC | 39 | 0.738 [0.655, 0.806] | 0.684 | 257 | 0.584 [0.552, 0.616] | 0.709 | 1037 | 0.569 [0.552, 0.585] | 0.729 | -0.154 [-0.231, -0.068] | -0.169 [-0.241, -0.088] |
| macro, ptbxl_fold10 + chapman_shaoxing (8 labels) |  | 0.864 [0.850, 0.877] | 0.681 |  | 0.797 [0.790, 0.804] | 0.659 |  |  |  | -0.067 [-0.082, -0.051] |  |
| macro, ptbxl_fold10 + chapman_ningbo (10 labels) |  | 0.839 [0.826, 0.853] | 0.675 |  |  |  |  | 0.776 [0.773, 0.780] | 0.669 |  | -0.063 [-0.076, -0.049] |
| macro, all three (8 labels) |  | 0.864 [0.850, 0.877] | 0.681 |  | 0.797 [0.790, 0.804] | 0.659 |  | 0.799 [0.795, 0.802] | 0.664 | -0.067 [-0.082, -0.051] | -0.065 [-0.078, -0.051] |

Macro AUROC over labels scored in all three test sets is 0.864 [0.850, 0.877] on ptbxl_fold10, 0.797 [0.790, 0.804] on chapman_shaoxing, 0.799 [0.795, 0.802] on chapman_ningbo.
Macro drop vs ptbxl_fold10: chapman_shaoxing -0.067 [-0.082, -0.051] over 8 labels; chapman_ningbo -0.063 [-0.076, -0.049] over 10 labels.
Largest per-label drops: chapman_shaoxing: PAC (-0.154), IAVB (-0.117), STach (-0.077); chapman_ningbo: PAC (-0.169), IAVB (-0.129), SA (-0.097).
Labels where the two Chapman sites differ by more than 0.1 AUROC: none.
Age and sex alone give macro AUROC 0.681 on ptbxl_fold10, 0.659 on chapman_shaoxing, 0.664 on chapman_ningbo over the same labels; probe AUROC is not above age+sex for SA on ptbxl_fold10, IAVB on ptbxl_fold10, IAVB on chapman_shaoxing, PAC on chapman_shaoxing, SR on chapman_ningbo, SA on chapman_ningbo, IAVB on chapman_ningbo, PAC on chapman_ningbo.
AF and AFL are merged into AF_AFL because Chapman's Ningbo part codes AF as flutter. Not scored: SA on chapman_shaoxing (0 positives); LVH on chapman_shaoxing (15 positives).
ECG-FM was pretrained, without labels, on PTB-XL, Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG, so neither test set is unseen data for this model: the drop reflects label and population shift for the probe, with the encoder already exposed to both sources.
