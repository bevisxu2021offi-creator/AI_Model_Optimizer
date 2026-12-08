"""k-nearest-neighbour quality and cost predictions over multilingual prompt embeddings.

Neighbours are weighted by 1 / (cosine distance + 0.01). The nearest similarity also tells how close a
prompt is to anything in the benchmark; below the stored threshold the prompt counts as out of
distribution and its estimates should not be trusted.
"""
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "models/trained/knn_v3_3.npz"
EPSILON = 0.01


def neighbours(train, query, k, chunk=512):
    """(indices, similarities) of the k most similar training rows, most similar first."""
    k = max(1, min(int(k), len(train)))
    index, similarity = [], []
    for start in range(0, len(query), chunk):
        scores = query[start:start + chunk] @ train.T
        top = np.argpartition(-scores, k - 1, axis=1)[:, :k]
        values = np.take_along_axis(scores, top, axis=1)
        order = np.argsort(-values, axis=1)
        index.append(np.take_along_axis(top, order, axis=1))
        similarity.append(np.take_along_axis(values, order, axis=1))
    return np.vstack(index), np.vstack(similarity)


def weighted(index, similarity, quality, cost, k):
    index, similarity = index[:, :k], similarity[:, :k]
    weights = 1 / (1 - np.clip(similarity, -1, 1) + EPSILON)
    weights /= weights.sum(axis=1, keepdims=True)
    q = np.einsum("nk,nkm->nm", weights, quality[index])
    c = np.einsum("nk,nkm->nm", weights, cost[index])
    return q, c


def knn_predict(train, quality, cost, query, k):
    """(quality, cost, nearest similarity) for each query embedding."""
    index, similarity = neighbours(train, query, k)
    q, c = weighted(index, similarity, np.asarray(quality, dtype=np.float32), np.asarray(cost, dtype=np.float64),
                    index.shape[1])
    return q, c, similarity[:, 0]


def save_snapshot(path, train, quality, cost, models, k, ood_threshold, **metadata):
    """int8 embeddings (unit vectors × 127) keep the file small; similarities move by well under 0.01."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(path, embeddings=np.round(np.asarray(train) * 127).astype(np.int8),
                        quality=np.asarray(quality, dtype=np.float16), cost=np.asarray(cost, dtype=np.float32),
                        models=np.asarray(models, dtype=str), k=np.int64(k),
                        ood_threshold=np.float32(ood_threshold),
                        **{key: np.asarray(value) for key, value in metadata.items()})


class KnnPredictor:
    def __init__(self, snapshot=SNAPSHOT):
        with np.load(snapshot, allow_pickle=False) as values:
            stored = values["embeddings"].astype(np.float32)
            self.embeddings = stored / np.maximum(np.linalg.norm(stored, axis=1, keepdims=True), 1e-12)
            self.quality = values["quality"].astype(np.float32)
            self.cost = values["cost"].astype(np.float64)
            self.models = values["models"].tolist()
            self.k = int(values["k"])
            self.ood_threshold = float(values["ood_threshold"])

    def predict_embeddings(self, query):
        return knn_predict(self.embeddings, self.quality, self.cost, np.asarray(query, dtype=np.float32), self.k)
