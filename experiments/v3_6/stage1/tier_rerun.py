"""Stage 1 rerun (V3.6 prompt section 3): the 30 V3.4 training tasks through the product recommender, before and
after the U10/U11/U13/U14 fixes. The held-out set (tier_tasks_holdout.csv) is not read.

    python experiments/v3_6/stage1/tier_rerun.py <repo root to import> <output json> [spare|always]

The optional third argument is the U19 setting for hard tasks (stage 2 on); older code ignores it.

Scenarios: Claude Pro on claude.ai; ChatGPT Plus on chatgpt.com with the strongest model open; an API-only user with
Anthropic and DeepSeek keys; an API-only user with an OpenAI key. Both use a fresh data folder and the newest
bundled catalog. A pick is "acceptable" when its tier (experiments/v3_4/model_tiers.csv, Claude families by name)
is one of the task's labelled tiers.
"""
import csv
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

HERE = Path(__file__).resolve().parents[3]
FAMILY = {"Opus": "strong", "Fable": "strong", "Sonnet": "balanced", "Haiku": "light"}


def scenarios():
    today = date.today().isoformat()
    api = dict(allow_api=True, api_monthly=20., api_billed=0., api_billed_on=today, api_per_task=None)
    return {
        "claude_pro_site": (dict(subs=("claude-pro",)), dict(host="claude.ai", current_model="Opus", api=False)),
        "chatgpt_plus_strongest_open": (dict(subs=("chatgpt-plus",)),
                                        dict(host="chatgpt.com", current_model="gpt-6.2-sol", api=False)),
        "api_anthropic_deepseek": (dict(allowed=("Anthropic", "DeepSeek"), **api), {}),
        "api_openai": (dict(allowed=("OpenAI",), **api), {}),
    }


def main(root, out, strongest=None):
    os.chdir(root)
    sys.path.insert(0, str(root))
    temp = Path(tempfile.mkdtemp(prefix="aio-tier-rerun-"))
    (temp / "catalog").mkdir()
    os.environ.update(ROUTER_CATALOG_DIR=str(temp / "catalog"), ROUTER_EMBEDDINGS="0", ROUTER_LANG="en",
                      PYTHON_KEYRING_BACKEND="keyring.backends.fail.Keyring")
    from src.entry_recommend import recommend_entry
    from src.plan import save_plan
    from src.recommend_settings import default_access

    tiers = {row["model_id"]: row["tier"] for row in csv.DictReader((HERE / "experiments/v3_4/model_tiers.csv").open())}
    tasks = list(csv.DictReader((HERE / "experiments/v3_4/tier_tasks.csv").open(encoding="utf-8")))
    report = {}
    for name, (account, options) in scenarios().items():
        path = temp / f"{name}.sqlite"
        config = {**default_access(), "configured": True, "region": "US", "free_entries": [],
                  **{k: v for k, v in account.items() if k not in ("subs", "allowed")}}
        save_plan(path, subscriptions=list(account.get("subs", ())), api_vendors=list(account.get("allowed", ())),
                  access_config=config)
        if strongest:
            save_plan(path, strongest=strongest)
        rows = []
        for task in tasks:
            result = recommend_entry(path, task["task"], **options)
            pick = result["recommendation"]
            tier = None if not pick else FAMILY.get(pick.get("family")) or tiers.get(pick.get("model"))
            rows.append(dict(id=task["id"], pick=pick and (pick.get("family") or pick.get("model")), tier=tier,
                             acceptable=tier in task["acceptable_tiers"].split("|") if tier else None,
                             reason=result["reason_code"], tools=result["tools"], demand=result["demand"]))
        picked = [row for row in rows if row["pick"]]
        report[name] = dict(tasks=len(rows), with_pick=len(picked),
                            acceptable=sum(bool(row["acceptable"]) for row in picked),
                            unknown_tier=sum(row["tier"] is None for row in picked), rows=rows)
    Path(out).write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n")
    for name, numbers in report.items():
        print(name, {k: v for k, v in numbers.items() if k != "rows"})


if __name__ == "__main__":
    main(Path(sys.argv[1]).resolve(), Path(sys.argv[2]).resolve(), *sys.argv[3:4])
