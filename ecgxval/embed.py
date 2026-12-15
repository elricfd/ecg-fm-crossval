"""frozen embeddings, one npy per model and dataset: data/emb/{model}_{dataset}.npy, row order = build_index(dataset).

ecgfm   (default) 768-d: mean over time frames, then over the two 5 s halves of the 10 s record.
hubert  HuBERT-ECG base, 768-d: mean of last_hidden_state over time (as their classification head pools),
        then over the two non-overlapping 5 s halves (0-5 s, 5-10 s). Their evaluate.py TTA also uses two 5 s crops of 10 s.
        preprocessing per hubert_ecg/utils.py ecg_preprocessing + dataset.py (github.com/Edoar-do/HuBERT-ECG):
        500 Hz, FIR bandpass 0.05-47 Hz (151 taps, filtfilt), per-lead min-max to [-1, 1] over the 10 s record,
        5 s crop, 12 leads flattened lead by lead (12*2500), scipy.signal.decimate by 5 -> 12*500 = 6000 samples.
        lead order is the standard I..V6 (their repo does not fix it, data-specific). no attention mask (none for full crops).
stmem   ST-MEM ViT-B/75, 768-d: forward_encoding (mean over leads and patch tokens, then final norm = the encoder output
        their fine-tune head sits on). one 9 s window (2250 samples at 250 Hz) at offset 0.5 s (125 samples), the middle one
        of the three equally spaced crops (offsets 0, 125, 250) in their eval_transforms. preprocessing per
        configs/downstream/st_mem.yaml + util/transforms.py (github.com/bakqui/ST-MEM): 250 Hz, crop, Butterworth order 5
        zero-phase highpass 0.67 Hz then lowpass 40 Hz, one z-score over the whole (12, T) array (axis -1, -2, not per lead).
        signal resampled 500 -> 250 Hz by resample_poly in load_signal (they use FFT resample; filter at 40 Hz makes it immaterial).
"""
import argparse, os, sys, time
import numpy as np, torch
from einops import rearrange
from scipy.signal import butter, decimate, firwin, filtfilt, sosfiltfilt
from .data import ROOT, build_index, load_signal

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
    """x (12, T) mV -> per-lead z-score over the full 10 s record, constant leads zeroed.
    matches ECG-FM infer_quickstart.ipynb: HandleConstantLeads('zero') -> Standardize() -> SegmentNonoverlapping(2500);
    Standardize = (x - mean) / (std + 1e-8) per lead over time (ecg-transform 0.1.3, ecg_transform/t/scale.py).
    returns (z, bad) where bad = record had non-finite values or an all-zero lead set."""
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


_HUBERT_FIR = firwin(151, [0.05, 47], pass_zero=False, fs=500)  # biosppy FIR: order 0.3*500 = 150 -> 151 taps


def preprocess_hubert(x):
    """x (12, 5000) mV at 500 Hz -> ((2, 6000) float32, bad); (12, 2500) gives (1, 6000). see module docstring."""
    bad = (not np.isfinite(x).all()) or (not np.any(x))
    x = np.nan_to_num(x.astype(np.float64))
    x = filtfilt(_HUBERT_FIR, [1.0], x, axis=1)
    mn, mx = x.min(1, keepdims=True), x.max(1, keepdims=True)
    x = 2 * (x - mn) / (mx - mn + 1e-8) - 1
    halves = [decimate(x[:, i:i + 2500].reshape(-1), 5) for i in range(0, x.shape[1], 2500)]
    return np.stack(halves).astype(np.float32), bad


@torch.no_grad()
def embed_hubert(model, z, device):
    """z (B, nw, 6000) -> (B, 768)"""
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
    """x (12, 2500) mV at 250 Hz -> ((12, 2250) float32, bad). see module docstring."""
    bad = (not np.isfinite(x).all()) or (not np.any(x))
    x = np.nan_to_num(x.astype(np.float64))[:, 125:125 + 2250]
    x = sosfiltfilt(_ST_LP, sosfiltfilt(_ST_HP, x))
    sd = x.std()
    z = (x - x.mean()) / sd if sd != 0 else np.zeros_like(x)
    return z.astype(np.float32), bad


@torch.no_grad()
def embed_stmem(model, z, device):
    """z (B, 12, 2250) -> (B, 768)"""
    return model.forward_encoding(z.to(device)).float().cpu().numpy()


class _DS(torch.utils.data.Dataset):
    def __init__(self, paths, fs=500, prep=preprocess, pad_after=None, seconds=10):
        self.paths, self.fs, self.prep, self.pad_after, self.seconds = paths, fs, prep, pad_after, seconds
    def __len__(self): return len(self.paths)
    def __getitem__(self, i):
        raw = load_signal(self.paths[i], fs_out=self.fs, seconds=self.seconds)
        if self.pad_after: raw[:, round(self.pad_after * self.fs):] = 0  # mimic a short code-test record after load_signal
        bad = (not np.isfinite(raw).all()) or (not np.any(raw))
        z, b = self.prep(raw)
        return torch.from_numpy(z), bad or b


@torch.no_grad()
def embed_batch(model, z, device):
    """z (B, 12, 5000) preprocessed -> (B, 768) numpy; (B, 12, 2500) = first window only"""
    B, nw = z.shape[0], z.shape[2] // 2500
    halves = torch.cat([z[:, :, i:i + 2500] for i in range(0, z.shape[2], 2500)]).to(device)
    f = model.extract_features(source=halves, padding_mask=None, mask=False)["x"].mean(1)
    return f.reshape(nw, B, -1).mean(0).float().cpu().numpy()


@torch.no_grad()
def embed_layers(model, z, device, layers=LAYERS):
    """same pooling as embed_batch for several taps in one pass -> (B, len(layers), 768).
    taps: "cnn" = post_extract_proj output (encoder input, before conv_pos and the encoder layer_norm), k = output of transformer layer k
    (post-LN encoder: layer 12 output is the final x, no extra norm, so L12 == embed_batch)."""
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
    """z (B, 2, 6000) -> (B, len(layers), 768), pooling as embed_hubert. taps index hidden_states: "cnn" = hidden_states[0] = encoder input
    (feature projection + conv positional embedding, then the encoder layer_norm; HuBERT-base is post-LN so this norm precedes block 1),
    k = output of transformer block k (hidden_states[12] is last_hidden_state exactly, no extra norm)."""
    B, nw = z.shape[:2]
    hs = model(z.reshape(B * nw, -1).to(device), output_hidden_states=True).hidden_states
    f = torch.stack([hs[0 if t == "cnn" else t].mean(1) for t in layers], 1)
    return f.reshape(B, nw, len(layers), -1).mean(1).float().cpu().numpy()


@torch.no_grad()
def embed_layers_stmem(model, z, device, layers=("patch",) + tuple(LAYERS[1:])):
    """z (B, 12, 2250) -> (B, len(layers), 768), pooled as forward_encoding: drop the two SEP tokens per lead, mean over leads and patch tokens.
    taps: "patch" = to_patch_embedding output (before positional / lead / SEP embeddings, so no SEP to drop), k = output of block k-1 (blocks are
    pre-norm residual, outputs unnormalised). final self.norm is applied only to k = 12, as forward_encoding does (so L12 == embed_stmem);
    L2..L10 and patch are pre-norm."""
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


# name -> (loader, input fs, prep(raw) -> (array, bad), embed(model, batch, device))
MODELS = {
    "ecgfm": (load_ecgfm, 500, preprocess, embed_batch),
    "hubert": (load_hubert, 500, preprocess_hubert, embed_hubert),
    "stmem": (load_stmem, 250, preprocess_stmem, embed_stmem),
}


def test_rows(df):
    """rows of the padding check (padcheck.py): ptb-xl fold 10, chapman shaoxing"""
    return (df.strat_fold == 10).values if "strat_fold" in df else (df.site == "shaoxing").values


def embed_dataset(dataset, model_name="ecgfm", batch=64, device=None, workers=4, layers=None, pad_after=None, w5=False, subset=False):
    """pad_after (s): zero the signal after that time, outputs get the suffix -pad7 (7.336 s = 3668 samples at 500 Hz, what a 2934-sample
    400 Hz code-test record is after load_signal). w5: first 5 s window only (ecgfm, hubert), normalised over those 5 s, suffix -w5.
    subset: only test_rows, file holds just those rows. layers (e.g. ["cnn", 2, 12], stmem "patch" instead of "cnn"): one pass, writes {model}-cnn_{dataset}.npy, {model}-L2_{dataset}.npy, ..."""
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
        np.save(o + ".tmp.npy", emb[:, i] if layers else emb); os.replace(o + ".tmp.npy", o)  # no partial file under the final name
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
