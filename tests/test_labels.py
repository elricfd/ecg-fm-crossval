"""checks LABELS' ptb-xl side against challenge 2021 snomed headers for the same records.
needs data/raw/challenge-partial/ptb-xl (any subset of the challenge ptb-xl headers) and ptb-xl from data/download.sh.
run: .venv/bin/python tests/test_labels.py"""
import glob, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecgxval.labels import NAMES, ptbxl_targets, snomed_targets

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
db = pd.read_csv(os.path.join(RAW, "ptb-xl", "ptbxl_database.csv"), index_col="ecg_id")
heas = sorted(glob.glob(os.path.join(RAW, "challenge-partial", "ptb-xl", "*", "*.hea")))
ids, dx = [], []
for h in heas:
    eid = int(h[-9:-4])
    if eid in db.index:  # challenge used ptb-xl 1.0.1, a few ids were dropped later
        ids.append(eid)
        dx.append([c.strip() for l in open(h) if l.startswith("# Dx") for c in l.split(":", 1)[1].split(",")])
# challenge labels ptb-xl pvc as 164884008 (ventricular ectopics), chapman uses 17338001
dx = [c + ["17338001"] if "164884008" in c else c for c in dx]
# challenge svpb (63593006) counted as pac here only to report the svarr deviation
dx = [c + ["284470004"] if "63593006" in c else c for c in dx]
DEVIATIONS = {"SR", "PAC"}  # see ecgxval/labels.py docstring
a, b = ptbxl_targets(db.loc[ids, "scp_codes"]), snomed_targets(dx)
assert len(ids) > 500, len(ids)
for i, n in enumerate(NAMES):
    print(f"{n:6} scp {a[:, i].sum():5}  challenge {b[:, i].sum():5}  disagree {(a[:, i] != b[:, i]).sum()}")
keep = [i for i, n in enumerate(NAMES) if n not in DEVIATIONS]
assert (a[:, keep] == b[:, keep]).all(), "mapping differs from challenge labels"
print(f"ok, {len(ids)} records match")
