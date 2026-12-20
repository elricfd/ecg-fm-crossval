# ECG model comparison

ECG-FM ranked below HuBERT-ECG at both Chapman sites when the probes used the last layer. Using the layer selected on PTB-XL reversed that order. ST-MEM ranked first either way. See the [paired estimates](results/compare.md) or [repeat the comparison](#reproduce-the-comparison).

## Probe training and test sets

Each encoder stayed frozen. For each of the [ten labels](ecgxval/labels.py), the probe fitted a logistic regression to standardised embeddings from PTB-XL folds 1–8. Fold 9 selected the regularisation parameter C from 0.0001, 0.001, 0.01, 0.1, 1 and 10 by AUROC. The final fit used folds 1–9 for both the scaler and the probe.

A test set needed at least 20 positives per label. PTB-XL fold 10 and both Chapman sites shared eight eligible labels (AF_AFL, SR, SB, STach, IAVB, RBBB, PVC and PAC). The four-way comparison averages AUROC for STach, IAVB and RBBB. Shaoxing had no SA positives and only 15 LVH positives. The separate PTB-XL versus Ningbo comparison uses all ten labels. CODE-test also annotates AF and SB, but only 13 and 15 records were positive. Unannotated labels count as missing.

The analysis excluded patients under 18 (133 PTB-XL, 2,097 Chapman, 4 CODE-test) and kept the first copy of each identical Chapman waveform. The 87 duplicates overlap with the age exclusions. The age and sex baseline used the same splits. It assigned 90 to the 293 masked PTB-XL ages above 89 and the training median to the 55 missing Chapman ages.

The test sets contained 2,185 records from PTB-XL fold 10, 10,090 from Shaoxing, 32,929 from Ningbo and 823 from CODE-test. Each 95% percentile interval uses 1,000 bootstrap draws with the probes fixed. Sampling was by patient for PTB-XL and by recording elsewhere. Paired differences use the same draws across models. A negative change from fold 10 means lower AUROC at the external site.

## Pretraining overlap

| model | PTB-XL | Chapman | Ningbo | CODE/CODE-15 | MIMIC-IV-ECG | CODE-test |
|---|---|---|---|---|---|---|
| ECG-FM | seen | seen | seen | not listed | seen | not seen |
| HuBERT-ECG | seen | seen | seen | seen | seen | not seen |
| ST-MEM | not seen | seen | seen | seen | not listed | not seen |

All three encoders used unlabelled Chapman data. ECG-FM used the Challenge 2021 release. ST-MEM used CODE-15 and both Chapman sites, without PTB-XL. HuBERT-ECG used CODE. The [HuBERT-ECG paper](https://doi.org/10.1101/2024.11.14.24317328) (July 2025 version) also lists CPSC, PTB, Georgia, Hefei and SPH. “Not listed” means exposure is unknown.

[CODE-test](https://doi.org/10.5281/zenodo.3765780) contains 827 exams from April to September 2018, one per patient. The CODE training and validation exams (Ribeiro et al., 2020, Nature Communications 11, 1760) and [CODE-15](https://doi.org/10.5281/zenodo.4916206) date from 2010–2016. Those dates rule out shared exams. Without patient identifiers, earlier exams from the same people remain possible.

## Layer selection

By default, `ecgxval.embed` uses the last layer. The sweep also tested the CNN or patch embedding and blocks 2, 4, 6, 8 and 10. ECG-FM and HuBERT-ECG use 12 post-norm layers. ST-MEM uses 12 pre-norm blocks and applies the final normalisation only at L12.

The highest eight-label mean on fold 9 selected [ECG-FM L6](results/ecgfm_layers.md), [HuBERT-ECG L4](results/hubert_layers.md) and [ST-MEM L8](results/stmem_layers.md). The CSVs store fold 9 scores in `val_auroc` on the `ptbxl_fold10` rows. Test AUROC played no part in selection. ECG-FM L8 came within 0.0002 of L6.

![8-label macro AUROC per transformer layer on PTB-XL fold 10, Shaoxing and Ningbo, one panel per model, band = 95% CI](figures/layer_sweep.png)

![Macro AUROC with 95% CI at the last layer and at the validation-chosen layer, per model and test set](figures/last_vs_chosen.png)

Eight-label macro AUROC with 95% intervals

| model | layer | PTB-XL fold 10 | Shaoxing | Ningbo |
|---|---|---|---|---|
| ECG-FM | last (L12) | 0.948 [0.938, 0.956] | 0.869 [0.863, 0.875] | 0.861 [0.858, 0.864] |
| ECG-FM | L6 | 0.972 [0.967, 0.976] | 0.945 [0.941, 0.949] | 0.943 [0.941, 0.945] |
| HuBERT-ECG | last (L12) | 0.917 [0.904, 0.929] | 0.907 [0.902, 0.913] | 0.902 [0.899, 0.904] |
| HuBERT-ECG | L4 | 0.934 [0.921, 0.946] | 0.923 [0.918, 0.929] | 0.916 [0.913, 0.919] |
| ST-MEM | last (L12) | 0.974 [0.969, 0.978] | 0.965 [0.962, 0.968] | 0.957 [0.955, 0.959] |
| ST-MEM | block 8 | 0.975 [0.971, 0.979] | 0.962 [0.959, 0.965] | 0.956 [0.954, 0.957] |

Three-label macro AUROC with 95% intervals (STach, IAVB and RBBB)

| model | layer | PTB-XL fold 10 | Shaoxing | Ningbo | CODE-test |
|---|---|---|---|---|---|
| ECG-FM | last (L12) | 0.989 [0.982, 0.993] | 0.923 [0.916, 0.931] | 0.929 [0.925, 0.933] | 0.986 [0.975, 0.994] |
| ECG-FM | L6 | 0.989 [0.985, 0.992] | 0.973 [0.969, 0.977] | 0.977 [0.974, 0.979] | 0.952 [0.935, 0.967] |
| HuBERT-ECG | last (L12) | 0.951 [0.935, 0.963] | 0.919 [0.909, 0.928] | 0.914 [0.909, 0.919] | 0.908 [0.871, 0.942] |
| HuBERT-ECG | L4 | 0.975 [0.964, 0.983] | 0.943 [0.934, 0.951] | 0.940 [0.936, 0.944] | 0.944 [0.916, 0.966] |
| ST-MEM | last (L12) | 0.992 [0.988, 0.994] | 0.981 [0.978, 0.984] | 0.983 [0.982, 0.985] | 0.980 [0.973, 0.987] |
| ST-MEM | block 8 | 0.992 [0.988, 0.994] | 0.982 [0.979, 0.985] | 0.985 [0.983, 0.986] | 0.969 [0.960, 0.977] |

At ECG-FM’s last layer, AUROC fell by 0.079 [0.068, 0.090] in Shaoxing and 0.087 [0.077, 0.096] in Ningbo relative to fold 10. At L6 the losses were 0.027 and 0.029. The paired differences from HuBERT-ECG changed from −0.039 and −0.040 at the last layer (both intervals excluded zero) to +0.022 and +0.027 at the selected layers.

On CODE-test the last layer scored higher for ECG-FM and ST-MEM. The [five-second comparison](results/padding_check.md) and the [ST-MEM length analysis](results/stmem_codetest_reversal.md) show how padding affected STach and IAVB.

## Differences between sites and models

Change from PTB-XL fold 10, using eight labels for Chapman and three for CODE-test

| model | Shaoxing | Ningbo | CODE-test |
|---|---|---|---|
| ECG-FM L6 | -0.027 [-0.033, -0.020] | -0.029 [-0.034, -0.024] | -0.037 [-0.053, -0.021] |
| HuBERT-ECG L4 | -0.011 [-0.024, 0.003] | -0.018 [-0.030, -0.005] | -0.031 [-0.060, -0.006] |
| ST-MEM block 8 | -0.013 [-0.018, -0.007] | -0.019 [-0.023, -0.015] | -0.023 [-0.032, -0.014] |

Paired differences in eight-label macro AUROC (A minus B)

| A - B | PTB-XL fold 10 | Shaoxing | Ningbo |
|---|---|---|---|
| ECG-FM - HuBERT-ECG | 0.038 [0.027, 0.051] | 0.022 [0.017, 0.028] | 0.027 [0.024, 0.029] |
| ECG-FM - ST-MEM | -0.003 [-0.006, -0.001] | -0.017 [-0.021, -0.014] | -0.013 [-0.015, -0.011] |
| HuBERT-ECG - ST-MEM | -0.041 [-0.054, -0.030] | -0.039 [-0.044, -0.034] | -0.040 [-0.042, -0.037] |

On the 3-label macro for CODE-test, ECG-FM minus HuBERT-ECG is 0.009 [-0.008, 0.028] (CI includes zero). ECG-FM minus ST-MEM is -0.016 [-0.029, -0.006] and HuBERT-ECG minus ST-MEM is -0.025 [-0.049, -0.005].

### Individual labels

![AUROC per label at the chosen layers on PTB-XL fold 10, Shaoxing, Ningbo and CODE-test, one panel per model](figures/per_label.png)

PAC showed ECG-FM’s largest drop (−0.107 in Shaoxing and −0.096 in Ningbo). For HuBERT-ECG it was IAVB (−0.071, −0.065 and −0.078 in Shaoxing, Ningbo and CODE-test respectively). ST-MEM lost 0.100 on LVH in Ningbo.

HuBERT-ECG and ST-MEM scored 0.716 and 0.953 on PAC in Shaoxing, and 0.708 and 0.966 on SA in Ningbo. HuBERT-ECG already scored 0.762 [0.669, 0.846] on PAC in fold 10. In Ningbo its PAC probe did no better than age and sex alone. ECG-FM and ST-MEM exceeded that baseline on every scored label. Baseline macro AUROC was 0.681 on fold 10, 0.659 in Shaoxing, 0.664 in Ningbo and 0.637 on CODE-test (three labels).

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

The study measures discrimination for one frozen checkpoint per model. It does not assess calibration, fine-tuning or supervised end-to-end training. Age and sex form the only baseline. Models differ in size, architecture and pretraining data, so the comparison cannot isolate the effect of prior exposure. PTB-XL results may favour encoders pretrained there, and a layer chosen on fold 9 may perform worse elsewhere. CODE-test has only 37 STach, 28 IAVB and 34 RBBB positives.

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

The archived layer tables predate the addition of CODE-test. The ECG-FM table also includes last-layer controls for the other two encoders. A fresh sweep reports each model separately and includes CODE-test.

The last command writes [compare.csv](results/compare.csv) and [compare.md](results/compare.md). Each probe also writes a Markdown report, including reports for layers omitted from this repository.

[Padding checks](ecgxval/padcheck.py) require extra embeddings for padded records and five-second windows. The [ST-MEM analysis](ecgxval/stmem_reversal.py) uses the padded embeddings. For the remaining tests, [test_embed.py](tests/test_embed.py) needs PTB-XL and the weights, and [test_labels.py](tests/test_labels.py) lists the additional Challenge 2021 headers it uses.
