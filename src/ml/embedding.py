"""Local multilingual sentence embeddings (fastembed + ONNX). Prompt text never leaves this machine.

The model files are downloaded once, on first use, into models/embeddings/ (ROUTER_EMBEDDING_CACHE moves
it); after that everything runs offline. Hosted mode turns embeddings off unless ROUTER_EMBEDDINGS=1;
ROUTER_EMBEDDINGS=0 turns them off anywhere.
"""
import os
from functools import lru_cache
from pathlib import Path

import numpy as np

from src.config import ROOT

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"
DIMENSIONS = 384


def cache_dir():
    return Path(os.environ.get("ROUTER_EMBEDDING_CACHE") or ROOT / "models/embeddings")


def enabled():
    switch = os.environ.get("ROUTER_EMBEDDINGS", "").strip().lower()
    if switch in {"0", "false", "no", "off"}:
        return False
    if switch in {"1", "true", "yes", "on"}:
        return True
    from src.hosting import hosted
    return not hosted()


def _load():
    from fastembed import TextEmbedding
    return TextEmbedding(MODEL_NAME, cache_dir=str(cache_dir()))


@lru_cache(maxsize=1)
def encoder():
    """The loaded model, or None when fastembed is missing or the model cannot be loaded or downloaded."""
    try:
        return _load()
    except Exception:  # missing package, no network on first use, corrupt cache
        return None


def encode(texts, batch_size=64):
    """L2-normalised float32 embeddings, or None when embeddings are off or unavailable."""
    if not enabled():
        return None
    model = encoder()
    if model is None:
        return None
    vectors = np.asarray(list(model.embed([str(text) for text in texts], batch_size=batch_size)), dtype=np.float32)
    return vectors / np.maximum(np.linalg.norm(vectors, axis=1, keepdims=True), 1e-12)


_warming = {"thread": None}


def ready():
    """True once the model is loaded in this process (loading or a first download never blocks a request)."""
    return encoder.cache_info().currsize > 0 and encoder() is not None


def warm():
    """Load (and on first use download) the model in a background thread. Safe to call repeatedly."""
    import threading
    if not enabled() or ready() or (_warming["thread"] and _warming["thread"].is_alive()):
        return
    _warming["thread"] = threading.Thread(target=encoder, name="embedding-warmup", daemon=True)
    _warming["thread"].start()


def encode_ready(texts):
    """encode() when the model is already loaded; otherwise start warming it and return None right away."""
    if not enabled():
        return None
    if not ready():
        warm()
        return None
    return encode(texts)
