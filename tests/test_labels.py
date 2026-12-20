"""Compare PTB-XL SCP labels with Challenge 2021 SNOMED headers.

Run data/download.sh for PTB-XL. Supply headers matching more than 500
records under data/raw/challenge-partial/ptb-xl/*/*.hea separately.
"""
import glob, os, sys
import pandas as pd
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecgxval.labels import NAMES, ptbxl_targets, snomed_targets

RAW = os.path.join(os.path.dirname(__file__), "..", "data", "raw")
db = pd.read_csv(os.path.join(RAW, "ptb-xl", "ptbxl_database.csv"), index_col="ecg_id")
heas = sorted(glob.glob(os.path.join(RAW, "challenge-partial", "ptb-xl", "*", "*.hea")))
ids, dx = [], []
for h in heas:
    eid = int(h[-9:-4])
    if eid in db.index:  # Challenge used PTB-XL 1.0.1, later releases dropped some IDs
        ids.append(eid)
        dx.append([c.strip() for l in open(h) if l.startswith("# Dx") for c in l.split(":", 1)[1].split(",")])
# Challenge PVC code 164884008 corresponds to Chapman 17338001
dx = [c + ["17338001"] if "164884008" in c else c for c in dx]
# count SVPB as PAC only to measure disagreement from SVARR
dx = [c + ["284470004"] if "63593006" in c else c for c in dx]
DEVIATIONS = {"SR", "PAC"}
a, b = ptbxl_targets(db.loc[ids, "scp_codes"]), snomed_targets(dx)
assert len(ids) > 500, len(ids)
for i, n in enumerate(NAMES):
    print(f"{n:6} scp {a[:, i].sum():5}  challenge {b[:, i].sum():5}  disagree {(a[:, i] != b[:, i]).sum()}")
keep = [i for i, n in enumerate(NAMES) if n not in DEVIATIONS]
assert (a[:, keep] == b[:, keep]).all(), "mapping differs from challenge labels"
print(f"ok, {len(ids)} records match")
