# ecg-fm-crossval

Independent cross-dataset external validation of open ECG foundation models. Each model is frozen, embeddings are extracted, and linear probes are fit on shared SNOMED-coded labels (PhysioNet Challenge 2021 mapping). Probes are trained on one database and tested on others, to produce a reproducible table of out-of-distribution performance drop.

Status: work in progress: milestone 1 (PTB-XL -> Chapman, one model).

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

## Data

Datasets come from PhysioNet and are not redistributed here.
