# Model comparison: PTB-XL -> Chapman linear probes

Models: stmem-patch, stmem-L2, stmem-L4, stmem-L6, stmem-L8, stmem-L10, stmem-L12. Per-model detail in `<model>_ptbxl_to_chapman.csv`. AUROC with 95% percentile bootstrap CI (1000 resamples; patients for PTB-XL fold 10, records for Chapman). Macro = mean over the 8 labels scored in all three test sets (AF_AFL, SR, SB, STach, IAVB, RBBB, PVC, PAC). Paired differences use identical resample indices for every model (same seed, same rows), so the CI is on the difference of macro AUROCs computed on the same resamples.

## AUROC per label

| label | stmem-patch ptbxl_fold10 | stmem-L2 ptbxl_fold10 | stmem-L4 ptbxl_fold10 | stmem-L6 ptbxl_fold10 | stmem-L8 ptbxl_fold10 | stmem-L10 ptbxl_fold10 | stmem-L12 ptbxl_fold10 | stmem-patch chapman_shaoxing | stmem-L2 chapman_shaoxing | stmem-L4 chapman_shaoxing | stmem-L6 chapman_shaoxing | stmem-L8 chapman_shaoxing | stmem-L10 chapman_shaoxing | stmem-L12 chapman_shaoxing | stmem-patch chapman_ningbo | stmem-L2 chapman_ningbo | stmem-L4 chapman_ningbo | stmem-L6 chapman_ningbo | stmem-L8 chapman_ningbo | stmem-L10 chapman_ningbo | stmem-L12 chapman_ningbo |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| AF_AFL | 0.753 [0.714, 0.789] | 0.967 [0.944, 0.984] | 0.984 [0.972, 0.994] | 0.985 [0.973, 0.995] | 0.988 [0.978, 0.995] | 0.987 [0.977, 0.995] | 0.988 [0.979, 0.996] | 0.696 [0.684, 0.707] | 0.957 [0.953, 0.961] | 0.990 [0.989, 0.992] | 0.995 [0.994, 0.996] | 0.996 [0.995, 0.996] | 0.995 [0.993, 0.996] | 0.994 [0.993, 0.995] | 0.729 [0.723, 0.735] | 0.972 [0.970, 0.973] | 0.995 [0.995, 0.996] | 0.996 [0.995, 0.996] | 0.995 [0.994, 0.995] | 0.990 [0.988, 0.991] | 0.989 [0.987, 0.990] |
| SR | 0.667 [0.640, 0.694] | 0.826 [0.800, 0.849] | 0.878 [0.856, 0.896] | 0.905 [0.886, 0.921] | 0.910 [0.893, 0.926] | 0.911 [0.893, 0.926] | 0.908 [0.891, 0.923] | 0.626 [0.613, 0.639] | 0.853 [0.845, 0.861] | 0.943 [0.939, 0.948] | 0.905 [0.899, 0.911] | 0.873 [0.866, 0.880] | 0.913 [0.907, 0.919] | 0.889 [0.882, 0.895] | 0.604 [0.597, 0.611] | 0.823 [0.818, 0.828] | 0.919 [0.916, 0.923] | 0.883 [0.880, 0.888] | 0.851 [0.847, 0.856] | 0.889 [0.885, 0.893] | 0.864 [0.860, 0.869] |
| SB | 0.665 [0.598, 0.722] | 0.947 [0.927, 0.964] | 0.957 [0.936, 0.974] | 0.957 [0.933, 0.976] | 0.961 [0.939, 0.978] | 0.961 [0.937, 0.979] | 0.962 [0.936, 0.979] | 0.628 [0.617, 0.639] | 0.927 [0.922, 0.932] | 0.950 [0.946, 0.954] | 0.969 [0.966, 0.972] | 0.958 [0.955, 0.962] | 0.968 [0.965, 0.971] | 0.989 [0.987, 0.991] | 0.581 [0.574, 0.587] | 0.883 [0.879, 0.886] | 0.931 [0.929, 0.934] | 0.934 [0.931, 0.937] | 0.927 [0.924, 0.930] | 0.933 [0.930, 0.936] | 0.969 [0.967, 0.971] |
| STach | 0.811 [0.756, 0.859] | 0.983 [0.968, 0.992] | 0.994 [0.990, 0.998] | 0.993 [0.987, 0.997] | 0.992 [0.983, 0.998] | 0.993 [0.985, 0.998] | 0.992 [0.985, 0.997] | 0.751 [0.738, 0.763] | 0.965 [0.961, 0.969] | 0.994 [0.992, 0.995] | 0.993 [0.992, 0.995] | 0.993 [0.991, 0.995] | 0.994 [0.992, 0.995] | 0.992 [0.990, 0.994] | 0.769 [0.762, 0.776] | 0.944 [0.939, 0.948] | 0.991 [0.990, 0.992] | 0.988 [0.987, 0.990] | 0.989 [0.988, 0.991] | 0.991 [0.989, 0.992] | 0.983 [0.981, 0.985] |
| SA | 0.560 [0.494, 0.628] | 0.640 [0.573, 0.704] | 0.841 [0.795, 0.881] | 0.949 [0.928, 0.965] | 0.949 [0.928, 0.965] | 0.951 [0.931, 0.967] | 0.947 [0.925, 0.964] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.543 [0.529, 0.556] | 0.672 [0.660, 0.682] | 0.819 [0.809, 0.829] | 0.964 [0.960, 0.968] | 0.966 [0.963, 0.969] | 0.965 [0.962, 0.968] | 0.957 [0.953, 0.961] |
| IAVB | 0.735 [0.676, 0.786] | 0.946 [0.929, 0.962] | 0.981 [0.974, 0.987] | 0.983 [0.977, 0.988] | 0.985 [0.978, 0.990] | 0.984 [0.978, 0.989] | 0.985 [0.979, 0.990] | 0.647 [0.608, 0.681] | 0.845 [0.820, 0.869] | 0.941 [0.931, 0.951] | 0.968 [0.963, 0.973] | 0.973 [0.967, 0.978] | 0.971 [0.965, 0.976] | 0.972 [0.966, 0.977] | 0.607 [0.589, 0.626] | 0.829 [0.817, 0.840] | 0.944 [0.939, 0.949] | 0.972 [0.969, 0.975] | 0.973 [0.970, 0.977] | 0.974 [0.970, 0.977] | 0.975 [0.972, 0.978] |
| RBBB | 0.739 [0.641, 0.820] | 0.996 [0.994, 0.998] | 0.998 [0.996, 0.999] | 0.998 [0.996, 0.999] | 0.998 [0.996, 0.999] | 0.998 [0.996, 0.999] | 0.997 [0.995, 0.999] | 0.761 [0.738, 0.784] | 0.960 [0.948, 0.971] | 0.989 [0.985, 0.992] | 0.985 [0.979, 0.991] | 0.979 [0.972, 0.986] | 0.977 [0.969, 0.984] | 0.979 [0.971, 0.985] | 0.760 [0.747, 0.772] | 0.977 [0.972, 0.982] | 0.996 [0.994, 0.997] | 0.995 [0.992, 0.997] | 0.991 [0.988, 0.995] | 0.991 [0.988, 0.995] | 0.992 [0.989, 0.995] |
| LVH | 0.690 [0.655, 0.727] | 0.873 [0.850, 0.892] | 0.904 [0.885, 0.922] | 0.920 [0.905, 0.935] | 0.924 [0.908, 0.939] | 0.922 [0.905, 0.936] | 0.915 [0.898, 0.930] | n/a | n/a | n/a | n/a | n/a | n/a | n/a | 0.798 [0.782, 0.814] | 0.828 [0.811, 0.844] | 0.821 [0.805, 0.836] | 0.828 [0.812, 0.844] | 0.824 [0.808, 0.839] | 0.827 [0.812, 0.842] | 0.802 [0.785, 0.819] |
| PVC | 0.713 [0.669, 0.754] | 0.902 [0.869, 0.931] | 0.992 [0.989, 0.995] | 0.993 [0.990, 0.996] | 0.993 [0.990, 0.996] | 0.993 [0.990, 0.996] | 0.993 [0.990, 0.996] | 0.719 [0.692, 0.747] | 0.855 [0.828, 0.879] | 0.973 [0.960, 0.983] | 0.976 [0.965, 0.985] | 0.974 [0.961, 0.985] | 0.977 [0.965, 0.986] | 0.970 [0.957, 0.981] | 0.736 [0.723, 0.750] | 0.840 [0.825, 0.854] | 0.963 [0.956, 0.970] | 0.965 [0.958, 0.971] | 0.977 [0.971, 0.981] | 0.974 [0.969, 0.979] | 0.959 [0.951, 0.966] |
| PAC | 0.564 [0.485, 0.649] | 0.731 [0.662, 0.804] | 0.919 [0.887, 0.948] | 0.976 [0.966, 0.984] | 0.973 [0.962, 0.982] | 0.971 [0.959, 0.981] | 0.970 [0.956, 0.981] | 0.566 [0.533, 0.598] | 0.675 [0.641, 0.708] | 0.875 [0.851, 0.897] | 0.956 [0.939, 0.970] | 0.953 [0.936, 0.967] | 0.944 [0.926, 0.959] | 0.936 [0.919, 0.952] | 0.573 [0.555, 0.590] | 0.670 [0.654, 0.687] | 0.863 [0.850, 0.876] | 0.949 [0.941, 0.956] | 0.942 [0.934, 0.949] | 0.931 [0.921, 0.941] | 0.925 [0.914, 0.934] |
| **macro** | 0.706 [0.682, 0.726] | 0.912 [0.901, 0.924] | 0.963 [0.957, 0.968] | 0.974 [0.969, 0.978] | 0.975 [0.971, 0.979] | 0.975 [0.970, 0.978] | 0.974 [0.969, 0.978] | 0.674 [0.666, 0.683] | 0.880 [0.873, 0.886] | 0.957 [0.953, 0.961] | 0.968 [0.965, 0.971] | 0.962 [0.959, 0.965] | 0.967 [0.964, 0.970] | 0.965 [0.962, 0.968] | 0.670 [0.665, 0.674] | 0.867 [0.864, 0.871] | 0.950 [0.948, 0.952] | 0.960 [0.959, 0.962] | 0.956 [0.954, 0.957] | 0.959 [0.958, 0.961] | 0.957 [0.955, 0.959] |

## Macro drop (external minus PTB-XL fold 10)

| model | chapman_shaoxing | chapman_ningbo |
|---|---|---|
| stmem-patch | -0.032 [-0.054, -0.007] | -0.036 [-0.055, -0.012] |
| stmem-L2 | -0.032 [-0.046, -0.020] | -0.045 [-0.057, -0.034] |
| stmem-L4 | -0.006 [-0.012, 0.002] | -0.013 [-0.018, -0.006] |
| stmem-L6 | -0.005 [-0.010, 0.000] | -0.014 [-0.018, -0.009] |
| stmem-L8 | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] |
| stmem-L10 | -0.008 [-0.012, -0.002] | -0.015 [-0.020, -0.010] |
| stmem-L12 | -0.009 [-0.014, -0.004] | -0.017 [-0.022, -0.012] |

## Paired difference in macro AUROC

| models | ptbxl_fold10 | chapman_shaoxing | chapman_ningbo |
|---|---|---|---|
| stmem-patch - stmem-L2 | -0.206 [-0.230, -0.186] | -0.206 [-0.215, -0.195] | -0.197 [-0.202, -0.193] |
| stmem-patch - stmem-L4 | -0.257 [-0.280, -0.236] | -0.283 [-0.292, -0.274] | -0.280 [-0.285, -0.276] |
| stmem-patch - stmem-L6 | -0.268 [-0.290, -0.248] | -0.294 [-0.303, -0.285] | -0.290 [-0.295, -0.286] |
| stmem-patch - stmem-L8 | -0.269 [-0.291, -0.249] | -0.288 [-0.297, -0.279] | -0.286 [-0.290, -0.281] |
| stmem-patch - stmem-L10 | -0.269 [-0.291, -0.249] | -0.293 [-0.302, -0.284] | -0.289 [-0.294, -0.285] |
| stmem-patch - stmem-L12 | -0.269 [-0.290, -0.248] | -0.291 [-0.300, -0.282] | -0.287 [-0.292, -0.282] |
| stmem-L2 - stmem-L4 | -0.051 [-0.061, -0.041] | -0.077 [-0.083, -0.072] | -0.083 [-0.086, -0.080] |
| stmem-L2 - stmem-L6 | -0.062 [-0.072, -0.052] | -0.089 [-0.094, -0.083] | -0.093 [-0.096, -0.090] |
| stmem-L2 - stmem-L8 | -0.063 [-0.073, -0.053] | -0.083 [-0.088, -0.077] | -0.088 [-0.092, -0.085] |
| stmem-L2 - stmem-L10 | -0.062 [-0.072, -0.052] | -0.087 [-0.093, -0.081] | -0.092 [-0.095, -0.089] |
| stmem-L2 - stmem-L12 | -0.062 [-0.072, -0.052] | -0.085 [-0.091, -0.080] | -0.090 [-0.093, -0.086] |
| stmem-L4 - stmem-L6 | -0.011 [-0.015, -0.008] | -0.011 [-0.014, -0.009] | -0.010 [-0.011, -0.008] |
| stmem-L4 - stmem-L8 | -0.012 [-0.016, -0.009] | -0.005 [-0.008, -0.002] | -0.005 [-0.007, -0.004] |
| stmem-L4 - stmem-L10 | -0.012 [-0.015, -0.008] | -0.010 [-0.013, -0.007] | -0.009 [-0.011, -0.007] |
| stmem-L4 - stmem-L12 | -0.012 [-0.015, -0.008] | -0.008 [-0.011, -0.005] | -0.007 [-0.008, -0.005] |
| stmem-L6 - stmem-L8 | -0.001 [-0.003, 0.000] | 0.006 [0.005, 0.007] | 0.005 [0.004, 0.005] |
| stmem-L6 - stmem-L10 | -0.001 [-0.002, 0.001] | 0.001 [-0.000, 0.003] | 0.001 [0.000, 0.002] |
| stmem-L6 - stmem-L12 | -0.001 [-0.002, 0.001] | 0.003 [0.002, 0.005] | 0.003 [0.002, 0.004] |
| stmem-L8 - stmem-L10 | 0.000 [-0.001, 0.002] | -0.005 [-0.006, -0.004] | -0.004 [-0.004, -0.003] |
| stmem-L8 - stmem-L12 | 0.001 [-0.001, 0.002] | -0.003 [-0.004, -0.001] | -0.001 [-0.002, -0.000] |
| stmem-L10 - stmem-L12 | 0.000 [-0.001, 0.002] | 0.002 [0.001, 0.003] | 0.002 [0.001, 0.003] |

## Pretraining overlap (seen in unlabelled pretraining)

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG |
|---|---|---|---|---|---|
| stmem-patch | not seen | seen | seen | seen | not listed |
| stmem-L2 | not seen | seen | seen | seen | not listed |
| stmem-L4 | not seen | seen | seen | seen | not listed |
| stmem-L6 | not seen | seen | seen | seen | not listed |
| stmem-L8 | not seen | seen | seen | seen | not listed |
| stmem-L10 | not seen | seen | seen | seen | not listed |
| stmem-L12 | not seen | seen | seen | seen | not listed |

not listed = not among the datasets recorded for that model here, not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei, SPH. ST-MEM is the only model that did not see PTB-XL, so its PTB-XL fold-10 number is the only in-distribution figure not on pretraining data.

Macro AUROC (8 labels) on ptbxl_fold10: stmem-patch 0.706, stmem-L2 0.912, stmem-L4 0.963, stmem-L6 0.974, stmem-L8 0.975, stmem-L10 0.975, stmem-L12 0.974.
On chapman_shaoxing: stmem-patch 0.674, stmem-L2 0.880, stmem-L4 0.957, stmem-L6 0.968, stmem-L8 0.962, stmem-L10 0.967, stmem-L12 0.965; macro drop stmem-patch -0.032, stmem-L2 -0.032, stmem-L4 -0.006, stmem-L6 -0.005, stmem-L8 -0.013, stmem-L10 -0.008, stmem-L12 -0.009.
On chapman_ningbo: stmem-patch 0.670, stmem-L2 0.867, stmem-L4 0.950, stmem-L6 0.960, stmem-L8 0.956, stmem-L10 0.959, stmem-L12 0.957; macro drop stmem-patch -0.036, stmem-L2 -0.045, stmem-L4 -0.013, stmem-L6 -0.014, stmem-L8 -0.019, stmem-L10 -0.015, stmem-L12 -0.017.
Paired macro differences whose CI excludes zero: stmem-patch - stmem-L2 on ptbxl_fold10 (-0.206 [-0.230, -0.186]); stmem-patch - stmem-L4 on ptbxl_fold10 (-0.257 [-0.280, -0.236]); stmem-patch - stmem-L6 on ptbxl_fold10 (-0.268 [-0.290, -0.248]); stmem-patch - stmem-L8 on ptbxl_fold10 (-0.269 [-0.291, -0.249]); stmem-patch - stmem-L10 on ptbxl_fold10 (-0.269 [-0.291, -0.249]); stmem-patch - stmem-L12 on ptbxl_fold10 (-0.269 [-0.290, -0.248]); stmem-L2 - stmem-L4 on ptbxl_fold10 (-0.051 [-0.061, -0.041]); stmem-L2 - stmem-L6 on ptbxl_fold10 (-0.062 [-0.072, -0.052]); stmem-L2 - stmem-L8 on ptbxl_fold10 (-0.063 [-0.073, -0.053]); stmem-L2 - stmem-L10 on ptbxl_fold10 (-0.062 [-0.072, -0.052]); stmem-L2 - stmem-L12 on ptbxl_fold10 (-0.062 [-0.072, -0.052]); stmem-L4 - stmem-L6 on ptbxl_fold10 (-0.011 [-0.015, -0.008]); stmem-L4 - stmem-L8 on ptbxl_fold10 (-0.012 [-0.016, -0.009]); stmem-L4 - stmem-L10 on ptbxl_fold10 (-0.012 [-0.015, -0.008]); stmem-L4 - stmem-L12 on ptbxl_fold10 (-0.012 [-0.015, -0.008]); stmem-patch - stmem-L2 on chapman_shaoxing (-0.206 [-0.215, -0.195]); stmem-patch - stmem-L4 on chapman_shaoxing (-0.283 [-0.292, -0.274]); stmem-patch - stmem-L6 on chapman_shaoxing (-0.294 [-0.303, -0.285]); stmem-patch - stmem-L8 on chapman_shaoxing (-0.288 [-0.297, -0.279]); stmem-patch - stmem-L10 on chapman_shaoxing (-0.293 [-0.302, -0.284]); stmem-patch - stmem-L12 on chapman_shaoxing (-0.291 [-0.300, -0.282]); stmem-L2 - stmem-L4 on chapman_shaoxing (-0.077 [-0.083, -0.072]); stmem-L2 - stmem-L6 on chapman_shaoxing (-0.089 [-0.094, -0.083]); stmem-L2 - stmem-L8 on chapman_shaoxing (-0.083 [-0.088, -0.077]); stmem-L2 - stmem-L10 on chapman_shaoxing (-0.087 [-0.093, -0.081]); stmem-L2 - stmem-L12 on chapman_shaoxing (-0.085 [-0.091, -0.080]); stmem-L4 - stmem-L6 on chapman_shaoxing (-0.011 [-0.014, -0.009]); stmem-L4 - stmem-L8 on chapman_shaoxing (-0.005 [-0.008, -0.002]); stmem-L4 - stmem-L10 on chapman_shaoxing (-0.010 [-0.013, -0.007]); stmem-L4 - stmem-L12 on chapman_shaoxing (-0.008 [-0.011, -0.005]); stmem-L6 - stmem-L8 on chapman_shaoxing (+0.006 [+0.005, +0.007]); stmem-L6 - stmem-L12 on chapman_shaoxing (+0.003 [+0.002, +0.005]); stmem-L8 - stmem-L10 on chapman_shaoxing (-0.005 [-0.006, -0.004]); stmem-L8 - stmem-L12 on chapman_shaoxing (-0.003 [-0.004, -0.001]); stmem-L10 - stmem-L12 on chapman_shaoxing (+0.002 [+0.001, +0.003]); stmem-patch - stmem-L2 on chapman_ningbo (-0.197 [-0.202, -0.193]); stmem-patch - stmem-L4 on chapman_ningbo (-0.280 [-0.285, -0.276]); stmem-patch - stmem-L6 on chapman_ningbo (-0.290 [-0.295, -0.286]); stmem-patch - stmem-L8 on chapman_ningbo (-0.286 [-0.290, -0.281]); stmem-patch - stmem-L10 on chapman_ningbo (-0.289 [-0.294, -0.285]); stmem-patch - stmem-L12 on chapman_ningbo (-0.287 [-0.292, -0.282]); stmem-L2 - stmem-L4 on chapman_ningbo (-0.083 [-0.086, -0.080]); stmem-L2 - stmem-L6 on chapman_ningbo (-0.093 [-0.096, -0.090]); stmem-L2 - stmem-L8 on chapman_ningbo (-0.088 [-0.092, -0.085]); stmem-L2 - stmem-L10 on chapman_ningbo (-0.092 [-0.095, -0.089]); stmem-L2 - stmem-L12 on chapman_ningbo (-0.090 [-0.093, -0.086]); stmem-L4 - stmem-L6 on chapman_ningbo (-0.010 [-0.011, -0.008]); stmem-L4 - stmem-L8 on chapman_ningbo (-0.005 [-0.007, -0.004]); stmem-L4 - stmem-L10 on chapman_ningbo (-0.009 [-0.011, -0.007]); stmem-L4 - stmem-L12 on chapman_ningbo (-0.007 [-0.008, -0.005]); stmem-L6 - stmem-L8 on chapman_ningbo (+0.005 [+0.004, +0.005]); stmem-L6 - stmem-L10 on chapman_ningbo (+0.001 [+0.000, +0.002]); stmem-L6 - stmem-L12 on chapman_ningbo (+0.003 [+0.002, +0.004]); stmem-L8 - stmem-L10 on chapman_ningbo (-0.004 [-0.004, -0.003]); stmem-L8 - stmem-L12 on chapman_ningbo (-0.001 [-0.002, -0.000]); stmem-L10 - stmem-L12 on chapman_ningbo (+0.002 [+0.001, +0.003]).
Largest between-model spread in single-label AUROC: SA on chapman_ningbo (0.423), PAC on ptbxl_fold10 (0.412), PAC on chapman_shaoxing (0.391).
The seen/unseen split does not isolate pretraining exposure: models also differ in architecture, size and pretraining corpus, and each probe is trained on PTB-XL.

Layer chosen without test data: mean fold-9 validation AUROC over the 8 shared labels is patch 0.706, L2 0.926, L4 0.969, L6 0.977, L8 0.980, L10 0.978, L12 0.975, so validation picks L8. Its test numbers: 0.962 Shaoxing, 0.956 Ningbo; drop -0.013 / -0.019. Last layer (L12): 0.965 Shaoxing, 0.957 Ningbo.
