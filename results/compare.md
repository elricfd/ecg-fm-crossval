# Model comparison: PTB-XL -> Chapman linear probes

Models: ecgfm, hubert, stmem. Per-model detail in `<model>_ptbxl_to_chapman.md`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman). Macro = mean over the 8 labels scored in all three test sets (AF_AFL, SR, SB, STach, IAVB, RBBB, PVC, PAC). Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.

## AUROC per label

| label | ecgfm ptbxl_fold10 | hubert ptbxl_fold10 | stmem ptbxl_fold10 | ecgfm chapman_shaoxing | hubert chapman_shaoxing | stmem chapman_shaoxing | ecgfm chapman_ningbo | hubert chapman_ningbo | stmem chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 0.969 [0.945, 0.987] | 0.971 [0.956, 0.984] | 0.988 [0.979, 0.996] | 0.948 [0.944, 0.953] | 0.961 [0.957, 0.964] | 0.994 [0.993, 0.995] | 0.931 [0.928, 0.934] | 0.960 [0.958, 0.963] | 0.989 [0.987, 0.990] |
| SR | 0.876 [0.856, 0.895] | 0.846 [0.823, 0.868] | 0.908 [0.891, 0.923] | 0.881 [0.874, 0.888] | 0.912 [0.906, 0.918] | 0.889 [0.882, 0.895] | 0.859 [0.854, 0.864] | 0.884 [0.880, 0.888] | 0.864 [0.860, 0.869] |
| SB | 0.942 [0.909, 0.968] | 0.948 [0.921, 0.969] | 0.962 [0.936, 0.979] | 0.839 [0.830, 0.847] | 0.977 [0.973, 0.980] | 0.989 [0.987, 0.991] | 0.816 [0.811, 0.820] | 0.963 [0.961, 0.965] | 0.969 [0.967, 0.971] |
| STach | 0.989 [0.971, 0.997] | 0.994 [0.990, 0.997] | 0.992 [0.985, 0.997] | 0.955 [0.949, 0.961] | 0.986 [0.983, 0.988] | 0.992 [0.990, 0.994] | 0.951 [0.948, 0.955] | 0.983 [0.981, 0.985] | 0.983 [0.981, 0.985] |
| SA | 0.828 [0.780, 0.870] | 0.725 [0.654, 0.791] | 0.947 [0.925, 0.964] | n/a | n/a | n/a | 0.700 [0.690, 0.711] | 0.701 [0.690, 0.713] | 0.957 [0.953, 0.961] |
| IAVB | 0.980 [0.973, 0.987] | 0.862 [0.817, 0.901] | 0.985 [0.979, 0.990] | 0.920 [0.905, 0.933] | 0.794 [0.766, 0.819] | 0.972 [0.966, 0.977] | 0.909 [0.902, 0.918] | 0.770 [0.756, 0.784] | 0.975 [0.972, 0.978] |
| RBBB | 0.997 [0.995, 0.999] | 0.996 [0.993, 0.998] | 0.997 [0.995, 0.999] | 0.894 [0.876, 0.913] | 0.977 [0.969, 0.983] | 0.979 [0.971, 0.985] | 0.927 [0.919, 0.936] | 0.989 [0.987, 0.991] | 0.992 [0.989, 0.995] |
| LVH | 0.880 [0.856, 0.901] | 0.867 [0.843, 0.889] | 0.915 [0.898, 0.930] | n/a | n/a | n/a | 0.852 [0.836, 0.868] | 0.911 [0.902, 0.922] | 0.802 [0.785, 0.819] |
| PVC | 0.938 [0.909, 0.960] | 0.989 [0.985, 0.993] | 0.993 [0.990, 0.996] | 0.756 [0.729, 0.784] | 0.967 [0.951, 0.979] | 0.970 [0.957, 0.981] | 0.743 [0.728, 0.758] | 0.963 [0.956, 0.970] | 0.959 [0.951, 0.966] |
| PAC | 0.893 [0.840, 0.934] | 0.732 [0.646, 0.803] | 0.970 [0.956, 0.981] | 0.757 [0.727, 0.784] | 0.687 [0.655, 0.718] | 0.936 [0.919, 0.952] | 0.752 [0.737, 0.767] | 0.701 [0.686, 0.716] | 0.925 [0.914, 0.934] |
| **macro** | 0.948 [0.938, 0.956] | 0.917 [0.904, 0.929] | 0.974 [0.969, 0.978] | 0.869 [0.863, 0.875] | 0.907 [0.902, 0.913] | 0.965 [0.962, 0.968] | 0.861 [0.858, 0.864] | 0.902 [0.899, 0.904] | 0.957 [0.955, 0.959] |

## Macro drop (external minus PTB-XL fold 10)

| model | chapman_shaoxing | chapman_ningbo |
|---|---|---|
| ecgfm | -0.079 [-0.090, -0.068] | -0.087 [-0.096, -0.077] |
| hubert | -0.010 [-0.023, 0.004] | -0.016 [-0.027, -0.003] |
| stmem | -0.009 [-0.014, -0.004] | -0.017 [-0.022, -0.012] |

## Paired difference in macro AUROC

| models | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| ecgfm - hubert | 0.031 [0.018, 0.044] | -0.039 [-0.045, -0.031] | -0.040 [-0.044, -0.037] |
| ecgfm - stmem | -0.026 [-0.035, -0.020] | -0.096 [-0.102, -0.090] | -0.096 [-0.099, -0.092] |
| hubert - stmem | -0.057 [-0.069, -0.046] | -0.058 [-0.063, -0.052] | -0.055 [-0.058, -0.052] |

## Pretraining overlap (seen in unlabelled pretraining)

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG |
|---|---|---|---|---|---|
| ecgfm | seen | seen | seen | not listed | seen |
| hubert | seen | seen | seen | seen | seen |
| stmem | not seen | seen | seen | seen | not listed |

not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data.

Macro AUROC (8 labels) on ptbxl_fold10: ecgfm 0.948, hubert 0.917, stmem 0.974.
On chapman_shaoxing: ecgfm 0.869, hubert 0.907, stmem 0.965; macro drop ecgfm -0.079, hubert -0.010, stmem -0.009.
On chapman_ningbo: ecgfm 0.861, hubert 0.902, stmem 0.957; macro drop ecgfm -0.087, hubert -0.016, stmem -0.017.
Paired macro differences whose CI excludes zero: ecgfm - hubert on ptbxl_fold10 (+0.031 [+0.018, +0.044]); ecgfm - stmem on ptbxl_fold10 (-0.026 [-0.035, -0.020]); hubert - stmem on ptbxl_fold10 (-0.057 [-0.069, -0.046]); ecgfm - hubert on chapman_shaoxing (-0.039 [-0.045, -0.031]); ecgfm - stmem on chapman_shaoxing (-0.096 [-0.102, -0.090]); hubert - stmem on chapman_shaoxing (-0.058 [-0.063, -0.052]); ecgfm - hubert on chapman_ningbo (-0.040 [-0.044, -0.037]); ecgfm - stmem on chapman_ningbo (-0.096 [-0.099, -0.092]); hubert - stmem on chapman_ningbo (-0.055 [-0.058, -0.052]).
Largest between-model spread in single-label AUROC: SA on chapman_ningbo (0.257), PAC on chapman_shaoxing (0.250), PAC on ptbxl_fold10 (0.238).
The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.
