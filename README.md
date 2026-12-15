# ecg-fm-crossval

Independent cross-dataset external validation of open ECG foundation models. Each model is frozen, embeddings are extracted, and linear probes are fit on shared SNOMED-coded labels (10 rhythm and conduction labels, see `ecgxval/labels.py`). Probes are trained on one database and tested on others, to produce a reproducible table of out-of-distribution performance drop.

Status: work in progress: milestone 1 (PTB-XL -> Chapman, one model).

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

ECG-FM weights (1.1 GB, MIT licence):

    mkdir -p scratch_models/ckpt/ecg-fm
    curl -L -o scratch_models/ckpt/ecg-fm/mimic_iv_ecg_physionet_pretrained.pt \
      https://huggingface.co/wanglab/ecg-fm/resolve/main/mimic_iv_ecg_physionet_pretrained.pt

## Data

Datasets come from PhysioNet's open S3 mirror and are not redistributed here. `data/download.sh` fetches PTB-XL 1.0.3 (2.6 GB) and ecg-arrhythmia 1.0.0, the Chapman-Shaoxing/Ningbo set (5.3 GB, checksum-verified).

## Run

    .venv/bin/python tests/test_data.py          # loaders and label counts
    .venv/bin/python -m ecgxval.embed ptbxl chapman
    .venv/bin/python -m ecgxval.probe ecgfm

`tests/test_labels.py` checks the label table against PhysioNet Challenge 2021 headers for PTB-XL and needs a partial copy of that data, see its docstring.

## Results

`results/ecgfm_ptbxl_to_chapman.md` (PTB-XL fold 10, Chapman-Shaoxing and Chapman-Ningbo test sets).

## Known overlaps

ECG-FM was pretrained (without labels) on PhysioNet Challenge 2021 data, which includes PTB-XL and Chapman recordings, so neither test set is unseen data for that model.
