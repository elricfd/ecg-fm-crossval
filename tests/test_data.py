"""run: .venv/bin/python tests/test_data.py [ptbxl|chapman]"""
import os, sys
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import numpy as np
from ecgxval.data import build_index, load_signal
from ecgxval.labels import NAMES

for ds in sys.argv[1:] or ("ptbxl", "chapman"):
    df = build_index(ds, force=True)
    assert len(df) > 1000, (ds, len(df))
    assert df[NAMES].values.any(1).mean() > 0.5, ds  # most records carry a shared label
    for p in df.record.sample(20, random_state=0):
        x = load_signal(p)
        assert x.shape == (12, 5000) and x.dtype == np.float32 and np.isfinite(x).all(), p
        assert np.abs(x).max() < 50, p  # mV
    print(ds, len(df), "records,", df[NAMES].sum().to_dict())

x = load_signal(df.record.iloc[0], fs_out=250, seconds=5)
assert x.shape == (12, 1250)
# einthoven: III = II - I on any real recording
x = load_signal(df.record.iloc[0])
assert np.abs(x[2] - (x[1] - x[0])).max() < 0.05 * np.abs(x[:3]).max() + 0.01
print("ok")
