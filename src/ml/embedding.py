"""Local multilingual sentence embeddings (fastembed + ONNX). Prompt text never leaves this machine.

The model files are installed by `python run.py install` (or when the person clicks to install) into
models/embeddings/ (ROUTER_EMBEDDING_CACHE moves it), from Hugging Face, a mirror or an offline bundle
(src/ml/embedding_install.py); after that everything runs offline. Hosted mode turns embeddings off unless ROUTER_EMBEDDINGS=1;
ROUTER_EMBEDDINGS=0 turns them off anywhere.
"""
import os
from functools import lru_cache

import numpy as np

from src.ml import embedding_install as files

MODEL_NAME = "sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2"


def cache_dir():
    return files.cache_dir()


def enabled():
    switch = os.environ.get("ROUTER_EMBEDDINGS", "").strip().lower()
    if switch in {"0", "false", "no", "off"}:
        return False
    if switch in {"1", "true", "yes", "on"}:
        return True
    from src.hosting import hosted
    return not hosted()


def _load():
    """Only from files already on disk: downloading is install()'s job, so loading never reaches the network."""
    if not files.installed() and not files.adopt_cache():
        raise FileNotFoundError("the multilingual matching model is not installed")
    from fastembed import TextEmbedding
    return TextEmbedding(MODEL_NAME, cache_dir=str(cache_dir()), specific_model_path=str(files.folder()))


def status():
    """off / ready / installing / missing / failed, for the card and Settings."""
    if not enabled():
        return "off"
    if ready():
        return "ready"
    if _warming["thread"] and _warming["thread"].is_alive():
        return "installing"
    if files.installed():
        return "ready"  # on disk; loads on next use
    attempt = files.last_attempt()
    return "failed" if attempt and not attempt["ok"] else "missing"


def _install_and_load(choice=None):
    if not files.installed():
        files.install(choice)
    encoder.cache_clear()
    encoder()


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


_warming = {"thread": None, "tried": False}


def ready():
    """True once the model is loaded in this process (loading or a first download never blocks a request)."""
    return encoder.cache_info().currsize > 0 and encoder() is not None


def warm(choice=None, retry=False):
    """Load the model in a background thread. Safe to call repeatedly: an automatic attempt happens once per
    process. D8: an automatic attempt only loads a model that is already installed (run.py install downloads it);
    only retry=True, a person's click in Settings or on the card, downloads."""
    import threading
    if not enabled() or ready() or (_warming["thread"] and _warming["thread"].is_alive()):
        return
    if not retry and not files.installed() and not files.adopt_cache():
        return
    if _warming.get("tried") and not retry:
        return
    _warming["tried"] = True
    _warming["thread"] = threading.Thread(target=_install_and_load, args=(choice,), name="embedding-warmup",
                                          daemon=True)
    _warming["thread"].start()


def encode_ready(texts):
    """encode() when the model is already loaded; otherwise start warming it and return None right away."""
    if not enabled():
        return None
    if not ready():
        warm()
        return None
    return encode(texts)
