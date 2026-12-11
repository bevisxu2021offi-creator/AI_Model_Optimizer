"""D3: one ranking function for the Lab (whole catalog) and the home page (the user's own entries).

The golden file was written from the code before the two engines shared their pool-and-rank step, so this test
shows that merging them changed no pick and no alternative order. Regenerate only for an intended change:

    AIO_WRITE_GOLDEN=1 python -m pytest tests/test_v36_one_ranking.py
"""
import csv
import json
import os
from datetime import date
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
GOLDEN = ROOT / "tests/fixtures/one_ranking_golden.json"
TASKS = [row["task"] for row in csv.DictReader((ROOT / "experiments/v3_4/tier_tasks.csv").open(encoding="utf-8"))]
PRIORITIES = ("Balanced", "Lowest Cost", "Best Quality")


@pytest.fixture
def results(tmp_path, monkeypatch):
    from src.catalog import store
    from src.entry_recommend import recommend_entry
    from src.plan import save_plan
    from src.quick_recommend import recommendation
    from src.recommend_settings import default_access

    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "catalog"))
    store._cached_frame.cache_clear()
    lab = tmp_path / "lab.sqlite"
    out = {"lab": {}, "home": {}}
    for priority in PRIORITIES:
        out["lab"][priority] = []
        for task in TASKS:
            result = recommendation(lab, task, priority, demo=True)
            pick = result["recommendation"]
            out["lab"][priority].append([pick and pick["model"], [a["model"] for a in result["alternatives"]],
                                         result.get("relaxed")])
    today = date.today().isoformat()
    for vendors in (("Anthropic", "DeepSeek"), ("OpenAI",), ("OpenAI", "Google", "Anthropic", "DeepSeek", "xAI")):
        path = tmp_path / f"{'-'.join(vendors)}.sqlite"
        save_plan(path, subscriptions=[], api_vendors=list(vendors),
                  access_config={**default_access(), "configured": True, "region": "US", "free_entries": [],
                                 "allow_api": True, "api_monthly": 20., "api_billed": 0., "api_billed_on": today})
        for priority in PRIORITIES:
            key = f"{'+'.join(vendors)} {priority}"
            out["home"][key] = []
            for task in TASKS:
                result = recommend_entry(path, task, priority)
                pick = result["recommendation"]
                out["home"][key].append([pick and pick["entry_id"], [a["entry_id"] for a in result["alternatives"]]])
    return out


def test_merging_the_engines_changed_no_pick(results):
    if os.environ.get("AIO_WRITE_GOLDEN"):
        GOLDEN.write_text(json.dumps(results, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    golden = json.loads(GOLDEN.read_text(encoding="utf-8"))
    for engine in ("lab", "home"):
        for key, rows in golden[engine].items():
            for task, expected, now in zip(TASKS, rows, results[engine][key], strict=True):
                assert now == expected, (engine, key, task)


def test_whole_catalog_switch_matches_the_lab(tmp_path, monkeypatch):
    """With whole_catalog on, the home engine compares every catalog model and picks what the Lab picks for
    Balanced and Best Quality. Lowest Cost may differ: the home estimate counts the shortest likely answer and
    tool fees, the Lab a fixed 500-token answer."""
    from src.catalog import store
    from src.entry_recommend import recommend_entry
    from src.quick_recommend import recommendation

    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "catalog"))
    store._cached_frame.cache_clear()
    for priority in ("Balanced", "Best Quality"):
        for task in TASKS:
            lab = recommendation(tmp_path / "lab.sqlite", task, priority, demo=True)["recommendation"]
            home = recommend_entry(tmp_path / "home.sqlite", task, priority, whole_catalog=True)["recommendation"]
            assert home["model"] == lab["model"], (priority, task)
    unset = recommend_entry(tmp_path / "home.sqlite", TASKS[0], "Balanced")
    assert unset["recommendation"]["kind"] != "api", "without the switch an unset user is not sent to a paid API"
