# Model comparison: PTB-XL -> Chapman linear probes

Models: hubert-cnn, hubert-L2, hubert-L4, hubert-L6, hubert-L8, hubert-L10, hubert-L12. Per-model detail in `<model>_ptbxl_to_chapman.csv`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman). Macro = mean over the 8 labels scored in all three test sets (AF_AFL, SR, SB, STach, IAVB, RBBB, PVC, PAC). Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.

## AUROC per label

| label | hubert-cnn ptbxl_fold10 | hubert-L2 ptbxl_fold10 | hubert-L4 ptbxl_fold10 | hubert-L6 ptbxl_fold10 | hubert-L8 ptbxl_fold10 | hubert-L10 ptbxl_fold10 | hubert-L12 ptbxl_fold10 | hubert-cnn chapman_shaoxing | hubert-L2 chapman_shaoxing | hubert-L4 chapman_shaoxing | hubert-L6 chapman_shaoxing | hubert-L8 chapman_shaoxing | hubert-L10 chapman_shaoxing | hubert-L12 chapman_shaoxing | hubert-cnn chapman_ningbo | hubert-L2 chapman_ningbo | hubert-L4 chapman_ningbo | hubert-L6 chapman_ningbo | hubert-L8 chapman_ningbo | hubert-L10 chapman_ningbo | hubert-L12 chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 0.966 [0.947, 0.981] | 0.973 [0.955, 0.987] | 0.972 [0.954, 0.986] | 0.973 [0.956, 0.986] | 0.972 [0.955, 0.986] | 0.974 [0.959, 0.986] | 0.971 [0.956, 0.984] | 0.957 [0.953, 0.961] | 0.969 [0.966, 0.972] | 0.969 [0.966, 0.972] | 0.965 [0.962, 0.968] | 0.962 [0.958, 0.965] | 0.959 [0.955, 0.962] | 0.961 [0.957, 0.964] | 0.972 [0.970, 0.974] | 0.963 [0.961, 0.965] | 0.975 [0.973, 0.977] | 0.970 [0.968, 0.972] | 0.970 [0.968, 0.972] | 0.966 [0.963, 0.968] | 0.960 [0.958, 0.963] |
| SR | 0.848 [0.825, 0.868] | 0.852 [0.831, 0.874] | 0.861 [0.840, 0.881] | 0.863 [0.842, 0.883] | 0.855 [0.833, 0.875] | 0.849 [0.826, 0.870] | 0.846 [0.823, 0.868] | 0.900 [0.894, 0.906] | 0.910 [0.903, 0.915] | 0.913 [0.907, 0.919] | 0.922 [0.916, 0.927] | 0.924 [0.918, 0.929] | 0.919 [0.913, 0.925] | 0.912 [0.906, 0.918] | 0.867 [0.863, 0.872] | 0.877 [0.872, 0.882] | 0.884 [0.881, 0.889] | 0.889 [0.885, 0.893] | 0.893 [0.889, 0.897] | 0.894 [0.890, 0.897] | 0.884 [0.880, 0.888] |
| SB | 0.952 [0.926, 0.971] | 0.958 [0.937, 0.974] | 0.962 [0.941, 0.977] | 0.959 [0.937, 0.975] | 0.959 [0.935, 0.976] | 0.950 [0.924, 0.971] | 0.948 [0.921, 0.969] | 0.978 [0.975, 0.980] | 0.982 [0.979, 0.984] | 0.983 [0.980, 0.985] | 0.983 [0.981, 0.986] | 0.983 [0.980, 0.985] | 0.980 [0.978, 0.983] | 0.977 [0.973, 0.980] | 0.945 [0.942, 0.947] | 0.952 [0.949, 0.954] | 0.954 [0.952, 0.956] | 0.962 [0.960, 0.964] | 0.964 [0.962, 0.966] | 0.965 [0.963, 0.967] | 0.963 [0.961, 0.965] |
| STach | 0.994 [0.989, 0.998] | 0.994 [0.990, 0.997] | 0.995 [0.991, 0.998] | 0.995 [0.991, 0.998] | 0.995 [0.992, 0.998] | 0.994 [0.989, 0.997] | 0.994 [0.990, 0.997] | 0.987 [0.984, 0.990] | 0.987 [0.984, 0.990] | 0.987 [0.983, 0.989] | 0.987 [0.984, 0.990] | 0.987 [0.984, 0.990] | 0.986 [0.984, 0.989] | 0.986 [0.983, 0.988] | 0.964 [0.960, 0.968] | 0.960 [0.955, 0.964] | 0.959 [0.954, 0.964] | 0.959 [0.955, 0.964] | 0.961 [0.956, 0.965] | 0.972 [0.969, 0.975] | 0.983 [0.981, 0.985] |
| SA | 0.649 [0.582, 0.717] | 0.699 [0.638, 0.766] | 0.746 [0.683, 0.813] | 0.753 [0.692, 0.819] | 0.751 [0.692, 0.816] | 0.754 [0.695, 0.813] | 0.725 [0.654, 0.791] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.687 [0.675, 0.698] | 0.693 [0.683, 0.704] | 0.708 [0.697, 0.719] | 0.711 [0.699, 0.722] | 0.713 [0.700, 0.724] | 0.702 [0.691, 0.714] | 0.701 [0.690, 0.713] |
| IAVB | 0.928 [0.902, 0.948] | 0.925 [0.897, 0.948] | 0.932 [0.899, 0.957] | 0.915 [0.883, 0.943] | 0.894 [0.856, 0.925] | 0.877 [0.834, 0.913] | 0.862 [0.817, 0.901] | 0.888 [0.868, 0.907] | 0.861 [0.839, 0.882] | 0.861 [0.836, 0.883] | 0.848 [0.823, 0.872] | 0.841 [0.818, 0.863] | 0.819 [0.794, 0.842] | 0.794 [0.766, 0.819] | 0.882 [0.872, 0.891] | 0.870 [0.860, 0.880] | 0.867 [0.855, 0.878] | 0.854 [0.843, 0.865] | 0.832 [0.820, 0.844] | 0.791 [0.778, 0.805] | 0.770 [0.756, 0.784] |
| RBBB | 0.997 [0.995, 0.999] | 0.996 [0.994, 0.998] | 0.997 [0.995, 0.999] | 0.997 [0.995, 0.999] | 0.997 [0.995, 0.999] | 0.996 [0.993, 0.998] | 0.996 [0.993, 0.998] | 0.980 [0.973, 0.987] | 0.983 [0.978, 0.988] | 0.980 [0.972, 0.987] | 0.981 [0.974, 0.988] | 0.982 [0.975, 0.987] | 0.973 [0.964, 0.981] | 0.977 [0.969, 0.983] | 0.990 [0.989, 0.992] | 0.990 [0.988, 0.992] | 0.994 [0.992, 0.995] | 0.994 [0.993, 0.995] | 0.992 [0.991, 0.994] | 0.992 [0.990, 0.993] | 0.989 [0.987, 0.991] |
| LVH | 0.872 [0.848, 0.895] | 0.870 [0.846, 0.895] | 0.873 [0.849, 0.896] | 0.878 [0.855, 0.900] | 0.880 [0.857, 0.902] | 0.876 [0.853, 0.897] | 0.867 [0.843, 0.889] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.921 [0.910, 0.931] | 0.925 [0.916, 0.934] | 0.930 [0.921, 0.939] | 0.926 [0.917, 0.935] | 0.916 [0.906, 0.926] | 0.918 [0.908, 0.927] | 0.911 [0.902, 0.922] |
| PVC | 0.990 [0.987, 0.993] | 0.990 [0.985, 0.994] | 0.992 [0.988, 0.995] | 0.991 [0.987, 0.994] | 0.991 [0.988, 0.995] | 0.990 [0.986, 0.993] | 0.989 [0.985, 0.993] | 0.964 [0.948, 0.976] | 0.970 [0.957, 0.981] | 0.976 [0.964, 0.985] | 0.977 [0.966, 0.985] | 0.976 [0.965, 0.985] | 0.969 [0.955, 0.980] | 0.967 [0.951, 0.979] | 0.962 [0.956, 0.968] | 0.965 [0.960, 0.970] | 0.973 [0.968, 0.978] | 0.971 [0.965, 0.975] | 0.971 [0.965, 0.975] | 0.966 [0.960, 0.972] | 0.963 [0.956, 0.970] |
| PAC | 0.648 [0.564, 0.731] | 0.732 [0.639, 0.821] | 0.762 [0.669, 0.846] | 0.806 [0.722, 0.883] | 0.785 [0.691, 0.864] | 0.783 [0.697, 0.854] | 0.732 [0.646, 0.803] | 0.689 [0.656, 0.720] | 0.709 [0.679, 0.740] | 0.716 [0.684, 0.748] | 0.699 [0.667, 0.735] | 0.709 [0.678, 0.742] | 0.701 [0.669, 0.733] | 0.687 [0.655, 0.718] | 0.713 [0.698, 0.728] | 0.717 [0.701, 0.732] | 0.723 [0.707, 0.739] | 0.712 [0.695, 0.728] | 0.720 [0.704, 0.735] | 0.706 [0.690, 0.723] | 0.701 [0.686, 0.716] |
| **macro** | 0.915 [0.903, 0.927] | 0.927 [0.915, 0.940] | 0.934 [0.921, 0.946] | 0.937 [0.925, 0.949] | 0.931 [0.918, 0.942] | 0.927 [0.914, 0.938] | 0.917 [0.904, 0.929] | 0.918 [0.912, 0.923] | 0.921 [0.916, 0.927] | 0.923 [0.918, 0.929] | 0.920 [0.915, 0.926] | 0.920 [0.915, 0.926] | 0.913 [0.908, 0.919] | 0.907 [0.902, 0.913] | 0.912 [0.909, 0.915] | 0.912 [0.909, 0.914] | 0.916 [0.913, 0.919] | 0.914 [0.911, 0.916] | 0.913 [0.910, 0.915] | 0.906 [0.904, 0.909] | 0.902 [0.899, 0.904] |

## Macro drop (external minus PTB-XL fold 10)

| model | chapman_shaoxing | chapman_ningbo |
|---|---|---|
| hubert-cnn | 0.003 [-0.011, 0.016] | -0.003 [-0.015, 0.009] |
| hubert-L2 | -0.006 [-0.019, 0.008] | -0.016 [-0.028, -0.003] |
| hubert-L4 | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] |
| hubert-L6 | -0.017 [-0.029, -0.004] | -0.023 [-0.035, -0.012] |
| hubert-L8 | -0.011 [-0.023, 0.003] | -0.018 [-0.029, -0.006] |
| hubert-L10 | -0.013 [-0.026, 0.000] | -0.020 [-0.031, -0.007] |
| hubert-L12 | -0.010 [-0.023, 0.004] | -0.016 [-0.027, -0.003] |

## Paired difference in macro AUROC

| models | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| hubert-cnn - hubert-L2 | -0.012 [-0.021, -0.003] | -0.004 [-0.007, 0.000] | 0.000 [-0.002, 0.002] |
| hubert-cnn - hubert-L4 | -0.019 [-0.027, -0.008] | -0.005 [-0.009, -0.001] | -0.004 [-0.006, -0.002] |
| hubert-cnn - hubert-L6 | -0.022 [-0.031, -0.012] | -0.002 [-0.007, 0.003] | -0.002 [-0.004, 0.001] |
| hubert-cnn - hubert-L8 | -0.016 [-0.024, -0.005] | -0.003 [-0.007, 0.002] | -0.001 [-0.003, 0.001] |
| hubert-cnn - hubert-L10 | -0.011 [-0.020, -0.001] | 0.005 [0.000, 0.009] | 0.005 [0.003, 0.008] |
| hubert-cnn - hubert-L12 | -0.002 [-0.011, 0.008] | 0.011 [0.006, 0.015] | 0.010 [0.008, 0.013] |
| hubert-L2 - hubert-L4 | -0.007 [-0.011, -0.002] | -0.002 [-0.004, 0.001] | -0.004 [-0.006, -0.003] |
| hubert-L2 - hubert-L6 | -0.010 [-0.017, -0.002] | 0.001 [-0.002, 0.005] | -0.002 [-0.004, -0.000] |
| hubert-L2 - hubert-L8 | -0.004 [-0.009, 0.002] | 0.001 [-0.002, 0.004] | -0.001 [-0.003, 0.001] |
| hubert-L2 - hubert-L10 | 0.001 [-0.005, 0.008] | 0.008 [0.004, 0.012] | 0.005 [0.003, 0.007] |
| hubert-L2 - hubert-L12 | 0.010 [0.002, 0.019] | 0.014 [0.010, 0.019] | 0.010 [0.007, 0.013] |
| hubert-L4 - hubert-L6 | -0.003 [-0.009, 0.003] | 0.003 [-0.000, 0.006] | 0.002 [0.000, 0.004] |
| hubert-L4 - hubert-L8 | 0.003 [-0.001, 0.007] | 0.003 [-0.000, 0.006] | 0.003 [0.002, 0.005] |
| hubert-L4 - hubert-L10 | 0.008 [0.002, 0.013] | 0.010 [0.006, 0.013] | 0.010 [0.008, 0.012] |
| hubert-L4 - hubert-L12 | 0.017 [0.007, 0.026] | 0.016 [0.011, 0.020] | 0.014 [0.012, 0.017] |
| hubert-L6 - hubert-L8 | 0.006 [0.000, 0.012] | -0.000 [-0.003, 0.003] | 0.001 [-0.001, 0.003] |
| hubert-L6 - hubert-L10 | 0.011 [0.003, 0.017] | 0.007 [0.003, 0.011] | 0.007 [0.005, 0.010] |
| hubert-L6 - hubert-L12 | 0.020 [0.008, 0.030] | 0.013 [0.007, 0.018] | 0.012 [0.009, 0.015] |
| hubert-L8 - hubert-L10 | 0.005 [0.000, 0.009] | 0.007 [0.005, 0.010] | 0.006 [0.005, 0.008] |
| hubert-L8 - hubert-L12 | 0.014 [0.005, 0.022] | 0.013 [0.009, 0.017] | 0.011 [0.009, 0.013] |
| hubert-L10 - hubert-L12 | 0.009 [0.003, 0.016] | 0.006 [0.003, 0.009] | 0.005 [0.003, 0.007] |

## Pretraining overlap (seen in unlabelled pretraining)

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG |
|---|---|---|---|---|---|
| hubert-cnn | seen | seen | seen | seen | seen |
| hubert-L2 | seen | seen | seen | seen | seen |
| hubert-L4 | seen | seen | seen | seen | seen |
| hubert-L6 | seen | seen | seen | seen | seen |
| hubert-L8 | seen | seen | seen | seen | seen |
| hubert-L10 | seen | seen | seen | seen | seen |
| hubert-L12 | seen | seen | seen | seen | seen |

not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data.

Macro AUROC (8 labels) on ptbxl_fold10: hubert-cnn 0.915, hubert-L2 0.927, hubert-L4 0.934, hubert-L6 0.937, hubert-L8 0.931, hubert-L10 0.927, hubert-L12 0.917.
On chapman_shaoxing: hubert-cnn 0.918, hubert-L2 0.921, hubert-L4 0.923, hubert-L6 0.920, hubert-L8 0.920, hubert-L10 0.913, hubert-L12 0.907; macro drop hubert-cnn +0.003, hubert-L2 -0.006, hubert-L4 -0.011, hubert-L6 -0.017, hubert-L8 -0.011, hubert-L10 -0.013, hubert-L12 -0.010.
On chapman_ningbo: hubert-cnn 0.912, hubert-L2 0.912, hubert-L4 0.916, hubert-L6 0.914, hubert-L8 0.913, hubert-L10 0.906, hubert-L12 0.902; macro drop hubert-cnn -0.003, hubert-L2 -0.016, hubert-L4 -0.018, hubert-L6 -0.023, hubert-L8 -0.018, hubert-L10 -0.020, hubert-L12 -0.016.
Paired macro differences whose CI excludes zero: hubert-cnn - hubert-L2 on ptbxl_fold10 (-0.012 [-0.021, -0.003]); hubert-cnn - hubert-L4 on ptbxl_fold10 (-0.019 [-0.027, -0.008]); hubert-cnn - hubert-L6 on ptbxl_fold10 (-0.022 [-0.031, -0.012]); hubert-cnn - hubert-L8 on ptbxl_fold10 (-0.016 [-0.024, -0.005]); hubert-cnn - hubert-L10 on ptbxl_fold10 (-0.011 [-0.020, -0.001]); hubert-L2 - hubert-L4 on ptbxl_fold10 (-0.007 [-0.011, -0.002]); hubert-L2 - hubert-L6 on ptbxl_fold10 (-0.010 [-0.017, -0.002]); hubert-L2 - hubert-L12 on ptbxl_fold10 (+0.010 [+0.002, +0.019]); hubert-L4 - hubert-L10 on ptbxl_fold10 (+0.008 [+0.002, +0.013]); hubert-L4 - hubert-L12 on ptbxl_fold10 (+0.017 [+0.007, +0.026]); hubert-L6 - hubert-L8 on ptbxl_fold10 (+0.006 [+0.000, +0.012]); hubert-L6 - hubert-L10 on ptbxl_fold10 (+0.011 [+0.003, +0.017]); hubert-L6 - hubert-L12 on ptbxl_fold10 (+0.020 [+0.008, +0.030]); hubert-L8 - hubert-L10 on ptbxl_fold10 (+0.005 [+0.000, +0.009]); hubert-L8 - hubert-L12 on ptbxl_fold10 (+0.014 [+0.005, +0.022]); hubert-L10 - hubert-L12 on ptbxl_fold10 (+0.009 [+0.003, +0.016]); hubert-cnn - hubert-L4 on chapman_shaoxing (-0.005 [-0.009, -0.001]); hubert-cnn - hubert-L10 on chapman_shaoxing (+0.005 [+0.000, +0.009]); hubert-cnn - hubert-L12 on chapman_shaoxing (+0.011 [+0.006, +0.015]); hubert-L2 - hubert-L10 on chapman_shaoxing (+0.008 [+0.004, +0.012]); hubert-L2 - hubert-L12 on chapman_shaoxing (+0.014 [+0.010, +0.019]); hubert-L4 - hubert-L10 on chapman_shaoxing (+0.010 [+0.006, +0.013]); hubert-L4 - hubert-L12 on chapman_shaoxing (+0.016 [+0.011, +0.020]); hubert-L6 - hubert-L10 on chapman_shaoxing (+0.007 [+0.003, +0.011]); hubert-L6 - hubert-L12 on chapman_shaoxing (+0.013 [+0.007, +0.018]); hubert-L8 - hubert-L10 on chapman_shaoxing (+0.007 [+0.005, +0.010]); hubert-L8 - hubert-L12 on chapman_shaoxing (+0.013 [+0.009, +0.017]); hubert-L10 - hubert-L12 on chapman_shaoxing (+0.006 [+0.003, +0.009]); hubert-cnn - hubert-L4 on chapman_ningbo (-0.004 [-0.006, -0.002]); hubert-cnn - hubert-L10 on chapman_ningbo (+0.005 [+0.003, +0.008]); hubert-cnn - hubert-L12 on chapman_ningbo (+0.010 [+0.008, +0.013]); hubert-L2 - hubert-L4 on chapman_ningbo (-0.004 [-0.006, -0.003]); hubert-L2 - hubert-L6 on chapman_ningbo (-0.002 [-0.004, -0.000]); hubert-L2 - hubert-L10 on chapman_ningbo (+0.005 [+0.003, +0.007]); hubert-L2 - hubert-L12 on chapman_ningbo (+0.010 [+0.007, +0.013]); hubert-L4 - hubert-L6 on chapman_ningbo (+0.002 [+0.000, +0.004]); hubert-L4 - hubert-L8 on chapman_ningbo (+0.003 [+0.002, +0.005]); hubert-L4 - hubert-L10 on chapman_ningbo (+0.010 [+0.008, +0.012]); hubert-L4 - hubert-L12 on chapman_ningbo (+0.014 [+0.012, +0.017]); hubert-L6 - hubert-L10 on chapman_ningbo (+0.007 [+0.005, +0.010]); hubert-L6 - hubert-L12 on chapman_ningbo (+0.012 [+0.009, +0.015]); hubert-L8 - hubert-L10 on chapman_ningbo (+0.006 [+0.005, +0.008]); hubert-L8 - hubert-L12 on chapman_ningbo (+0.011 [+0.009, +0.013]); hubert-L10 - hubert-L12 on chapman_ningbo (+0.005 [+0.003, +0.007]).
Largest between-model spread in single-label AUROC: PAC on ptbxl_fold10 (0.158), IAVB on chapman_ningbo (0.112), SA on ptbxl_fold10 (0.105).
The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.

Layer chosen without test data: mean fold-9 validation AUROC over the 8 shared labels is cnn 0.937, L2 0.941, L4 0.947, L6 0.946, L8 0.945, L10 0.938, L12 0.931, so validation picks L4. Its test numbers: 0.923 Shaoxing, 0.916 Ningbo; drop -0.011 / -0.018. Last layer (L12): 0.907 Shaoxing, 0.902 Ningbo.
