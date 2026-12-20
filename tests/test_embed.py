"""Check preprocessing and embeddings on eight PTB-XL records using the weights listed in FINDINGS.md."""
import os, sys
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecgxval.data import RAW, build_index, load_signal
from ecgxval.embed import _DS, FIRST_TAP, LAYER_FN, MODELS, preprocess, preprocess_hubert, preprocess_stmem

z, bad = preprocess(np.zeros((12, 5000), np.float32)); assert bad and np.isfinite(z).all() and not z.any()
x = np.random.randn(12, 5000).astype(np.float32); x[3] = 5.0; x[4, 7] = np.nan
z, bad = preprocess(x); assert np.isfinite(z).all() and not z[3].any()
assert abs(z[0].std() - 1) < 1e-3 and abs(z[0].mean()) < 1e-4

z, bad = preprocess_hubert(np.zeros((12, 5000), np.float32)); assert bad and z.shape == (2, 6000) and np.isfinite(z).all()
z, bad = preprocess_hubert(x); assert z.shape == (2, 6000) and np.isfinite(z).all() and abs(z).max() < 5
assert preprocess_hubert(np.random.randn(12, 2500))[0].shape == (1, 6000)
z, bad = preprocess_stmem(np.zeros((12, 2500), np.float32)); assert bad and z.shape == (12, 2250) and not z.any()
x = np.random.randn(12, 2500).astype(np.float32); x[3] = 5.0
z, bad = preprocess_stmem(x); assert np.isfinite(z).all() and abs(z.std() - 1) < 1e-3 and abs(z.mean()) < 1e-4

if not os.path.isdir(os.path.join(RAW, "ptb-xl", "records500")):
    sys.exit("ptb-xl missing, run data/download.sh")
recs = list(build_index("ptbxl", force=True).record[:8])
cpu = {}
for name, (load, fs, prep, embed) in MODELS.items():
    zs = torch.from_numpy(np.stack([prep(load_signal(r, fs_out=fs))[0] for r in recs]))
    embs = {}
    for d in ["cpu"] + (["mps"] if torch.backends.mps.is_available() else []):
        m = load(d)
        e = embs[d] = embed(m, zs, d)
        assert e.shape == (len(recs), 768) and np.isfinite(e).all(), name
        assert np.abs(e[0] - e[1]).max() > 1e-3, f"{name}: different records give same embedding"
        assert np.array_equal(e, embed(m, zs, d)), f"{name} {d} not deterministic"
        if d == "cpu": cpu[name] = m
    if "mps" in embs:
        diff = np.abs(embs["mps"] - embs["cpu"]).max()
        print(name, "mps vs cpu max abs diff", diff, "embedding abs max", np.abs(embs["cpu"]).max())
        assert diff < 1e-2, name

# L12 must reproduce the default encoder output
for name, shape in (("ecgfm", (2, 12, 5000)), ("hubert", (2, 2, 6000)), ("stmem", (2, 12, 2250))):
    m, zz = cpu[name], torch.randn(*shape)
    e = LAYER_FN[name](m, zz, "cpu", [FIRST_TAP[name], 6, 12])
    assert e.shape == (2, 3, 768) and np.isfinite(e).all(), name
    assert np.abs(e[:, 2] - MODELS[name][3](m, zz, "cpu")).max() < 1e-5 and np.abs(e[:, 0] - e[:, 1]).max() > 1e-3, name

# duplicating one window must leave the mean embedding unchanged
for name, zz, axis in (("ecgfm", torch.randn(2, 12, 2500), 2), ("hubert", torch.randn(2, 1, 6000), 1)):
    embed = MODELS[name][3]
    assert np.abs(embed(cpu[name], zz, "cpu") - embed(cpu[name], torch.cat([zz, zz], axis), "cpu")).max() < 1e-5, name

# 7.336 s corresponds to 3668 samples at 500 Hz and 1834 at 250 Hz
for fs in (500, 250):
    z, _ = _DS(recs[:1], fs, lambda x: (x, False), 7.336)[0]
    assert z.shape[1] == 10 * fs and not z[:, 3668 * fs // 500:].any() and z[:, :3668 * fs // 500].any()
print("ok")
