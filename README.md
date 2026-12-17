# ecg-fm-crossval

External validation of three open ECG foundation models (ECG-FM, HuBERT-ECG base, ST-MEM). Each encoder is frozen, a linear probe per label is trained on PTB-XL, and the probes are tested on PTB-XL fold 10, Chapman-Shaoxing, Chapman-Ningbo and CODE-test. Work in progress, milestone 1.

Macro AUROC at the validation-chosen layer (8 labels; CODE-test scores 3):

| model | PTB-XL fold 10 | Shaoxing | Ningbo | CODE-test (3 labels) |
|---|---|---|---|---|
| ECG-FM L6 | 0.972 | 0.945 | 0.943 | 0.952 |
| HuBERT-ECG L4 | 0.934 | 0.923 | 0.916 | 0.944 |
| ST-MEM block 8 | 0.975 | 0.962 | 0.956 | 0.969 |

ECG-FM at its default last layer scores 0.869 on Shaoxing, so layer choice changes the ranking:

![Macro AUROC with 95% CI at the last layer and at the validation-chosen layer, per model and test set](figures/last_vs_chosen.png)

Method, confidence intervals, pretraining overlap, dataset errata and limitations: [FINDINGS.md](FINDINGS.md). Full tables: `results/compare.md`.

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt
    sh data/download.sh

`data/download.sh` fetches PTB-XL 1.0.3 (2.6 GB) and ecg-arrhythmia 1.0.0 (Chapman-Shaoxing/Ningbo, 5.3 GB) from PhysioNet's S3 mirror and CODE-test (Zenodo 3765780, 218 MB), checksum-verified. No data or weights are redistributed here.

Weights go under `scratch_models/`:

- ECG-FM (1.1 GB, MIT): `curl -L --create-dirs -o scratch_models/ckpt/ecg-fm/mimic_iv_ecg_physionet_pretrained.pt https://huggingface.co/wanglab/ecg-fm/resolve/main/mimic_iv_ecg_physionet_pretrained.pt`
- HuBERT-ECG base (CC BY-NC 4.0): `.venv/bin/hf download Edoardo-Coppola/hubert-ecg-base --local-dir scratch_models/ckpt/hubert-ecg-base`. Loading runs the repo's `hubert_ecg.py` through `trust_remote_code`, so read it first.
- ST-MEM (no open licence, VUNO): `git clone https://github.com/bakqui/ST-MEM scratch_models/stmem_src`, then save the "Encoder" checkpoint linked in its README (Google Drive) as `scratch_models/ckpt/st-mem/st_mem_encoder.pth`.

## Run

    .venv/bin/python tests/test_data.py ptbxl chapman codetest      # loaders, label counts
    .venv/bin/python -m ecgxval.embed --model ecgfm ptbxl chapman codetest   # also hubert, stmem
    .venv/bin/python -m ecgxval.probe ecgfm                          # results/ecgfm_ptbxl_to_chapman.{md,csv}
    .venv/bin/python -m ecgxval.probe --compare ecgfm hubert stmem   # last layers side by side

Layer sweep and the chosen-layer comparison in `results/compare.md`:

    .venv/bin/python -m ecgxval.embed --model hubert --layers cnn,2,4,6,8,10,12 ptbxl chapman codetest   # stmem: patch instead of cnn
    .venv/bin/python -m ecgxval.probe hubert-L4      # once per tap
    .venv/bin/python -m ecgxval.probe --layers hubert
    .venv/bin/python -m ecgxval.probe --compare-chosen

Figures (`figures/*.png`, drawn from the committed CSVs, no data or weights needed): `.venv/bin/python -m ecgxval.figures`.

Padding checks (`results/padding_check.md`, `results/stmem_codetest_reversal.md`): `ecgxval/padcheck.py` and `ecgxval/stmem_reversal.py`, inputs listed in their docstrings.

Tests: `tests/test_probe.py` needs no data, `tests/test_embed.py` needs PTB-XL and the weights, `tests/test_labels.py` needs a partial copy of the PhysioNet Challenge 2021 PTB-XL headers (see its docstring).
