"""Prompt-only historical benchmark predictions, using numeric model snapshots."""
from pathlib import Path

import numpy as np
from scipy.sparse import csr_matrix, hstack
from sklearn.feature_extraction.text import HashingVectorizer
from sklearn.preprocessing import normalize

ROOT = Path(__file__).resolve().parents[2]
SNAPSHOT = ROOT / "models/trained/routerbench_v3.npz"
FEATURES = 2**15


def text_counts(prompts):
    return HashingVectorizer(analyzer="char", ngram_range=(2, 4), n_features=FEATURES,
                             alternate_sign=False, norm=None, dtype=np.float32).transform(prompts)


def prompt_shape(prompts):
    return np.array([[np.log1p(len(p)) / 5, np.log1p(len(p.split())) / 4,
                      p.count("\n") / max(1, len(p)), sum(c.isdigit() for c in p) / max(1, len(p)),
                      sum(ord(c) > 127 for c in p) / max(1, len(p))] for p in prompts], dtype=np.float32)


def features(prompts, counts, idf):
    weighted = counts.copy()
    weighted.data = np.log1p(weighted.data) * idf[weighted.indices]
    return hstack([normalize(weighted), csr_matrix(prompt_shape(prompts))], format="csr")


class PromptPredictor:
    def __init__(self, snapshot=SNAPSHOT):
        with np.load(snapshot, allow_pickle=False) as value:
            self.values = dict(value)
        self.models = self.values["models"].tolist()

    def category_probabilities(self, prompts):
        """Softmax over the category head. Returns (probabilities, labels)."""
        prompts = [str(prompt) for prompt in prompts]
        design = features(prompts, text_counts(prompts), self.values["idf"])
        logits = design @ self.values["category_coef"].T + self.values["category_intercept"]
        logits = np.asarray(logits) - np.asarray(logits).max(axis=1, keepdims=True)
        weights = np.exp(logits)
        return weights / weights.sum(axis=1, keepdims=True), self.values["categories"]

    def predict(self, prompts):
        prompts = [str(prompt) for prompt in prompts]
        design = features(prompts, text_counts(prompts), self.values["idf"])
        def score(head):
            return design @ self.values[f"{head}_coef"].T + self.values[f"{head}_intercept"]

        categories = self.values["categories"][np.argmax(score("category"), axis=1)]
        quality = score("quality").clip(0, 1)
        cost = np.maximum(0, np.expm1(np.clip(score("cost"), 0, 15))) / 10000
        return categories, quality, cost
