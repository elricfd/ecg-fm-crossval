"""frozen ECG-FM embeddings: 768-d per record, mean over time frames then over the two 5 s halves."""
import os, sys, time
import numpy as np, torch
from .data import ROOT, build_index, load_signal

CKPT = os.path.join(os.path.dirname(__file__), "..", "scratch_models", "ckpt", "ecg-fm", "mimic_iv_ecg_physionet_pretrained.pt")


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


class _DS(torch.utils.data.Dataset):
    def __init__(self, paths): self.paths = paths
    def __len__(self): return len(self.paths)
    def __getitem__(self, i):
        raw = load_signal(self.paths[i])
        bad = (not np.isfinite(raw).all()) or (not np.any(raw))
        z, b = preprocess(raw)
        return torch.from_numpy(z), bad or b


@torch.no_grad()
def embed_batch(model, z, device):
    """z (B, 12, 5000) preprocessed -> (B, 768) numpy"""
    B = z.shape[0]
    halves = torch.cat([z[:, :, :2500], z[:, :, 2500:]]).to(device)
    f = model.extract_features(source=halves, padding_mask=None, mask=False)["x"].mean(1)
    return ((f[:B] + f[B:]) / 2).float().cpu().numpy()


def embed_dataset(dataset, model_name="ecgfm", batch=64, device=None, workers=4):
    out = os.path.join(ROOT, "emb", f"{model_name}_{dataset}.npy")
    if os.path.exists(out):
        print("exists, skipping", out); return out
    assert model_name == "ecgfm", model_name
    device = device or ("mps" if torch.backends.mps.is_available() else "cpu")
    paths = list(build_index(dataset).record)
    model = load_ecgfm(device)
    dl = torch.utils.data.DataLoader(_DS(paths), batch_size=batch, num_workers=workers)
    res, nbad, done, t0, nxt = [], 0, 0, time.time(), 2000
    for z, bad in dl:
        res.append(embed_batch(model, z, device)); nbad += int(bad.sum()); done += len(z)
        if done >= nxt:
            print(f"{dataset} {done}/{len(paths)} {done / (time.time() - t0):.1f} rec/s bad={nbad}", flush=True); nxt += 2000
    emb = np.concatenate(res).astype(np.float32)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    np.save(out + ".tmp.npy", emb); os.replace(out + ".tmp.npy", out)  # no partial file under the final name
    print(f"{dataset} done {emb.shape} bad(all-zero/non-finite)={nbad} -> {out}")
    return out


if __name__ == "__main__":
    for d in sys.argv[1:]:
        embed_dataset(d)
