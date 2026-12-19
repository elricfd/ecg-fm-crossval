# ECG model performance across hospitals

On the Shaoxing ECGs, ECG-FM scored 0.869 macro AUROC at its last layer and 0.945 at layer 6. That changed its ranking relative to HuBERT-ECG. ST-MEM scored highest at both Chapman sites under either layer selection rule.

The comparison uses frozen encoders. For each label, a logistic regression learns from PTB-XL folds 1–8. Fold 9 determines the regularisation strength and which layer to use. After refitting on folds 1–9, the probes run on fold 10 and the external datasets.

| Layer selected on fold 9 | PTB-XL fold 10 | Shaoxing | Ningbo | CODE-test |
|---|---:|---:|---:|---:|
| ECG-FM layer 6 | 0.972 | 0.945 | 0.943 | 0.952 |
| HuBERT-ECG base layer 4 | 0.934 | 0.923 | 0.916 | 0.944 |
| ST-MEM block 8 | 0.975 | 0.962 | 0.956 | 0.969 |

The first three columns average AUROC over eight labels. Only three labels meet the minimum of 20 positives on CODE-test (STach, IAVB and RBBB). For a direct comparison across all four datasets, use the [three-label results](FINDINGS.md#layer-selection).

![Macro AUROC and 95% intervals for the last layer and the layer selected on PTB-XL](figures/last_vs_chosen.png)

All three encoders saw unlabelled Chapman recordings during pretraining. CODE-test exams fall outside the pretraining dates for CODE, but patient overlap is unknown. [Findings](FINDINGS.md) covers pretraining, label discrepancies and the effect of padding short recordings. [Full results](results/compare.md) include paired differences and confidence intervals.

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

Keep the environment active. [The download script](data/download.sh) fetches PTB-XL 1.0.3 (2.6 GB), ecg-arrhythmia 1.0.0 (5.3 GB) and CODE-test (218 MB). It checks SHA-256 for ecg-arrhythmia and MD5 for CODE-test.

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
