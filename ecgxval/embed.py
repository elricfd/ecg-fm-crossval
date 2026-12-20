"""Save 768 features per ECG to data/emb/{model}_{dataset}.npy in build_index order.

ECG-FM and HuBERT-ECG base average frames within each five-second window,
then average the windows. HuBERT uses last_hidden_state without an attention
mask, following the two crops in evaluate.py. ST-MEM ViT-B/75 uses the
middle nine-second crop and pools lead and patch tokens in forward_encoding.
"""
import argparse, os, sys, time
import numpy as np, torch
from einops import rearrange
from scipy.signal import butter, decimate, firwin, filtfilt, sosfiltfilt
from .data import ROOT, build_index, load_signal, test_rows

CK = os.path.join(os.path.dirname(__file__), "..", "scratch_models")
CKPT = os.path.join(CK, "ckpt", "ecg-fm", "mimic_iv_ecg_physionet_pretrained.pt")
HUBERT_DIR = os.path.join(CK, "ckpt", "hubert-ecg-base")
STMEM_SRC = os.path.join(CK, "stmem_src")
STMEM_CKPT = os.path.join(CK, "ckpt", "st-mem", "st_mem_encoder.pth")


LAYERS = ["cnn", 2, 4, 6, 8, 10, 12]


def load_ecgfm(device="cpu"):
    from omegaconf import OmegaConf
    from fairseq_signals.models.wav2vec2.wav2vec2_cmsc import Wav2Vec2CMSCModel, Wav2Vec2CMSCConfig
    from fairseq_signals.utils.checkpoint_utils import load_checkpoint_to_cpu
    ck = load_checkpoint_to_cpu(CKPT)
    cfg = OmegaConf.merge(OmegaConf.structured(Wav2Vec2CMSCConfig),
                          OmegaConf.create({k: v for k, v in ck["cfg"]["model"].items() if k != "data"}))
    model = Wav2Vec2CMSCModel.build_model(cfg, task=None)
    model.load_state_dict(ck["model"], strict=True)
    return model.to(device).eval()


def preprocess(x):
    """Standardise each lead of a (12, T) mV recording before splitting it into windows.

    ECG-FM infer_quickstart.ipynb zeros constant leads and divides centred
    values by std + 1e-8 (ecg-transform 0.1.3, ecg_transform/t/scale.py).
    Return float32 samples and a flag indicating all zeros after replacing
    nonfinite values. The dataset separately flags nonfinite input.
    """
    x = np.nan_to_num(x.astype(np.float64), nan=0.0, posinf=0.0, neginf=0.0)
    bad = not np.any(x)
    const = np.ptp(x, axis=1) == 0
    x[const] = 0.0
    z = (x - x.mean(1, keepdims=True)) / (x.std(1, keepdims=True) + 1e-8)
    return z.astype(np.float32), bad


def load_hubert(device="cpu"):
    from transformers import AutoModel
    model, info = AutoModel.from_pretrained(HUBERT_DIR, trust_remote_code=True, output_loading_info=True)
    assert not info["missing_keys"] and not info["unexpected_keys"] and not info["mismatched_keys"], info
    return model.to(device).eval()


_HUBERT_FIR = firwin(151, [0.05, 47], pass_zero=False, fs=500)  # BioSPPy order 0.3 × 500 gives 151 taps


def preprocess_hubert(x):
    """Convert 12 leads at 500 Hz to one or two float32 windows of 6000 samples.

    Follow ecg_preprocessing and dataset.py in github.com/Edoar-do/HuBERT-ECG.
    Filter the full input at 0.05–47 Hz and scale each lead to [−1, 1] before
    splitting. Flatten each 2500-sample window in standard lead order before
    decimating by five. The second return value flags nonfinite or all-zero input.
    """
    bad = (not np.isfinite(x).all()) or (not np.any(x))
    x = np.nan_to_num(x.astype(np.float64))
    x = filtfilt(_HUBERT_FIR, [1.0], x, axis=1)
    mn, mx = x.min(1, keepdims=True), x.max(1, keepdims=True)
    x = 2 * (x - mn) / (mx - mn + 1e-8) - 1
    halves = [decimate(x[:, i:i + 2500].reshape(-1), 5) for i in range(0, x.shape[1], 2500)]
    return np.stack(halves).astype(np.float32), bad


@torch.no_grad()
def embed_hubert(model, z, device):
    """Pool (batch, windows, 6000) inputs into one 768-vector per recording."""
    B, nw = z.shape[:2]
    h = model(z.reshape(B * nw, -1).to(device)).last_hidden_state.mean(1)
    return h.reshape(B, nw, -1).mean(1).float().cpu().numpy()


def load_stmem(device="cpu"):
    if STMEM_SRC not in sys.path: sys.path.insert(0, STMEM_SRC)
    from models.encoder.st_mem_vit import st_mem_vit_base
    enc = st_mem_vit_base(num_leads=12, seq_len=2250, patch_size=75)
    r = enc.load_state_dict(torch.load(STMEM_CKPT, map_location="cpu", weights_only=True)["model"], strict=True)
    assert not r.missing_keys and not r.unexpected_keys, r
    return enc.to(device).eval()


_ST_HP = butter(5, 0.67, btype="highpass", fs=250, output="sos")
_ST_LP = butter(5, 40, btype="lowpass", fs=250, output="sos")


def preprocess_stmem(x):
    """Return a float32 (12, 2250) crop and a flag for nonfinite or all-zero input.

    Use offset 125 of the three evaluation offsets (0, 125, 250) at 250 Hz.
    Apply fifth-order zero-phase Butterworth filters at 0.67 and 40 Hz, then
    standardise all leads together. See configs/downstream/st_mem.yaml and
    util/transforms.py in github.com/bakqui/ST-MEM. Here load_signal uses
    polyphase resampling from 500 Hz instead of FFT resampling.
    """
    bad = (not np.isfinite(x).all()) or (not np.any(x))
    x = np.nan_to_num(x.astype(np.float64))[:, 125:125 + 2250]
    x = sosfiltfilt(_ST_LP, sosfiltfilt(_ST_HP, x))
    sd = x.std()
    z = (x - x.mean()) / sd if sd != 0 else np.zeros_like(x)
    return z.astype(np.float32), bad


@torch.no_grad()
def embed_stmem(model, z, device):
    """Encode (batch, 12, 2250) crops as 768 features per recording."""
    return model.forward_encoding(z.to(device)).float().cpu().numpy()


class _DS(torch.utils.data.Dataset):
    def __init__(self, paths, fs=500, prep=preprocess, pad_after=None, seconds=10):
        self.paths, self.fs, self.prep, self.pad_after, self.seconds = paths, fs, prep, pad_after, seconds
    def __len__(self): return len(self.paths)
    def __getitem__(self, i):
        raw = load_signal(self.paths[i], fs_out=self.fs, seconds=self.seconds)
        if self.pad_after: raw[:, round(self.pad_after * self.fs):] = 0  # simulate CODE-test padding after resampling
        bad = (not np.isfinite(raw).all()) or (not np.any(raw))
        z, b = self.prep(raw)
        return torch.from_numpy(z), bad or b


@torch.no_grad()
def embed_batch(model, z, device):
    """Pool one or two 2500-sample windows per ECG into a NumPy array of shape (batch, 768)."""
    B, nw = z.shape[0], z.shape[2] // 2500
    halves = torch.cat([z[:, :, i:i + 2500] for i in range(0, z.shape[2], 2500)]).to(device)
    f = model.extract_features(source=halves, padding_mask=None, mask=False)["x"].mean(1)
    return f.reshape(nw, B, -1).mean(0).float().cpu().numpy()


@torch.no_grad()
def embed_layers(model, z, device, layers=LAYERS):
    """Return ECG-FM features of shape (batch, len(layers), 768) in one pass.

    The cnn output is post_extract_proj, before conv_pos and encoder layer
    normalisation. Layer k is the output of block k. The post-norm encoder
    needs no extra normalisation at L12, so it matches embed_batch.
    """
    B, nw, got, hs = z.shape[0], z.shape[2] // 2500, {}, []
    for t in layers:
        mod = model.post_extract_proj if t == "cnn" else model.encoder.layers[t - 1]
        hs.append(mod.register_forward_hook(lambda m, i, o, t=t: got.__setitem__(t, o if t == "cnn" else o[0].transpose(0, 1))))
    try:
        model.extract_features(source=torch.cat([z[:, :, i:i + 2500] for i in range(0, z.shape[2], 2500)]).to(device), padding_mask=None, mask=False)
    finally:
        for h in hs: h.remove()
    f = torch.stack([got[t].mean(1) for t in layers], 1)
    return f.reshape(nw, B, len(layers), -1).mean(0).float().cpu().numpy()


@torch.no_grad()
def embed_layers_hubert(model, z, device, layers=LAYERS):
    """Pool HuBERT hidden states into (batch, len(layers), 768) as in embed_hubert.

    The cnn entry is hidden_states[0], after projection, positional convolution
    and layer normalisation. Index k returns block k. In this post-norm model
    hidden_states[12] equals last_hidden_state.
    """
    B, nw = z.shape[:2]
    hs = model(z.reshape(B * nw, -1).to(device), output_hidden_states=True).hidden_states
    f = torch.stack([hs[0 if t == "cnn" else t].mean(1) for t in layers], 1)
    return f.reshape(B, nw, len(layers), -1).mean(1).float().cpu().numpy()


@torch.no_grad()
def embed_layers_stmem(model, z, device, layers=("patch",) + tuple(LAYERS[1:])):
    """Pool ST-MEM crops of shape (batch, 12, 2250) into (batch, len(layers), 768).

    The patch output precedes position, lead and SEP embeddings. For layer k,
    take block k−1 and omit both SEP tokens per lead before averaging over
    leads and patches. These blocks use pre-norm. Only L12 gets the final
    normalisation used by forward_encoding.
    """
    got, hs = {}, []
    for t in layers:
        mod = model.to_patch_embedding if t == "patch" else getattr(model, f"block{t - 1}")
        hs.append(mod.register_forward_hook(lambda m, i, o, t=t: got.__setitem__(t, o)))
    try:
        model.forward_encoding(z.to(device))
    finally:
        for h in hs: h.remove()
    pool = lambda t: got[t].mean((1, 2)) if t == "patch" else rearrange(got[t], "b (c n) p -> b c n p", c=z.shape[1])[:, :, 1:-1].mean((1, 2))
    f = torch.stack([model.norm(pool(t)) if t == 12 else pool(t) for t in layers], 1)
    return f.float().cpu().numpy()


LAYER_FN = {"ecgfm": embed_layers, "hubert": embed_layers_hubert, "stmem": embed_layers_stmem}
FIRST_TAP = {"ecgfm": "cnn", "hubert": "cnn", "stmem": "patch"}


# loader, sample rate, preprocessing function and batch encoder
MODELS = {
    "ecgfm": (load_ecgfm, 500, preprocess, embed_batch),
    "hubert": (load_hubert, 500, preprocess_hubert, embed_hubert),
    "stmem": (load_stmem, 250, preprocess_stmem, embed_stmem),
}


def embed_dataset(dataset, model_name="ecgfm", batch=64, device=None, workers=4, layers=None, pad_after=None, w5=False, subset=False):
    """Write one array per requested layer and return the first output path.

    Use cnn (patch for ST-MEM) or one-based block numbers in layers.
    Requesting cnn and 2 writes {model}-cnn_{dataset}.npy and
    {model}-L2_{dataset}.npy. Any existing output skips the whole request.

    pad_after is in seconds. At 500 Hz, 7.336 s keeps 3668 samples, matching
    2934 samples at 400 Hz after resampling. The suffix uses whole seconds
    (-pad7). With w5, ECG-FM and HuBERT normalise only the first five seconds
    (-w5). With subset, output rows follow test_rows rather than the full index.
    """
    sfx = (f"-pad{int(pad_after)}" if pad_after else "") + ("-w5" if w5 else "")
    names = [f"{model_name}-{t if isinstance(t, str) else f'L{t}'}{sfx}" for t in layers] if layers else [model_name + sfx]
    assert not w5 or model_name != "stmem", "stmem needs a 9 s window"
    outs = [os.path.join(ROOT, "emb", f"{n}_{dataset}.npy") for n in names]
    out = outs[0]
    if any(os.path.exists(o) for o in outs):
        print("exists, skipping", outs); return out
    load, fs, prep, embed = MODELS[model_name]
    if layers: embed = lambda m, z, d: LAYER_FN[model_name](m, z, d, layers)
    device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
    df = build_index(dataset)
    paths = list(df.record[test_rows(df)] if subset else df.record)
    model = load(device)
    dl = torch.utils.data.DataLoader(_DS(paths, fs, prep, pad_after, 5 if w5 else 10), batch_size=batch, num_workers=workers)
    res, nbad, done, t0, nxt = [], 0, 0, time.time(), 2000
    for z, bad in dl:
        res.append(embed(model, z, device)); nbad += int(bad.sum()); done += len(z)
        if done >= nxt:
            print(f"{dataset} {done}/{len(paths)} {done / (time.time() - t0):.1f} rec/s bad={nbad}", flush=True); nxt += 2000
    emb = np.concatenate(res).astype(np.float32)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    for i, o in enumerate(outs):
        np.save(o + ".tmp.npy", emb[:, i] if layers else emb); os.replace(o + ".tmp.npy", o)  # atomic rename keeps partial arrays out of cache
    print(f"{dataset} done {emb.shape} bad(all-zero/non-finite)={nbad} -> {out}")
    return out


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default="ecgfm", choices=list(MODELS))
    ap.add_argument("--layers", help='comma list, e.g. "cnn,2,4,6,8,10,12" (stmem: "patch" instead of "cnn")')
    ap.add_argument("--pad-after", type=float, help="seconds; zero everything after (padding check)")
    ap.add_argument("--first-window-only", action="store_true", help="ecgfm, hubert: embed only the first 5 s")
    ap.add_argument("--subset", action="store_true", help="only ptb-xl fold 10 / chapman shaoxing rows")
    ap.add_argument("datasets", nargs="+")
    a = ap.parse_args()
    ly = [t if t == FIRST_TAP[a.model] else int(t) for t in a.layers.split(",")] if a.layers else None
    assert not ly or all(t == FIRST_TAP[a.model] or t in range(1, 13) for t in ly), f"bad --layers for {a.model}"
    for d in a.datasets:
        embed_dataset(d, a.model, layers=ly, pad_after=a.pad_after, w5=a.first_window_only, subset=a.subset)
