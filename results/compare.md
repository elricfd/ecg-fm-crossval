# Model comparison: PTB-XL -> Chapman linear probes

Models: ecgfm-L6, hubert-L4, stmem-L8. Per-model detail in `<model>_ptbxl_to_chapman.md`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman). Macro = mean over the 8 labels scored in all three test sets (AF_AFL, SR, SB, STach, IAVB, RBBB, PVC, PAC). Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.

Each model is shown at the tap chosen without test data: the tap with the highest mean fold-9 validation AUROC over the 8 shared labels (`val_auroc` of the ptbxl_fold10 rows, best C per label), taps compared per model in `ecgfm_layers.md`, `hubert_layers.md`, `stmem_layers.md`. Neither Chapman site was used to choose a layer. Tap names: `<model>-L<k>` is the output of transformer block k (ECG-FM and HuBERT-ECG: 12 post-LN layers; ST-MEM: 12 pre-norm blocks, final norm applied only at L12). Chosen: ecgfm-L6 (validation macro 0.973); hubert-L4 (validation macro 0.947); stmem-L8 (validation macro 0.980).

## AUROC per label

| label | ecgfm-L6 ptbxl_fold10 | hubert-L4 ptbxl_fold10 | stmem-L8 ptbxl_fold10 | ecgfm-L6 chapman_shaoxing | hubert-L4 chapman_shaoxing | stmem-L8 chapman_shaoxing | ecgfm-L6 chapman_ningbo | hubert-L4 chapman_ningbo | stmem-L8 chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 0.980 [0.963, 0.994] | 0.972 [0.954, 0.986] | 0.988 [0.978, 0.995] | 0.993 [0.991, 0.994] | 0.969 [0.966, 0.972] | 0.996 [0.995, 0.996] | 0.987 [0.986, 0.989] | 0.975 [0.973, 0.977] | 0.995 [0.994, 0.995] |
| SR | 0.897 [0.878, 0.913] | 0.861 [0.840, 0.881] | 0.910 [0.893, 0.926] | 0.839 [0.831, 0.846] | 0.913 [0.907, 0.919] | 0.873 [0.866, 0.880] | 0.825 [0.820, 0.830] | 0.884 [0.881, 0.889] | 0.851 [0.847, 0.856] |
| SB | 0.965 [0.945, 0.980] | 0.962 [0.941, 0.977] | 0.961 [0.939, 0.978] | 0.986 [0.984, 0.988] | 0.983 [0.980, 0.985] | 0.958 [0.955, 0.962] | 0.969 [0.967, 0.971] | 0.954 [0.952, 0.956] | 0.927 [0.924, 0.930] |
| STach | 0.992 [0.984, 0.997] | 0.995 [0.991, 0.998] | 0.992 [0.983, 0.998] | 0.981 [0.979, 0.984] | 0.987 [0.983, 0.989] | 0.993 [0.991, 0.995] | 0.990 [0.988, 0.992] | 0.959 [0.954, 0.964] | 0.989 [0.988, 0.991] |
| SA | 0.921 [0.888, 0.947] | 0.746 [0.683, 0.813] | 0.949 [0.928, 0.965] | n/a | n/a | n/a | 0.937 [0.932, 0.941] | 0.708 [0.697, 0.719] | 0.966 [0.963, 0.969] |
| IAVB | 0.977 [0.968, 0.984] | 0.932 [0.899, 0.957] | 0.985 [0.978, 0.990] | 0.957 [0.947, 0.966] | 0.861 [0.836, 0.883] | 0.973 [0.967, 0.978] | 0.949 [0.942, 0.954] | 0.867 [0.855, 0.878] | 0.973 [0.970, 0.977] |
| RBBB | 0.998 [0.997, 0.999] | 0.997 [0.995, 0.999] | 0.998 [0.996, 0.999] | 0.980 [0.973, 0.988] | 0.980 [0.972, 0.987] | 0.979 [0.972, 0.986] | 0.992 [0.988, 0.995] | 0.994 [0.992, 0.995] | 0.991 [0.988, 0.995] |
| LVH | 0.903 [0.884, 0.922] | 0.873 [0.849, 0.896] | 0.924 [0.908, 0.939] | n/a | n/a | n/a | 0.863 [0.850, 0.877] | 0.930 [0.921, 0.939] | 0.824 [0.808, 0.839] |
| PVC | 0.991 [0.988, 0.994] | 0.992 [0.988, 0.995] | 0.993 [0.990, 0.996] | 0.955 [0.939, 0.968] | 0.976 [0.964, 0.985] | 0.974 [0.961, 0.985] | 0.951 [0.943, 0.959] | 0.973 [0.968, 0.978] | 0.977 [0.971, 0.981] |
| PAC | 0.976 [0.960, 0.988] | 0.762 [0.669, 0.846] | 0.973 [0.962, 0.982] | 0.869 [0.843, 0.894] | 0.716 [0.684, 0.748] | 0.953 [0.936, 0.967] | 0.879 [0.868, 0.890] | 0.723 [0.707, 0.739] | 0.942 [0.934, 0.949] |
| **macro** | 0.972 [0.967, 0.976] | 0.934 [0.921, 0.946] | 0.975 [0.971, 0.979] | 0.945 [0.941, 0.949] | 0.923 [0.918, 0.929] | 0.962 [0.959, 0.965] | 0.943 [0.941, 0.945] | 0.916 [0.913, 0.919] | 0.956 [0.954, 0.957] |

## Macro drop (external minus PTB-XL fold 10)

| model | chapman_shaoxing | chapman_ningbo |
|---|---|---|
| ecgfm-L6 | -0.027 [-0.033, -0.020] | -0.029 [-0.034, -0.024] |
| hubert-L4 | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] |
| stmem-L8 | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] |

## Paired difference in macro AUROC

| models | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| ecgfm-L6 - hubert-L4 | 0.038 [0.027, 0.051] | 0.022 [0.017, 0.028] | 0.027 [0.024, 0.029] |
| ecgfm-L6 - stmem-L8 | -0.003 [-0.006, -0.001] | -0.017 [-0.021, -0.014] | -0.013 [-0.015, -0.011] |
| hubert-L4 - stmem-L8 | -0.041 [-0.054, -0.030] | -0.039 [-0.044, -0.034] | -0.040 [-0.042, -0.037] |

## Pretraining overlap (seen in unlabelled pretraining)

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG |
|---|---|---|---|---|---|
| ecgfm-L6 | seen | seen | seen | not listed | seen |
| hubert-L4 | seen | seen | seen | seen | seen |
| stmem-L8 | not seen | seen | seen | seen | not listed |

not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data.

Macro AUROC (8 labels) on ptbxl_fold10: ecgfm-L6 0.972, hubert-L4 0.934, stmem-L8 0.975.
On chapman_shaoxing: ecgfm-L6 0.945, hubert-L4 0.923, stmem-L8 0.962; macro drop ecgfm-L6 -0.027, hubert-L4 -0.011, stmem-L8 -0.013.
On chapman_ningbo: ecgfm-L6 0.943, hubert-L4 0.916, stmem-L8 0.956; macro drop ecgfm-L6 -0.029, hubert-L4 -0.018, stmem-L8 -0.019.
Paired macro differences whose CI excludes zero: ecgfm-L6 - hubert-L4 on ptbxl_fold10 (+0.038 [+0.027, +0.051]); ecgfm-L6 - stmem-L8 on ptbxl_fold10 (-0.003 [-0.006, -0.001]); hubert-L4 - stmem-L8 on ptbxl_fold10 (-0.041 [-0.054, -0.030]); ecgfm-L6 - hubert-L4 on chapman_shaoxing (+0.022 [+0.017, +0.028]); ecgfm-L6 - stmem-L8 on chapman_shaoxing (-0.017 [-0.021, -0.014]); hubert-L4 - stmem-L8 on chapman_shaoxing (-0.039 [-0.044, -0.034]); ecgfm-L6 - hubert-L4 on chapman_ningbo (+0.027 [+0.024, +0.029]); ecgfm-L6 - stmem-L8 on chapman_ningbo (-0.013 [-0.015, -0.011]); hubert-L4 - stmem-L8 on chapman_ningbo (-0.040 [-0.042, -0.037]).
Largest between-model spread in single-label AUROC: SA on chapman_ningbo (0.258), PAC on chapman_shaoxing (0.237), PAC on chapman_ningbo (0.220).
The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.

## Reference: last transformer layer (the original default embeddings)

Macro AUROC over the same 8 labels, each model at its final layer, for comparison with the validation-chosen taps above.

| model | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| ecgfm | 0.948 [0.938, 0.956] | 0.869 [0.863, 0.875] | 0.861 [0.858, 0.864] |
| hubert | 0.917 [0.904, 0.929] | 0.907 [0.902, 0.913] | 0.902 [0.899, 0.904] |
| stmem | 0.974 [0.969, 0.978] | 0.965 [0.962, 0.968] | 0.957 [0.955, 0.959] |

| model | drop chapman_shaoxing | drop chapman_ningbo |
|---|---|---|
| ecgfm | -0.079 [-0.090, -0.068] | -0.087 [-0.096, -0.077] |
| hubert | -0.010 [-0.023, 0.004] | -0.016 [-0.027, -0.003] |
| stmem | -0.009 [-0.014, -0.004] | -0.017 [-0.022, -0.012] |

| models | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| ecgfm - hubert | +0.031 [+0.018, +0.044] | -0.039 [-0.045, -0.031] | -0.040 [-0.044, -0.037] |
| ecgfm - stmem | -0.026 [-0.035, -0.020] | -0.096 [-0.102, -0.090] | -0.096 [-0.099, -0.092] |
| hubert - stmem | -0.057 [-0.069, -0.046] | -0.058 [-0.063, -0.052] | -0.055 [-0.058, -0.052] |
