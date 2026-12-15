# Findings

Cross-dataset external validation of three frozen open ECG foundation models with linear probes. All numbers come from `results/` (`compare.md`, `*_layers.md`, per-model `*_ptbxl_to_chapman.md`) and `README.md`. This is milestone 1 of a work in progress.

## 1. Setup

Three frozen encoders: ECG-FM, HuBERT-ECG base and ST-MEM. For each model and each label, one logistic regression is trained on standardised embeddings from PTB-XL folds 1-9 (C chosen from six values by fold-9 AUROC; scaler and probe refit on folds 1-9). Test sets: PTB-XL fold 10, Chapman-Shaoxing, Chapman-Ningbo (PhysioNet ecg-arrhythmia, split by site) and CODE-test (827 tracings). Ten shared labels are defined in `ecgxval/labels.py` (AF_AFL, SR, SB, STach, SA, IAVB, RBBB, LVH, PVC, PAC). A label is scored on a test set only with at least 20 positives there. The main macro averages the 8 labels scored on PTB-XL fold 10 and both Chapman sites. A second macro averages the 3 labels CODE-test can score (STach, IAVB, RBBB).

Exclusions: 87 byte-identical duplicate Chapman records (first kept), records aged under 18 (133 in PTB-XL, 2097 in Chapman, 4 in CODE-test). Test sizes: PTB-XL fold 10 n=2185, Shaoxing n=10090, Ningbo n=32929, CODE-test n=823. CIs are 95% percentile bootstraps with 1000 resamples (patients for PTB-XL, records for Chapman and CODE-test). Model differences use identical resample indices, so the CI is on the paired difference.

## 2. Pretraining overlap

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG | CODE-test |
|---|---|---|---|---|---|---|
| ECG-FM | seen | seen | seen | not listed | seen | not seen |
| HuBERT-ECG | seen | seen | seen | seen | seen | not seen |
| ST-MEM | not seen | seen | seen | seen | not listed | not seen |

"Not listed" means the dataset is not among those recorded for that model here. It is not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei and SPH.

What this means:

- Only ST-MEM has an in-distribution PTB-XL fold-10 number that is not on pretraining data.
- For the Chapman sites, every model saw the data, without labels. The cross-site drop measures label and population shift for the probe, with the encoder already exposed.
- CODE-test (exams April-September 2018) is unseen at exam level for all three models. CODE and CODE-15 hold exams from 2010-2016. CODE-test has no patient ids, so overlap at patient level cannot be checked.
- The seen/unseen split does not isolate pretraining exposure. The models also differ in architecture, size and corpus.

## 3. Finding 1: layer choice changes the ECG-FM result and the ranking

The README's last-layer embeddings are the default. The ECG-FM commit message (`d7b11a5`) describes the last layer as the authors' probe protocol. For each model every tap was also probed (CNN or patch embedding, then blocks 2, 4, 6, 8, 10, 12). The tap with the highest mean fold-9 validation AUROC over the 8 labels was chosen. No test data were used. Chosen taps: ECG-FM L6 (validation 0.973), HuBERT-ECG L4 (0.947), ST-MEM block 8 (0.980).

Macro AUROC over 8 labels, last layer vs chosen layer:

| model | layer | PTB-XL fold 10 | Shaoxing | Ningbo |
|---|---|---|---|---|
| ECG-FM | last (L12) | 0.948 [0.938, 0.956] | 0.869 [0.863, 0.875] | 0.861 [0.858, 0.864] |
| ECG-FM | L6 | 0.972 [0.967, 0.976] | 0.945 [0.941, 0.949] | 0.943 [0.941, 0.945] |
| HuBERT-ECG | last (L12) | 0.917 [0.904, 0.929] | 0.907 [0.902, 0.913] | 0.902 [0.899, 0.904] |
| HuBERT-ECG | L4 | 0.934 [0.921, 0.946] | 0.923 [0.918, 0.929] | 0.916 [0.913, 0.919] |
| ST-MEM | last (L12) | 0.974 [0.969, 0.978] | 0.965 [0.962, 0.968] | 0.957 [0.955, 0.959] |
| ST-MEM | block 8 | 0.975 [0.971, 0.979] | 0.962 [0.959, 0.965] | 0.956 [0.954, 0.957] |

Macro AUROC over the 3 labels shared by all four sets (STach, IAVB, RBBB):

| model | layer | PTB-XL fold 10 | Shaoxing | Ningbo | CODE-test |
|---|---|---|---|---|---|
| ECG-FM | last (L12) | 0.989 [0.982, 0.993] | 0.923 [0.916, 0.931] | 0.929 [0.925, 0.933] | 0.986 [0.975, 0.994] |
| ECG-FM | L6 | 0.989 [0.985, 0.992] | 0.973 [0.969, 0.977] | 0.977 [0.974, 0.979] | 0.952 [0.935, 0.967] |
| HuBERT-ECG | last (L12) | 0.951 [0.935, 0.963] | 0.919 [0.909, 0.928] | 0.914 [0.909, 0.919] | 0.908 [0.871, 0.942] |
| HuBERT-ECG | L4 | 0.975 [0.964, 0.983] | 0.943 [0.934, 0.951] | 0.940 [0.936, 0.944] | 0.944 [0.916, 0.966] |
| ST-MEM | last (L12) | 0.992 [0.988, 0.994] | 0.981 [0.978, 0.984] | 0.983 [0.982, 0.985] | 0.980 [0.973, 0.987] |
| ST-MEM | block 8 | 0.992 [0.988, 0.994] | 0.982 [0.979, 0.985] | 0.985 [0.983, 0.986] | 0.969 [0.960, 0.977] |

Readings:

- ECG-FM at its last layer loses 0.079 [0.068, 0.090] macro AUROC on Shaoxing and 0.087 [0.077, 0.096] on Ningbo. At L6 the drops are 0.027 and 0.029. In `ecgfm_layers.md` the ECG-FM last layer is the worst transformer layer on Chapman (commit `d7b11a5`).
- The ranking changes. At the last layer, ECG-FM is below HuBERT-ECG on both Chapman sites (paired difference -0.039 on Shaoxing and -0.040 on Ningbo, CIs exclude zero). At the chosen layers ECG-FM is above HuBERT-ECG (+0.022 and +0.027). ST-MEM is first in both cases on Chapman.
- CODE-test goes the other way for ECG-FM on the 3-label macro: 0.986 at the last layer, 0.952 at L6. HuBERT-ECG and ST-MEM have CODE-test values at the last layer of 0.908 and 0.980. ST-MEM shows the same direction, smaller (0.980 last vs 0.969 block 8). The gap is in STach and IAVB, rate and interval labels. For ECG-FM this is zero padding (5e, `results/padding_check.md`): padding PTB-XL fold 10 and Shaoxing records after 7.3 s costs L6 more than L12 (difference in macro drop -0.022 [-0.026, -0.018] on Shaoxing, -0.012 [-0.018, -0.006] on PTB-XL), and with first-5-s windows that contain no padding ECG-FM L6 scores 0.988 on CODE-test vs 0.984 at L12. ST-MEM's smaller reversal is also a padding effect, through mixing: within the short records and within the full-length records block 8 and L12 score the same, but block 8's probe scores shift more between padded and unpadded records, which lowers its pooled AUROC (L12 minus block 8 +0.011 [+0.007, +0.016]). Padding a random 65% of PTB-XL fold 10 reproduces it (+0.012 [+0.010, +0.015]) (`results/stmem_codetest_reversal.md`). CODE-test has 28 to 37 positives per label, and the CIs are wide.
- Validation AUROC is nearly flat across the middle layers. ECG-FM: L4 0.972, L6 0.973, L8 0.972 (L8 within 0.0002 of L6). HuBERT-ECG: L4 0.947, L6 0.946, L8 0.945. ST-MEM: L6 0.977, L8 0.980, L10 0.978. The exact pick matters little. Moving away from the last layer matters for ECG-FM. The CNN or patch tap is clearly worse for all three (validation 0.870, 0.937 and 0.706).

## 4. Finding 2: cross-site results at the chosen layers

Macro AUROC over 8 labels, with drop relative to PTB-XL fold 10:

| model | PTB-XL fold 10 | Shaoxing | drop | Ningbo | drop |
|---|---|---|---|---|---|
| ECG-FM L6 | 0.972 | 0.945 | -0.027 [-0.033, -0.020] | 0.943 | -0.029 [-0.034, -0.024] |
| HuBERT-ECG L4 | 0.934 | 0.923 | -0.011 [-0.024, 0.003] | 0.916 | -0.018 [-0.030, -0.005] |
| ST-MEM block 8 | 0.975 | 0.962 | -0.013 [-0.018, -0.007] | 0.956 | -0.019 [-0.023, -0.015] |

3-label macro (STach, IAVB, RBBB), drop on CODE-test:

| model | CODE-test AUROC | drop vs PTB-XL fold 10 |
|---|---|---|
| ECG-FM L6 | 0.952 [0.935, 0.967] | -0.037 [-0.053, -0.021] |
| HuBERT-ECG L4 | 0.944 [0.916, 0.966] | -0.031 [-0.060, -0.006] |
| ST-MEM block 8 | 0.969 [0.960, 0.977] | -0.023 [-0.032, -0.014] |

Paired differences in 8-label macro AUROC (model A minus model B):

| A - B | PTB-XL fold 10 | Shaoxing | Ningbo |
|---|---|---|---|
| ECG-FM - HuBERT-ECG | 0.038 [0.027, 0.051] | 0.022 [0.017, 0.028] | 0.027 [0.024, 0.029] |
| ECG-FM - ST-MEM | -0.003 [-0.006, -0.001] | -0.017 [-0.021, -0.014] | -0.013 [-0.015, -0.011] |
| HuBERT-ECG - ST-MEM | -0.041 [-0.054, -0.030] | -0.039 [-0.044, -0.034] | -0.040 [-0.042, -0.037] |

On the 3-label macro for CODE-test, ECG-FM minus HuBERT-ECG is 0.009 [-0.008, 0.028] (CI includes zero). ECG-FM minus ST-MEM is -0.016 [-0.029, -0.006] and HuBERT-ECG minus ST-MEM is -0.025 [-0.049, -0.005].

ST-MEM is highest on every external macro. It is also the only model that did not see PTB-XL.

Labels that drop most (per-model files, drop = external minus PTB-XL fold 10):

| model | Shaoxing | Ningbo | CODE-test |
|---|---|---|---|
| ECG-FM L6 | PAC -0.107, SR -0.058, PVC -0.036 | PAC -0.096, SR -0.072, LVH -0.040 | IAVB -0.069, STach -0.036, RBBB -0.004 |
| HuBERT-ECG L4 | IAVB -0.071, PAC -0.047, RBBB -0.017 | IAVB -0.065, PAC -0.040, SA -0.037 | IAVB -0.078, STach -0.010, RBBB -0.004 |
| ST-MEM block 8 | SR -0.037, PAC -0.020, PVC -0.020 | LVH -0.100, SR -0.059, SB -0.035 | STach -0.046, IAVB -0.021, RBBB -0.001 |

Single labels with large between-model spread: PAC on Shaoxing (HuBERT-ECG 0.716, ST-MEM 0.953) and SA on Ningbo (HuBERT-ECG 0.708, ST-MEM 0.966). HuBERT-ECG's PAC AUROC is 0.762 [0.669, 0.846] even on PTB-XL fold 10, so the weakness is not a transfer effect. The HuBERT-ECG probe is not above age+sex alone for PAC on Ningbo. For ECG-FM and ST-MEM the probe beats age+sex on every scored label. Age+sex alone gives macro 0.681 (PTB-XL fold 10), 0.659 (Shaoxing), 0.664 (Ningbo) and 0.637 (CODE-test, 3 labels).

## 5. Finding 3: dataset issues others will hit

a. Ningbo codes atrial fibrillation as flutter. The Ningbo part has 0 AF codes and 7615 AFL codes (`ecgxval/labels.py`). Byte-identical recordings are coded AF in Shaoxing and AFL in Ningbo. Here AF and AFL are merged into AF_AFL. An AF probe scored separately on Ningbo would be scored against the wrong label. CODE-test's AF is also mapped to AF_AFL. Whether it includes flutter is not documented.

b. Chapman's SNOMED table gives LBBB, left anterior fascicular block and left posterior fascicular block the same code (164909002). LBBB is excluded from the label set for this reason.

c. Data hygiene in Chapman: 87 byte-identical duplicate recordings (found by SHA-256 of the `.mat` files), 2 malformed headers that the loader skips (examples named in `ecgxval/data.py`: JS01052, JS23074), and 97 records with short NaN gaps, which the loader zero-fills.

d. CODE-test lead order. The HDF5 stores leads as I, II, III, aVL, aVF, aVR. The readme inside the zip says this. The Zenodo page and the GitHub readme list aVR, aVL, aVF. The loader follows the zip readme (commit `40b5213`; the comment in `data.py` says the other order is wrong by Einthoven and Goldberger relations).

e. CODE-test padding. Records are zero-padded to 4096 samples at 400 Hz. The loader strips the padding, then zero-pads at the end to 10 s like the other sets. 539 of 827 records are shorter than 10 s (538 are 2934 samples, 7.3 s), counted from the nonzero extent of `ecg_tracings.hdf5`. These end in about 2.7 s of zeros, which enter ECG-FM's and HuBERT-ECG's second 5 s half and ST-MEM's 9 s window. A controlled test (`results/padding_check.md`) padded PTB-XL fold 10 and Shaoxing the same way: macro AUROC falls 0.010 to 0.043 depending on model and layer, most for HuBERT-ECG at both taps and ECG-FM at L6. Using only the first 5 s avoids the padding and lifts CODE-test scores for ECG-FM L6 and HuBERT-ECG, but costs 0.01 to 0.02 on full-length sets, since it discards real signal. Anyone testing fixed-window models on CODE-test should handle the short records explicitly.

f. PTB-XL label mapping. SR and PAC are narrower than the Challenge 2021 mapping on purpose (SR excludes NORM-only records, PAC excludes SVARR), so PTB-XL and Chapman labels match in meaning. Any scp code counts as positive whatever its likelihood value.

## 6. Limitations

- Frozen linear probes only. No fine-tuning, so these numbers say little about what each model could reach when fine-tuned.
- One checkpoint size per model.
- CODE-test scores only 3 labels (STach 37, IAVB 28, RBBB 34 positives), and CIs are wide. AF (13) and SB (15) fall below the 20-positive cut.
- Patient-level overlap between CODE-test and CODE/CODE-15 cannot be checked, since CODE-test has no patient ids.
- Layers were chosen on PTB-XL fold-9 validation only. A layer picked on PTB-XL may not be best for other sites. On CODE-test both reversals (ECG-FM, ST-MEM) trace to zero padding of part of the records (section 3).
- Age+sex is the only baseline. There is no supervised end-to-end model for comparison.
- No calibration analysis. All results are AUROC.
- PTB-XL fold 10 is seen in pretraining by ECG-FM and HuBERT-ECG, so their in-distribution numbers may be optimistic.

## 7. Reproduce

Setup and data (see `README.md` for weights and licences):

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    bash data/download.sh

Run:

    .venv/bin/python tests/test_data.py
    .venv/bin/python -m ecgxval.embed ptbxl chapman                  # ECG-FM
    .venv/bin/python -m ecgxval.embed --model hubert ptbxl chapman   # HuBERT-ECG base
    .venv/bin/python -m ecgxval.embed --model stmem ptbxl chapman    # ST-MEM
    .venv/bin/python -m ecgxval.probe ecgfm      # also hubert, stmem
    .venv/bin/python -m ecgxval.probe --compare ecgfm hubert stmem

Layer sweep and chosen-layer comparison:

    .venv/bin/python -m ecgxval.embed --model hubert --layers cnn,2,4,6,8,10,12 ptbxl chapman   # stmem: patch instead of cnn
    .venv/bin/python -m ecgxval.probe hubert-L4
    .venv/bin/python -m ecgxval.probe --layers hubert
    .venv/bin/python -m ecgxval.probe --compare-chosen

CODE-test (needs `h5py`) uses the same commands with `codetest` as the dataset, e.g. `.venv/bin/python tests/test_data.py codetest` and `.venv/bin/python -m ecgxval.embed --model stmem --layers 8,12 codetest`.
