import os, sys, time
import numpy as np, torch
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from ecgxval.data import RAW, build_index, load_signal
from ecgxval.embed import load_ecgfm, preprocess, embed_batch

# preprocessing guard: zeros / nan / constant lead must stay finite
z, bad = preprocess(np.zeros((12, 5000), np.float32)); assert bad and np.isfinite(z).all() and not z.any()
x = np.random.randn(12, 5000).astype(np.float32); x[3] = 5.0; x[4, 7] = np.nan
z, bad = preprocess(x); assert np.isfinite(z).all() and not z[3].any()
assert abs(z[0].std() - 1) < 1e-3 and abs(z[0].mean()) < 1e-4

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
print("ok")
