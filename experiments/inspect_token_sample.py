"""Inspect a complete-record subset of the published archive prefix."""
import argparse
import hashlib
import json
import tarfile
from pathlib import Path

import pandas as pd

URL = "https://huggingface.co/datasets/NPULH/LLMRouterBench/resolve/main/bench-release.tar.gz"


def inspect(path):
    rows = []
    with path.open("rb") as source:
        fingerprint = hashlib.file_digest(source, "sha256").hexdigest()
    with tarfile.open(path, "r|gz") as stream:
        try:
            for member in stream:
                if not member.isfile() or not member.name.endswith(".json") or member.size > 20_000_000:
                    continue
                item = json.load(stream.extractfile(member))
                data = pd.DataFrame(item["records"])
                rows.append(dict(model=item["model_name"], dataset=item["dataset_name"],
                                 upstream_split=item["split"], rows=len(data),
                                 prompt_counts=data["prompt_tokens"].notna().sum(),
                                 completion_counts=data["completion_tokens"].notna().sum(),
                                 has_cost="cost" in data, has_score="score" in data,
                                 has_latency=any(k in data for k in ("latency", "duration", "time_taken")),
                                 has_aggregate_time="time_taken" in item,
                                 prefix_sha256=fingerprint, source=URL))
        except (tarfile.ReadError, EOFError):
            pass  # The range request intentionally stops inside the archive.
    return pd.DataFrame(rows)


if __name__ == "__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("archive_prefix", type=Path)
    args=parser.parse_args()
    output = Path(__file__).resolve().parent / "v3/token_schema.csv"
    inspect(args.archive_prefix).to_csv(output,index=False)
