import os, sys, time
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecgxval.data import RAW, build_index, load_signal
from ecgxval.embed import LAYER_FN, load_ecgfm, preprocess, embed_batch, MODELS, preprocess_hubert, preprocess_stmem

# preprocessing guard: zeros / nan / constant lead must stay finite
z, bad = preprocess(np.zeros((12, 5000), np.float32)); assert bad and np.isfinite(z).all() and not z.any()
x = np.random.randn(12, 5000).astype(np.float32); x[3] = 5.0; x[4, 7] = np.nan
z, bad = preprocess(x); assert np.isfinite(z).all() and not z[3].any()
assert abs(z[0].std() - 1) < 1e-3 and abs(z[0].mean()) < 1e-4

# hubert / stmem preprocessing guards: shapes, finite on zeros / nan / constant leads, stmem joint z-score
z, bad = preprocess_hubert(np.zeros((12, 5000), np.float32)); assert bad and z.shape == (2, 6000) and np.isfinite(z).all()
x = np.random.randn(12, 5000).astype(np.float32); x[3] = 5.0; x[4, 7] = np.nan
z, bad = preprocess_hubert(x); assert z.shape == (2, 6000) and np.isfinite(z).all() and abs(z).max() < 5
z, bad = preprocess_stmem(np.zeros((12, 2500), np.float32)); assert bad and z.shape == (12, 2250) and not z.any()
x = np.random.randn(12, 2500).astype(np.float32); x[3] = 5.0
z, bad = preprocess_stmem(x); assert np.isfinite(z).all() and abs(z.std() - 1) < 1e-3 and abs(z.mean()) < 1e-4

base = os.path.join(RAW, "ptb-xl")
for _ in range(20):
    if os.path.exists(os.path.join(base, "ptbxl_database.csv")) and os.path.isdir(os.path.join(base, "records500")): break
    time.sleep(60)
else:
    sys.exit("ptb-xl not ready after 20 min")
recs = list(build_index("ptbxl", force=True).record[:8])
zs = torch.from_numpy(np.stack([preprocess(load_signal(r))[0] for r in recs]))
embs = {}
for d in ["cpu"] + (["mps"] if torch.backends.mps.is_available() else []):
    m = load_ecgfm(d)
    embs[d] = embed_batch(m, zs, d)
    again = embed_batch(m, zs, d)
    e = embs[d]
    assert e.shape == (len(recs), 768) and np.isfinite(e).all()
    assert np.abs(e[0] - e[1]).max() > 1e-3, "different records give same embedding"
    assert np.array_equal(e, again), f"{d} not deterministic"
if "mps" in embs:
    diff = np.abs(embs["mps"] - embs["cpu"]).max()
    print("mps vs cpu max abs diff", diff, "embedding abs max", np.abs(embs["cpu"]).max())
    assert diff < 1e-2

for name in ("hubert", "stmem"):
    load, fs, prep, embed = MODELS[name]
    zs = torch.from_numpy(np.stack([prep(load_signal(r, fs_out=fs))[0] for r in recs]))
    embs = {}
    for d in ["cpu"] + (["mps"] if torch.backends.mps.is_available() else []):
        m = load(d)
        e = embs[d] = embed(m, zs, d)
        assert e.shape == (len(recs), 768) and np.isfinite(e).all(), name
        assert np.abs(e[0] - e[1]).max() > 1e-3, f"{name}: different records give same embedding"
        assert np.array_equal(e, embed(m, zs, d)), f"{name} {d} not deterministic"
    if "mps" in embs:
        diff = np.abs(embs["mps"] - embs["cpu"]).max()
        print(name, "mps vs cpu max abs diff", diff, "embedding abs max", np.abs(embs["cpu"]).max())
        assert diff < 1e-2, name
# layer option: L12 == last-layer path, taps have the right shape and differ (random input, no data needed)
from ecgxval.embed import embed_layers
for d in ["cpu"]:
    m = load_ecgfm(d); zz = torch.randn(2, 12, 5000)
    e = embed_layers(m, zz, d, ["cnn", 6, 12])
    assert e.shape == (2, 3, 768) and np.isfinite(e).all()
    assert np.abs(e[:, 2] - embed_batch(m, zz, d)).max() < 1e-5 and np.abs(e[:, 0] - e[:, 1]).max() > 1e-3
for name, first, shape in (("hubert", "cnn", (2, 2, 6000)), ("stmem", "patch", (2, 12, 2250))):
    m = MODELS[name][0]("cpu"); zz = torch.randn(*shape)
    e = LAYER_FN[name](m, zz, "cpu", [first, 6, 12])
    assert e.shape == (2, 3, 768) and np.isfinite(e).all(), name
    assert np.abs(e[:, 2] - MODELS[name][3](m, zz, "cpu")).max() < 1e-5 and np.abs(e[:, 0] - e[:, 1]).max() > 1e-3, name
# first-window-only: a (B, 12, 2500) input equals the first half of a record with a copy as second half
from ecgxval.embed import embed_hubert
zz = torch.randn(2, 12, 2500); m = load_ecgfm("cpu")
assert np.abs(embed_batch(m, zz, "cpu") - embed_batch(m, torch.cat([zz, zz], 2), "cpu")).max() < 1e-5
m = MODELS["hubert"][0]("cpu"); zz = torch.randn(2, 1, 6000)
assert np.abs(embed_hubert(m, zz, "cpu") - embed_hubert(m, torch.cat([zz, zz], 1), "cpu")).max() < 1e-5
assert preprocess_hubert(np.random.randn(12, 2500))[0].shape == (1, 6000)
# padding option zeroes everything after pad_after (500 Hz samples 3668 on, 250 Hz 1834 on)
from ecgxval.embed import _DS
for fs in (500, 250):
    z, _ = _DS(recs[:1], fs, lambda x: (x, False), 7.336)[0]
    assert z.shape[1] == 10 * fs and not z[:, 3668 * fs // 500:].any() and z[:, :3668 * fs // 500].any()
print("ok")
