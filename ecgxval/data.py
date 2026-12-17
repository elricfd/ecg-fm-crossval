"""index + loader for ptb-xl 1.0.3, chapman-shaoxing/ningbo (physionet ecg-arrhythmia 1.0.0) and code-test (zenodo 3765780)."""
import glob, hashlib, os
import numpy as np, pandas as pd, wfdb
from .labels import NAMES, codetest_targets, ptbxl_targets, snomed_targets
from scipy.signal import resample_poly

ROOT = os.path.join(os.path.dirname(__file__), "..", "data")
RAW = os.path.join(ROOT, "raw")
LEADS = ["I", "II", "III", "aVR", "aVL", "aVF", "V1", "V2", "V3", "V4", "V5", "V6"]
_LOWER = {l.lower(): i for i, l in enumerate(LEADS)}


def _parse_header(path):
    lines = open(path).read().splitlines()
    head = lines[0].split()
    if len(head) not in (4, 6) or head[0] != os.path.basename(path)[:-4] or not head[3].isdigit():
        return None  # malformed record line, e.g. chapman JS01052, JS23074; 6 = with base date and time
    name, nsig, fs, n = head[:4]
    leads = [l.split()[-1] for l in lines[1:1 + int(nsig)]]
    meta = {l[1:].split(":", 1)[0].strip(): l.split(":", 1)[1].strip() for l in lines if l.startswith("#") and ":" in l}
    age = pd.to_numeric(meta.get("Age"), errors="coerce")
    sex = {"female": "F", "male": "M"}.get(meta.get("Sex", "").lower(), None)
    codes = [c for c in meta.get("Dx", "").split(",") if c.strip()]
    return dict(record=path[:-4], age=age, sex=sex, fs=int(fs), n_samples=int(n), n_leads=int(nsig),
                leads=",".join(leads), snomed=[c.strip() for c in codes])


def build_index(dataset, force=False):
    """one row per record plus one 0/1 column per shared label; cached at data/index_{dataset}.pkl"""
    cache = os.path.join(ROOT, f"index_{dataset}.pkl")
    if os.path.exists(cache) and not force:
        return pd.read_pickle(cache)
    if dataset == "ptbxl":
        base = os.path.join(RAW, "ptb-xl")
        db = pd.read_csv(os.path.join(base, "ptbxl_database.csv"))
        df = pd.DataFrame(dict(record=[os.path.abspath(os.path.join(base, f)) for f in db.filename_hr],
                               ecg_id=db.ecg_id, patient_id=db.patient_id.astype(int), strat_fold=db.strat_fold,
                               age=db.age.where(db.age < 300),  # 300 = anonymised age over 89
                               sex=db.sex.map({0: "M", 1: "F"}),
                               scp_codes=db.scp_codes))
        y = ptbxl_targets(db.scp_codes)
    elif dataset == "chapman":
        heas = sorted(glob.glob(os.path.join(RAW, "ecg-arrhythmia", "WFDBRecords", "*", "*", "*.hea")))
        rows = [_parse_header(h) for h in heas]
        print(f"chapman: skipped {rows.count(None)} malformed headers")
        df = pd.DataFrame([r for r in rows if r])
        df["record"] = df["record"].map(os.path.abspath)
        df["site"] = np.where(df.record.str[-5:].astype(int) <= 10646, "shaoxing", "ningbo")  # ningbo = records after JS10646
        df["sha256"] = [hashlib.sha256(open(r + ".mat", "rb").read()).hexdigest() for r in df.record]
        y = snomed_targets(df.snomed)
    elif dataset == "codetest":
        import h5py
        base = os.path.abspath(os.path.join(RAW, "code-test", "data"))
        h5 = os.path.join(base, "ecg_tracings.hdf5")
        att, gold = pd.read_csv(os.path.join(base, "attributes.csv")), pd.read_csv(os.path.join(base, "annotations", "gold_standard.csv"))
        assert len(att) == len(gold) == 827
        with h5py.File(h5) as f:
            nz = np.asarray(f["tracings"]).any(2)  # (n, 4096) any lead nonzero
        first, last = nz.argmax(1), nz.shape[1] - nz[:, ::-1].argmax(1)
        df = pd.DataFrame(dict(record=[f"{h5}#{i}" for i in range(len(att))], age=att.age.astype(float), sex=att.sex,
                               n_samples=last - first, fs=400))  # n_samples = extent after stripping the zero padding
        y = codetest_targets(gold)
    else:
        raise ValueError(dataset)
    df.insert(0, "dataset", dataset)
    df[NAMES] = y
    df.to_pickle(cache)
    return df


def test_rows(df):
    """rows of the padding check: ptb-xl fold 10, chapman shaoxing"""
    return (df.strat_fold == 10).values if "strat_fold" in df else (df.site == "shaoxing").values


def _read_codetest(path):
    """'file.hdf5#i' -> ((12, n) mV at 400 Hz, standard lead order, zero padding stripped). the file stores I II III aVL aVF aVR
    (the readme inside data.zip says so; zenodo's description and the github readme list aVR aVL aVF, checked wrong by Einthoven/Goldberger
    relations in tests/test_data.py). units: raw values are about 2x PTB-XL's mV, so taken as mV; the documented '1e-4 V' would give
    lead II peaks of 0.17 mV. none of the three models depends on scale (per-lead or global z-score / min-max)."""
    import h5py
    f, i = path.rsplit("#", 1)
    with h5py.File(f) as h:
        x = h["tracings"][int(i)].T.astype(np.float64)
    x = x[[0, 1, 2, 5, 3, 4, 6, 7, 8, 9, 10, 11]]
    nz = np.flatnonzero(x.any(0))
    return x[:, nz[0]:nz[-1] + 1], 400


def load_signal(path, fs_out=500, seconds=10):
    """-> float32 (12, fs_out*seconds), standard lead order, mV. shorter records are zero-padded at the end, longer ones cut"""
    if "#" in path:
        out, fs = _read_codetest(path)
    else:
        r = wfdb.rdrecord(path[:-4] if path.endswith((".hea", ".mat")) else path)
        x = np.nan_to_num(r.p_signal.T.astype(np.float64))  # 97 chapman records have short nan gaps
        idx = [_LOWER[n.lower()] for n in r.sig_name]  # KeyError on unknown lead name
        out = np.empty_like(x)
        out[idx] = x
        out *= {"uv": 1e-3, "mv": 1.0, "v": 1e3}[(r.units[0] or "mv").lower()]
        fs = int(r.fs)
    if fs != fs_out:
        from math import gcd
        g = gcd(fs, fs_out)
        out = resample_poly(out, fs_out // g, fs // g, axis=1)
    n = fs_out * seconds
    out = out[:, :n]
    if out.shape[1] < n:
        out = np.pad(out, ((0, 0), (0, n - out.shape[1])))
    return out.astype(np.float32)
