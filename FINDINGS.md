# ECG model comparison

The [results](results/compare.md) compare ECG-FM, HuBERT-ECG base and ST-MEM with each encoder frozen. See [reproduction instructions](#reproduce-the-comparison) for the data and model weights.

## Probe training and test sets

For each model and each label, one logistic regression is trained on standardised embeddings from PTB-XL folds 1-8, C is chosen from six values by fold-9 AUROC, and scaler and probe are refit on folds 1-9. Test sets: PTB-XL fold 10, Chapman-Shaoxing, Chapman-Ningbo (PhysioNet ecg-arrhythmia, split by site) and CODE-test (827 tracings). Ten shared labels are defined in `ecgxval/labels.py` (AF_AFL, SR, SB, STach, SA, IAVB, RBBB, LVH, PVC, PAC). A label is scored on a test set only with at least 20 positives there. The main macro averages the 8 labels scored on PTB-XL fold 10 and both Chapman sites. A second macro averages the 3 labels CODE-test can score (STach, IAVB, RBBB).

Exclusions: 87 byte-identical duplicate Chapman records (first kept), records aged under 18 (133 in PTB-XL, 2097 in Chapman, 4 in CODE-test). Test sizes: PTB-XL fold 10 n=2185, Shaoxing n=10090, Ningbo n=32929, CODE-test n=823. CIs are 95% percentile bootstraps with 1000 resamples (patients for PTB-XL, records for Chapman and CODE-test). Model differences use identical resample indices, so the CI is on the paired difference.

## Pretraining overlap

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG | CODE-test |
|---|---|---|---|---|---|---|
| ECG-FM | seen | seen | seen | not listed | seen | not seen |
| HuBERT-ECG | seen | seen | seen | seen | seen | not seen |
| ST-MEM | not seen | seen | seen | seen | not listed | not seen |

"Not listed" means the dataset is not among those recorded for that model here. It is not a claim of absence. HuBERT-ECG also saw CPSC, PTB, Georgia, Hefei and SPH.

- Only ST-MEM has an in-distribution PTB-XL fold-10 number that is not on pretraining data.
- For the Chapman sites, every model saw the data, without labels. The cross-site drop measures label and population shift for the probe, with the encoder already exposed.
- CODE-test (exams April-September 2018) is unseen at exam level for all three models. CODE and CODE-15 hold exams from 2010-2016. CODE-test has no patient ids, so overlap at patient level cannot be checked.
- The seen/unseen split does not isolate pretraining exposure. The models also differ in architecture, size and corpus.

## Layer selection

`ecgxval.embed` without `--layers` takes the last layer, which the ECG-FM commit message (`d7b11a5`) describes as the authors' probe protocol. For each model every tap was also probed (CNN or patch embedding, then blocks 2, 4, 6, 8, 10, 12). The tap with the highest mean fold-9 validation AUROC over the 8 labels was chosen. No test data were used. Chosen taps: ECG-FM L6, HuBERT-ECG L4, ST-MEM block 8.

![8-label macro AUROC per transformer layer on PTB-XL fold 10, Shaoxing and Ningbo, one panel per model, band = 95% CI](figures/layer_sweep.png)

![Macro AUROC with 95% CI at the last layer and at the validation-chosen layer, per model and test set](figures/last_vs_chosen.png)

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

- ECG-FM at its last layer loses 0.079 [0.068, 0.090] macro AUROC on Shaoxing and 0.087 [0.077, 0.096] on Ningbo. At L6 the drops are 0.027 and 0.029. Of the [transformer layers tested](results/ecgfm_layers.md), the last scored lowest at both Chapman sites.
- At the last layer, ECG-FM is below HuBERT-ECG on both Chapman sites (paired difference -0.039 on Shaoxing and -0.040 on Ningbo, CIs exclude zero). At the chosen layers ECG-FM is above HuBERT-ECG (+0.022 and +0.027). ST-MEM is first in both cases on Chapman.
- CODE-test goes the other way for ECG-FM and ST-MEM on the 3-label macro (last column above): the last layer beats the chosen one. The gap is in STach and IAVB, rate and interval labels. Both reversals come from the zero padding of CODE-test's short records (see [padding](#code-test-padding)).
- ECG-FM (`results/padding_check.md`): padding PTB-XL fold 10 and Shaoxing records after 7.3 s costs L6 more than L12 (difference in macro drop -0.022 [-0.026, -0.018] on Shaoxing, -0.012 [-0.018, -0.006] on PTB-XL). With first-5-s windows, which contain no padding, L6 scores 0.988 on CODE-test and L12 0.984.
- ST-MEM (`results/stmem_codetest_reversal.md`): within the short records and within the full-length records block 8 and L12 score the same. Block 8's probe scores shift more between padded and unpadded records, which lowers its AUROC once the two groups are pooled (L12 minus block 8 +0.011 [+0.007, +0.016]). Padding a random 65% of PTB-XL fold 10 reproduces the gap (+0.012 [+0.010, +0.015]).
- Validation AUROC is nearly flat across the middle layers. ECG-FM: L4 0.972, L6 0.973, L8 0.972 (L8 within 0.0002 of L6). HuBERT-ECG: L4 0.947, L6 0.946, L8 0.945. ST-MEM: L6 0.977, L8 0.980, L10 0.978. The CNN or patch tap is clearly worse for all three (validation 0.870, 0.937 and 0.706).

## Differences between sites and models

Macro drop relative to PTB-XL fold 10 (8-label macro on the Chapman sites, 3-label macro on CODE-test):

| model | Shaoxing | Ningbo | CODE-test |
|---|---|---|---|
| ECG-FM L6 | -0.027 [-0.033, -0.020] | -0.029 [-0.034, -0.024] | -0.037 [-0.053, -0.021] |
| HuBERT-ECG L4 | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] | -0.031 [-0.060, -0.006] |
| ST-MEM block 8 | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] | -0.023 [-0.032, -0.014] |

Paired differences in 8-label macro AUROC (model A minus model B):

| A - B | PTB-XL fold 10 | Shaoxing | Ningbo |
|---|---|---|---|
| ECG-FM - HuBERT-ECG | 0.038 [0.027, 0.051] | 0.022 [0.017, 0.028] | 0.027 [0.024, 0.029] |
| ECG-FM - ST-MEM | -0.003 [-0.006, -0.001] | -0.017 [-0.021, -0.014] | -0.013 [-0.015, -0.011] |
| HuBERT-ECG - ST-MEM | -0.041 [-0.054, -0.030] | -0.039 [-0.044, -0.034] | -0.040 [-0.042, -0.037] |

On the 3-label macro for CODE-test, ECG-FM minus HuBERT-ECG is 0.009 [-0.008, 0.028] (CI includes zero). ECG-FM minus ST-MEM is -0.016 [-0.029, -0.006] and HuBERT-ECG minus ST-MEM is -0.025 [-0.049, -0.005].

### Individual labels

![AUROC per label at the chosen layers on PTB-XL fold 10, Shaoxing, Ningbo and CODE-test, one panel per model](figures/per_label.png)

Largest drop from PTB-XL fold 10 per model: ECG-FM PAC (-0.107 on Shaoxing, -0.096 on Ningbo), HuBERT-ECG IAVB (-0.071 on Shaoxing, -0.065 on Ningbo, -0.078 on CODE-test), ST-MEM LVH (-0.100 on Ningbo).

Single labels with large between-model spread: PAC on Shaoxing (HuBERT-ECG 0.716, ST-MEM 0.953) and SA on Ningbo (HuBERT-ECG 0.708, ST-MEM 0.966). HuBERT-ECG's PAC AUROC is 0.762 [0.669, 0.846] even on PTB-XL fold 10, so the weakness is not a transfer effect. The HuBERT-ECG probe is not above age+sex alone for PAC on Ningbo. For ECG-FM and ST-MEM the probe beats age+sex on every scored label. Age+sex alone gives macro 0.681 (PTB-XL fold 10), 0.659 (Shaoxing), 0.664 (Ningbo) and 0.637 (CODE-test, 3 labels).

## Labels and signal processing

### Chapman diagnosis codes

Ningbo has 7,615 atrial flutter (AFL) codes and no atrial fibrillation (AF) codes. [Twelve identical waveform pairs](https://github.com/elricfd/ecg-dataset-errata) carry AF in Shaoxing and AFL in Ningbo. With no positive AF labels in Ningbo, a separate AF AUROC is undefined. The [label mapping](ecgxval/labels.py) combines AF and AFL. It also assigns CODE-test AF to this category, although the CODE-test documentation does not say whether AF includes flutter.

Chapman's SNOMED table gives LBBB, left anterior fascicular block and left posterior fascicular block the same code (164909002). LBBB is excluded from the label set for this reason.

The [loader](ecgxval/data.py) skips two malformed headers (JS01052 and JS23074) and fills short NaN gaps in 97 records with zeros. The duplicate check compares SHA-256 hashes of the `.mat` files.

### CODE-test lead order

The [loader](ecgxval/data.py) reads the first six HDF5 channels as I, II, III, aVL, aVF, aVR. The README inside the archive and a [check against leads I and II](https://github.com/elricfd/ecg-dataset-errata/blob/main/code-test/lead_check.py) support this order. The Zenodo description and GitHub README listed aVR, aVL, aVF.

### CODE-test padding

Records are zero-padded to 4096 samples at 400 Hz. The loader strips the padding, then zero-pads at the end to 10 s like the other sets. 539 of 827 records are shorter than 10 s (538 are 2934 samples, 7.3 s), counted from the nonzero extent of `ecg_tracings.hdf5`. These end in about 2.7 s of zeros, which enter ECG-FM's and HuBERT-ECG's second 5 s half and ST-MEM's 9 s window. A controlled test (`results/padding_check.md`) padded PTB-XL fold 10 and Shaoxing the same way: macro AUROC falls 0.010 to 0.043 depending on model and layer, most for HuBERT-ECG at both taps and ECG-FM at L6. Using only the first 5 s avoids the padding and lifts CODE-test scores for ECG-FM L6 and HuBERT-ECG, but costs 0.01 to 0.02 on full-length sets, since it discards real signal.

![CODE-test 3-label macro AUROC with 95% CI: whole 10 s record against the first 5 s window, ECG-FM and HuBERT-ECG at the last and chosen layers](figures/codetest_padding.png)

### PTB-XL label mapping

SR and PAC are narrower than the Challenge 2021 mapping on purpose (SR excludes NORM-only records, PAC excludes SVARR), so PTB-XL and Chapman labels match in meaning. Any scp code counts as positive whatever its likelihood value.

## Limitations

- The comparison covers one checkpoint per model and frozen encoders only. Fine-tuning could change the ranking.
- CODE-test scores only 3 labels (STach 37, IAVB 28, RBBB 34 positives), and CIs are wide. AF (13) and SB (15) fall below the 20-positive cut.
- Layers were chosen on PTB-XL fold-9 validation only. A layer picked on PTB-XL may not be best for other sites.
- Age+sex is the only baseline. There is no supervised end-to-end model for comparison.
- AUROC measures discrimination. Calibration was not assessed.
- Pretraining exposure differs by model (see [pretraining overlap](#pretraining-overlap)), so the PTB-XL fold-10 numbers for ECG-FM and HuBERT-ECG may be optimistic.

## Redraw the figures

Run these commands from the repository root on macOS or Linux. The figures use the [committed CSVs](results/). The probe test uses synthetic data.

```sh
python3 -m venv .venv
. .venv/bin/activate
python -m pip install -r requirements.txt
python tests/test_probe.py
python -m ecgxval.figures
```

## Reproduce the comparison

Start with the [environment above](#redraw-the-figures). [The download script](data/download.sh) fetches PTB-XL 1.0.3 (2.6 GB), ecg-arrhythmia 1.0.0 (5.3 GB) and CODE-test (218 MB). It checks SHA-256 for ecg-arrhythmia and MD5 for CODE-test.

```sh
sh data/download.sh
python tests/test_data.py ptbxl chapman codetest
```

Download ECG-FM (MIT, 1.1 GB) and HuBERT-ECG base (CC BY-NC 4.0), then clone ST-MEM. Review the downloaded `hubert_ecg.py` before loading HuBERT-ECG. The loader executes it with `trust_remote_code=True`.

```sh
curl -fL --create-dirs -o scratch_models/ckpt/ecg-fm/mimic_iv_ecg_physionet_pretrained.pt \
  https://huggingface.co/wanglab/ecg-fm/resolve/main/mimic_iv_ecg_physionet_pretrained.pt
hf download Edoardo-Coppola/hubert-ecg-base --local-dir scratch_models/ckpt/hubert-ecg-base
git clone https://github.com/bakqui/ST-MEM scratch_models/stmem_src
mkdir -p scratch_models/ckpt/st-mem
```

Save the Encoder checkpoint linked in the [ST-MEM README](https://github.com/bakqui/ST-MEM#readme) as `scratch_models/ckpt/st-mem/st_mem_encoder.pth`. The VUNO checkpoint has no open licence.

The comparison needs bootstrap results for each default model and each layer. Run the full sweep from a fresh checkout. If you resume a partial run, request only the missing layers for each dataset. The extractor skips a batch of layers if any requested file already exists.

```sh
(
  set -e
  for model in ecgfm hubert stmem
  do
    first=cnn
    if [ "$model" = stmem ]; then first=patch; fi
    python -m ecgxval.embed --model "$model" ptbxl chapman codetest
    python -m ecgxval.probe "$model"
    python -m ecgxval.embed --model "$model" --layers "$first,2,4,6,8,10,12" ptbxl chapman codetest
    for layer in "$first" L2 L4 L6 L8 L10 L12
    do
      python -m ecgxval.probe "$model-$layer"
    done
    python -m ecgxval.probe --layers "$model"
  done
  python -m ecgxval.probe --compare-chosen
)
```

The last command writes [compare.csv](results/compare.csv) and [compare.md](results/compare.md). Each probe also writes a Markdown report, including reports for layers omitted from this repository.

[Padding checks](ecgxval/padcheck.py) require extra embeddings for padded records and five-second windows. The [ST-MEM analysis](ecgxval/stmem_reversal.py) uses the padded embeddings. For the remaining tests, [test_embed.py](tests/test_embed.py) needs PTB-XL and the weights, and [test_labels.py](tests/test_labels.py) lists the additional Challenge 2021 headers it uses.
