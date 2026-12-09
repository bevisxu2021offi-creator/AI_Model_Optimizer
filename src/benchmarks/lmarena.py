"""LMArena text leaderboard (lmarena-ai/leaderboard-dataset on Hugging Face, CC-BY-4.0): per-category ratings.

Ratings are Bradley-Terry scores from human preference votes, with a 95% interval and the vote count. The
"latest" split is one publication; "full" has every publication since 2023 (used only by the RouterBench check,
because the 2023-24 models have left the latest board). Scores are only comparable within one publication.

Every download checks robots.txt (huggingface.co allows it). Attribution: "LMArena (lmarena.ai), CC-BY-4.0".
"""
import io
import json
from pathlib import Path

import pandas as pd

from src.catalog import fetch

DATASET = "https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset"
LATEST = f"{DATASET}/resolve/main/text/latest-00000-of-00001.parquet"
FULL = f"{DATASET}/resolve/main/text/full-00000-of-00001.parquet"
LICENSE = "CC-BY-4.0"
ATTRIBUTION = "LMArena (lmarena.ai), leaderboard-dataset, CC-BY-4.0"
FOLDER = fetch.ROOT / "data/benchmarks/lmarena"
# Categories the task-type map (shared/category_benchmarks.json) can use.
CATEGORIES = ("overall", "coding", "math", "hard_prompts", "chinese", "creative_writing", "instruction_following",
              "longer_query", "expert", "non_english")


def download(url=LATEST, agent=None):
    agent = agent or fetch.sources()["user_agent"]
    fetch._check(url, agent)
    import requests
    response = requests.get(url, headers={"User-Agent": agent}, timeout=300)
    response.raise_for_status()
    return pd.read_parquet(io.BytesIO(response.content))


def table(frame, categories=CATEGORIES, publish=None):
    """{category: {model_name: {rating, lower, upper, votes, rank}}} for one publication (default: the newest)."""
    publish = publish or frame.leaderboard_publish_date.max()
    rows = frame[(frame.leaderboard_publish_date == publish) & frame.category.isin(categories)]
    out = {}
    for row in rows.itertuples():
        out.setdefault(row.category, {})[row.model_name] = {
            "rating": round(float(row.rating), 2), "lower": round(float(row.rating_lower), 2),
            "upper": round(float(row.rating_upper), 2), "votes": int(row.vote_count), "rank": int(row.rank)}
    return publish, out


def snapshot(frame, folder=FOLDER):
    publish, scores = table(frame)
    payload = {"source": DATASET, "license": LICENSE, "attribution": ATTRIBUTION, "publish_date": publish,
               "split": "text/latest", "scores": scores}
    folder = Path(folder)
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / f"{publish}.json"
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n")
    return path


def latest_snapshot(folder=FOLDER):
    files = sorted(Path(folder).glob("*.json"))
    return json.loads(files[-1].read_text()) if files else None


if __name__ == "__main__":
    print(snapshot(download()))
