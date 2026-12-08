"""Shared helpers for the V3.3 experiments: data, cached embeddings, seeded splits, metrics, bootstrap."""
import hashlib
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import rankdata

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from experiments.run_v3 import load_data  # noqa: E402  (same data, same checks as V3)
from src.ml import embedding  # noqa: E402

OUT = ROOT / "experiments/v3_3"
CACHE = OUT / "cache"            # gitignored: embeddings are regenerated from the data
SEEDS = (0, 1, 2, 3, 4)
BOOTSTRAP = 1000


def embeddings(prompts):
    """Embeddings for every prompt, cached by a hash of the prompt list and the model name."""
    digest = hashlib.sha256(("\x00".join(prompts) + embedding.MODEL_NAME).encode()).hexdigest()[:16]
    path = CACHE / f"embeddings_{digest}.npy"
    if path.exists():
        return np.load(path)
    import os
    os.environ.setdefault("ROUTER_EMBEDDINGS", "1")
    vectors = embedding.encode(list(prompts), batch_size=128)
    if vectors is None:
        raise RuntimeError("The embedding model could not be loaded (install fastembed; first use downloads it).")
    CACHE.mkdir(parents=True, exist_ok=True)
    np.save(path, vectors)
    return vectors


def seeded_split(prompts, seed, shares=(0.70, 0.15)):
    """Random train/validation/test split by normalised text, so duplicate prompts never cross splits."""
    keys = prompts.str.lower().str.replace(r"\s+", " ", regex=True).str.strip()
    unique = np.random.default_rng(seed).permutation(keys.unique())
    cut1, cut2 = int(shares[0] * len(unique)), int((shares[0] + shares[1]) * len(unique))
    group = pd.Series(np.repeat(["train", "validation", "test"], [cut1, cut2 - cut1, len(unique) - cut2]),
                      index=unique)
    labels = keys.map(group)
    return tuple(prompts.index[labels == name] for name in ("train", "validation", "test"))


def per_task(pred, truth):
    """Per-task absolute error (mean over models), Spearman across models, and quality of the top pick."""
    pred, truth = np.asarray(pred, dtype=float), np.asarray(truth, dtype=float)
    mae = np.abs(pred - truth).mean(axis=1)
    rp, rt = rankdata(pred, axis=1), rankdata(truth, axis=1)
    rp -= rp.mean(1, keepdims=True)
    rt -= rt.mean(1, keepdims=True)
    denom = np.linalg.norm(rp, axis=1) * np.linalg.norm(rt, axis=1)
    rho = np.divide((rp * rt).sum(1), denom, out=np.full(len(pred), np.nan), where=denom > 0)
    top = truth[np.arange(len(pred)), pred.argmax(axis=1)]
    return mae, rho, top


def bootstrap_ci(values, seed=0, draws=BOOTSTRAP):
    """(mean, low, high): percentile 95% CI of the mean over resampled rows (NaN rows ignored)."""
    values = np.asarray(values, dtype=float)
    values = values[np.isfinite(values)]
    if not len(values):
        return np.nan, np.nan, np.nan
    rng = np.random.default_rng(seed)
    means = np.array([values[rng.integers(0, len(values), len(values))].mean() for _ in range(draws)])
    return float(values.mean()), float(np.percentile(means, 2.5)), float(np.percentile(means, 97.5))


def paired_ci(a, b, seed=0, draws=BOOTSTRAP):
    """95% CI of mean(a − b) over the same resampled rows (rows where either is NaN are dropped)."""
    a, b = np.asarray(a, dtype=float), np.asarray(b, dtype=float)
    keep = np.isfinite(a) & np.isfinite(b)
    return bootstrap_ci(a[keep] - b[keep], seed, draws)
