import argparse
import hashlib
import pickle
from pathlib import Path

import pandas as pd


ROUTERBENCH_SHA256 = "ba4f77f19517610a707c374e99322d7750c30fc4ae7ff5527888595a1e65d36d"

CATEGORY_RULES = (
    ("math", ("math", "gsm", "arithmetic", "theorem")),
    ("code", ("mbpp", "humaneval", "code", "bug")),
    ("knowledge", ("mmlu", "medqa", "arc-", "hellaswag", "winogrande", "physics", "biology")),
    ("reasoning", ("bbh", "logic", "chinese", "bias", "consensus", "abstract", "zodiac")),
)


def map_category(eval_name: str) -> str:
    name = str(eval_name).lower()
    for category, terms in CATEGORY_RULES:
        if any(term in name for term in terms):
            return category
    return "general"


def process(raw_path: Path, output_path: Path) -> pd.DataFrame:
    with raw_path.open("rb") as handle:
        snapshot = handle.read()
    if hashlib.sha256(snapshot).hexdigest() != ROUTERBENCH_SHA256:
        raise ValueError("RouterBench SHA-256 mismatch. The pickle was not opened.")
    frame = pickle.loads(snapshot)

    model_names = [
        column for column in frame.columns
        if column not in {"sample_id", "prompt", "eval_name", "oracle_model_to_route_to"}
        and "|model_response" not in column
        and "|total_cost" not in column
    ]

    # Preserve one row per task-model comparison.
    rows = []
    for model in model_names:
        subset = frame[
            ["sample_id", "prompt", "eval_name", model, f"{model}|total_cost"]
        ].copy()
        subset = subset.rename(columns={
            "sample_id": "task_id",
            "eval_name": "source_category",
            model: "quality_score",
            f"{model}|total_cost": "cost",
        })
        subset["model_id"] = model
        subset["model_version"] = "historical-routerbench-snapshot"
        subset["task_category"] = subset["source_category"].map(map_category)
        subset["data_source"] = "RouterBench (withmartian/routerbench)"
        subset["collection_date"] = "unknown"
        rows.append(subset)

    long = pd.concat(rows, ignore_index=True)
    long["quality_score"] = pd.to_numeric(long["quality_score"], errors="coerce")
    long["cost"] = pd.to_numeric(long["cost"], errors="coerce")
    long = long.dropna(subset=["quality_score", "cost", "task_id"]).copy()
    long = long.drop_duplicates(subset=["task_id", "model_id"], keep="first")

    task_ids = sorted(long["task_id"].unique())

    def deterministic_bucket(task_id: str) -> int:
        digest = hashlib.sha256(str(task_id).encode("utf-8")).digest()
        return int.from_bytes(digest[:4], "big") % 100

    buckets = {task_id: deterministic_bucket(task_id) for task_id in task_ids}
    train_ids = [task_id for task_id in task_ids if buckets[task_id] < 70]
    val_ids = [task_id for task_id in task_ids if 70 <= buckets[task_id] < 85]
    test_ids = [task_id for task_id in task_ids if buckets[task_id] >= 85]
    split_for = {}
    split_for.update({task_id: "train" for task_id in train_ids})
    split_for.update({task_id: "validation" for task_id in val_ids})
    split_for.update({task_id: "test" for task_id in test_ids})
    long["split"] = long["task_id"].map(split_for)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    long.to_csv(output_path, index=False)
    return long


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--raw", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    result = process(args.raw, args.output)
    print({
        "rows": len(result),
        "tasks": result["task_id"].nunique(),
        "models": result["model_id"].nunique(),
        "categories": result["task_category"].value_counts().to_dict(),
        "splits": result.groupby("split")["task_id"].nunique().to_dict(),
    })
