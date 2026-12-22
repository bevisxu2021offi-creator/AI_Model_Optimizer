"""Offline comparison on repository fixtures; install semantic-router==1.4.0 in a separate Python 3.12 environment."""
import csv
import hashlib
import json
from pathlib import Path
from time import perf_counter

import numpy as np
from semantic_router import Route
from semantic_router.encoders.base import DenseEncoder
from semantic_router.routers import IndexedRouter

from src.classifier import classify_rules

ROOT = Path(__file__).resolve().parents[2]


class CharacterEncoder(DenseEncoder):
    """Deterministic local character n-grams; no downloaded model or API."""
    name: str = "char-ngram"

    def __call__(self, docs):
        vectors = []
        for doc in docs:
            vector = np.zeros(1024)
            text = doc.casefold()
            for i in range(len(text) - 1):
                index = int.from_bytes(hashlib.sha256(text[i:i+2].encode()).digest()[:2], "big") % 1024
                vector[index] += 1
            vectors.append((vector / max(np.linalg.norm(vector), 1)).tolist())
        return vectors


def read_fixture(name):
    with (ROOT / "tests/fixtures" / name).open(encoding="utf-8") as file:
        return list(csv.DictReader(file))


def main():
    train = read_fixture("category_cases.csv")
    test = read_fixture("category_blind.csv")
    routes = [Route(name=category, utterances=[r["text"] for r in train if r["category"] == category])
              for category in sorted({r["category"] for r in train})]
    start = perf_counter()
    router = IndexedRouter(encoder=CharacterEncoder(), routes=routes)
    init_ms = (perf_counter() - start) * 1000
    results = {}
    for name, predict in (
            ("original_rules", lambda text: classify_rules(text)[0]),
            ("semantic_router_char_ngram", lambda text: router(text).name),
            ("combined_rules_then_router", lambda text: classify_rules(text)[0]
             if classify_rules(text)[2] == "rules" else router(text).name)):
        start = perf_counter()
        choices = [predict(row["text"]) for row in test]
        results[name] = {"correct": sum(choice == row["category"] for choice, row in zip(choices, test)),
                         "total": len(test), "seconds": round(perf_counter() - start, 4),
                         "paid_api_calls": 0}
    print(json.dumps({"index_setup_ms": round(init_ms, 2), "results": results}, indent=2))


if __name__ == "__main__":
    main()
