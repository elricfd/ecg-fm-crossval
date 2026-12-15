# ecg-fm-crossval

Findings summary: [FINDINGS.md](FINDINGS.md)

Independent cross-dataset external validation of open ECG foundation models. Each model is frozen, embeddings are extracted, and linear probes are fit on shared SNOMED-coded labels (10 rhythm and conduction labels, see `ecgxval/labels.py`). Probes are trained on PTB-XL and tested on others, to produce a reproducible table of out-of-distribution performance drop.

Status: work in progress: milestone 1 (PTB-XL -> Chapman and CODE-test, three models).

## Setup

    python3 -m venv .venv
    .venv/bin/pip install -r requirements.txt

ECG-FM weights (1.1 GB, MIT licence):

    mkdir -p scratch_models/ckpt/ecg-fm
    curl -L -o scratch_models/ckpt/ecg-fm/mimic_iv_ecg_physionet_pretrained.pt \
      https://huggingface.co/wanglab/ecg-fm/resolve/main/mimic_iv_ecg_physionet_pretrained.pt

HuBERT-ECG base weights (CC BY-NC 4.0, non-commercial use only; the repo ships a `hubert_ecg.py` that `trust_remote_code` executes, read it first):

    .venv/bin/hf download Edoardo-Coppola/hubert-ecg-base --local-dir scratch_models/ckpt/hubert-ecg-base

ST-MEM encoder weights (no open licence; the authors host them on Google Drive and they are not redistributed here). The model code is the authors' repo (`models/` is imported from `scratch_models/stmem_src`), also under VUNO's licence:

    git clone https://github.com/bakqui/ST-MEM scratch_models/stmem_src
    mkdir -p scratch_models/ckpt/st-mem
    # download the "Encoder" checkpoint from the link in the ST-MEM README (Google Drive) and save it as
    # scratch_models/ckpt/st-mem/st_mem_encoder.pth

## Data

Datasets come from PhysioNet's open S3 mirror and are not redistributed here. `data/download.sh` fetches PTB-XL 1.0.3 (2.6 GB) and ecg-arrhythmia 1.0.0, the Chapman-Shaoxing/Ningbo set (5.3 GB, checksum-verified). It also fetches CODE-test (Ribeiro et al. 2020, Zenodo 3765780, CC BY 4.0, 218 MB, md5-verified): 827 tracings, 400 Hz, zero-padded to 4096 samples, annotated by cardiologists for 1dAVb, RBBB, LBBB, SB, AF, ST. It is the one labelled test set the three models did not see in pretraining (exams from April-September 2018; CODE and CODE-15 are 2010-2016; patient-level overlap is not documented). It maps to 5 of our labels (AF_AFL, SB, STach, IAVB, RBBB; the rest are NaN, not negative), and only STach, IAVB and RBBB reach 20 positives. The hdf5 stores leads as I II III aVL aVF aVR (the readme inside the zip is right, Zenodo's page and the GitHub readme are wrong); `load_signal` reorders them, strips the padding, and zero-pads at the end to 10 s like the other sets. Needs `h5py`.

## Run

    .venv/bin/python tests/test_data.py          # loaders and label counts (ptbxl chapman; add codetest)
    .venv/bin/python -m ecgxval.embed ptbxl chapman                  # ECG-FM
    .venv/bin/python -m ecgxval.embed --model hubert ptbxl chapman   # HuBERT-ECG base
    .venv/bin/python -m ecgxval.embed --model stmem ptbxl chapman    # ST-MEM
    .venv/bin/python -m ecgxval.probe ecgfm      # also hubert, stmem
    .venv/bin/python -m ecgxval.probe --compare ecgfm hubert stmem

`tests/test_labels.py` checks the label table against PhysioNet Challenge 2021 headers for PTB-XL and needs a partial copy of that data, see its docstring.

## Results

Per model (PTB-XL fold 10, Chapman-Shaoxing, Chapman-Ningbo and CODE-test test sets): `results/ecgfm_ptbxl_to_chapman.md`, `results/hubert_ptbxl_to_chapman.md`, `results/stmem_ptbxl_to_chapman.md` (each with a `.csv`). Side-by-side comparison with paired bootstrap model differences and a pretraining-overlap table: `results/compare.md`, `results/compare.csv`. Two macros: the 8-label macro for PTB-XL/Chapman, and a 3-label macro (STach, IAVB, RBBB) over all four sets, since those are the labels CODE-test scores.

## Layer choice

`results/compare.md` uses each model at the transformer layer with the highest mean fold-9 validation AUROC over the 8 shared labels (no test data): ECG-FM layer 6 (`ecgfm-L6`), HuBERT-ECG layer 4 (`hubert-L4`), ST-MEM block 8 (`stmem-L8`). Last-layer numbers are kept as a reference section there. All taps and the validation values: `results/ecgfm_layers.md`, `results/hubert_layers.md`, `results/stmem_layers.md`. Extract taps with `python -m ecgxval.embed --model hubert --layers cnn,2,4,6,8,10,12 ptbxl chapman` (stmem: `patch` instead of `cnn`), then `python -m ecgxval.probe hubert-L4`, `--layers hubert`, `--compare-chosen`.

## Known overlaps

All pretraining was without labels. ECG-FM saw PTB-XL and Chapman/Ningbo (via PhysioNet Challenge 2021 data) and MIMIC-IV-ECG. HuBERT-ECG (medRxiv 2024.11.14.24317328, v July 2025) saw PTB-XL, Chapman, Ningbo, CODE, CPSC, PTB, Georgia, Hefei, SPH and MIMIC-IV-ECG. ST-MEM saw Chapman, Ningbo and CODE-15 and not PTB-XL. CODE-test (2018 exams) is in none of these sources; see `results/compare.md` for the overlap table and what is not verifiable at patient level.
