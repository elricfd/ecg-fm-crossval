"""Check one or more loaders with python tests/test_data.py ptbxl chapman codetest."""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from ecgxval.data import build_index, load_signal
from ecgxval.labels import CODETEST_MAP, NAMES

for ds in sys.argv[1:] or ("ptbxl", "chapman"):
    df = build_index(ds, force=True)
    assert len(df) > (500 if ds == "codetest" else 1000), (ds, len(df))
    assert ds == "codetest" or np.nan_to_num(df[NAMES].values).any(1).mean() > 0.5, ds
    for p in df.record.sample(20, random_state=0):
        x = load_signal(p)
        assert x.shape == (12, 5000) and x.dtype == np.float32 and np.isfinite(x).all(), p
        assert np.abs(x).max() < 50, p  # mV
    print(ds, len(df), "records,", df[NAMES].sum().to_dict())
    if ds == "codetest":
        assert len(df) == 827 and df[NAMES].notna().sum().to_dict() == {n: (827 if n in CODETEST_MAP.values() else 0) for n in NAMES}
        assert set(df.n_samples) <= {2934, 3134, 4000, 4096}, df.n_samples.value_counts()
        errs = []  # some records fail every augmented lead ordering, so compare median errors
        for p in df.record.sample(20, random_state=1):  # Einthoven and Goldberger identities in standard lead order
            x = load_signal(p)
            n = -(-int(df.set_index("record").n_samples[p]) * 5 // 4)
            assert not x[:, min(n, 5000):].any(), p  # padding belongs only at end after resampling
            x = x[:, :min(n, 5000)]
            errs.append([np.abs(got - want).mean() / np.abs(want).mean() for got, want in
                         ((x[2], x[1] - x[0]), (x[3], -(x[0] + x[1]) / 2), (x[4], (x[0] - x[2]) / 2), (x[5], (x[1] + x[2]) / 2))])
        assert (np.median(errs, 0) < 0.1).all(), np.median(errs, 0)  # median errors around 0.01–0.04 in standard order and above 1 with raw augmented leads

x = load_signal(df.record.iloc[0], fs_out=250, seconds=5)
assert x.shape == (12, 1250)
# Einthoven identity in standard lead order
x = load_signal(df.record.iloc[0])
assert np.abs(x[2] - (x[1] - x[0])).max() < 0.05 * np.abs(x[:3]).max() + 0.01
print("ok")
