"""In-place upgrade from data written by the V3.4 code itself (spec 1.1), not a hand-built database.

    python QA/v3_5_upgrade.py --v34 /path/to/v3.4.0-worktree --out experiments/...

1. In a fresh data folder, the V3.4 checkout writes a plan, ratings, imported usage, an approved browser pairing,
   and one recommendation through its own Streamlit page.
2. The V3.5 code in this checkout opens the same folder twice. Every V3.4 table must keep its rows, and V3.5
   must read the plan, pairing and usage; a recommendation then needs the entry question answered first.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]

SEED = r'''
import json, os, sys
from datetime import datetime, timezone
from streamlit.testing.v1 import AppTest
from src.paths import history_path
from src.plan import save_plan
from src.state import save_ratings
from src.collectors.base import database, store
from src.browser_pairing import request_pairing, decide, pair_status
from src.extension_id import EXTENSION_ID

path = history_path()
save_plan(path, plan="both", monthly_budget=20.0, subscriptions=["claude-pro", "chatgpt-free"],
          api_vendors=["OpenAI"], quotas={"rows": [{"model": "Claude Sonnet 5.5", "messages": 40, "hours": 5}]})
save_ratings(path, [("code", "claude-sonnet-5-5", 1.0), ("writing", "gpt-6-luna", 0.5)])
with database(path) as db:
    store(db, "ChatGPT export", [dict(source_event_id="v34-a", session_id="s1", timestamp="2026-12-01T10:00:00Z",
                                      model_id="gpt-6-luna", input_tokens=120, output_tokens=300, total_tokens=420,
                                      token_measurement="estimated")])
    store(db, "OpenAI API", [dict(source_event_id="v34-b", session_id="s2", timestamp="2026-12-02T10:00:00Z",
                                  model_id="gpt-6.2-sol", environment="API", input_tokens=900, output_tokens=1500,
                                  total_tokens=2400, actual_cost=0.04, cost_measurement="billed",
                                  token_measurement="measured")])
request = request_pairing(path, EXTENSION_ID)
decide(path, request["request_id"] if isinstance(request, dict) else request, True)
at = AppTest.from_file(os.path.join(os.getcwd(), "app.py"), default_timeout=120)
at.run()
at.text_area(key="quick_task").set_value("Write a Python function that sums sales by month.")
at.run()
next(b for b in at.button if b.label in ("Recommend a model", "推荐模型")).click()
at.run()
assert not at.exception, [e.value for e in at.exception]
print(json.dumps({"seeded": str(path), "v34_pick": at.session_state["quick_result"][1]["recommendation"]["model"]}))
'''

CHECK = r'''
import json, os
from streamlit.testing.v1 import AppTest
from src.paths import history_path
from src.plan import get_plan
from src.browser_pairing import pairing
from src.entry_recommend import recommend_entry
from src.collectors.base import database

path = history_path()
plan = get_plan(path)
assert plan["plan"] == "both" and plan["monthly_budget"] == 20.0
assert plan["subscriptions"] == ["claude-pro", "chatgpt-free"] and plan["api_vendors"] == ["OpenAI"]
assert plan["quotas"]["rows"][0]["model"] == "Claude Sonnet 5.5"
assert plan["access_config"]["configured"] is False, "V3.5 asks the entry questions once"
assert pairing(path) and pairing(path)[1]
unconfigured = recommend_entry(path, "Write a Python function that sums sales by month.")
assert unconfigured["recommendation"] is None and unconfigured["reason_code"] == "setup"
at = AppTest.from_file(os.path.join(os.getcwd(), "app.py"), default_timeout=120)
at.run()
from src.frame import FILES
for page in ("Settings", "My Usage"):
    at.switch_page(FILES[page])
    at.run()
    assert not at.exception, (page, [e.value for e in at.exception])
at.switch_page(FILES["Settings"])
at.run()
free = next(m for m in at.multiselect if m.key == "v35-free")
with database(path) as db:
    usage = db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0]
    history = db.execute("SELECT COUNT(*) FROM history").fetchone()[0]
print(json.dumps({"plan_kept": True, "pairing_kept": True, "usage_events": usage, "history_rows": history,
                  "settings_prefill_free_entries": free.value, "reason_without_entry_answers": unconfigured["reason_code"]}))
'''


ROLLBACK = r'''
import json, os
from streamlit.testing.v1 import AppTest
from src.paths import history_path
from src.plan import get_plan
path = history_path()
plan = get_plan(path)
at = AppTest.from_file(os.path.join(os.getcwd(), "app.py"), default_timeout=120)
at.run()
at.text_area(key="quick_task").set_value("Write a Python function that sums sales by month.")
at.run()
next(b for b in at.button if b.label in ("Recommend a model", "推荐模型")).click()
at.run()
assert not at.exception, [e.value for e in at.exception]
print(json.dumps({"v34_reads_after_v35": True, "plan": plan["plan"], "subscriptions": plan["subscriptions"],
                  "v34_pick": at.session_state["quick_result"][1]["recommendation"]["model"]}))
'''


def tables(path):
    """{table: sha256 of its rows in a stable order} for every table that exists."""
    with sqlite3.connect(path) as db:
        names = [row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name")]
        out = {}
        for name in names:
            rows = db.execute(f'SELECT * FROM "{name}"').fetchall()
            out[name] = {"rows": len(rows),
                         "sha256": hashlib.sha256(json.dumps(sorted(map(repr, rows))).encode()).hexdigest()}
    return out


def run(code, cwd, env):
    done = subprocess.run([sys.executable, "-c", code], cwd=cwd, env=env, capture_output=True, text=True, timeout=300)
    if done.returncode:
        raise SystemExit(f"{cwd} failed:\n{done.stdout[-3000:]}\n{done.stderr[-3000:]}")
    return json.loads(done.stdout.strip().splitlines()[-1])


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--v34", type=Path, required=True)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    args.out.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix="aopt-upgrade-") as temp:
        data = Path(temp) / "data"
        env = {**os.environ, "ROUTER_DATA_DIR": str(data), "ROUTER_EMBEDDINGS": "0", "ROUTER_LANG": "en",
               "PYTHON_KEYRING_BACKEND": "keyring.backends.fail.Keyring", "PYTHONPATH": ""}
        for name in ("ROUTER_HISTORY_PATH", "ROUTER_CATALOG_DIR", "ROUTER_DEMO", "ROUTER_HOSTED"):
            env.pop(name, None)
        seeded = run(SEED, args.v34.resolve(), env)
        db = Path(seeded["seeded"])
        before = tables(db)
        first = run(CHECK, ROOT, env)
        middle = tables(db)
        second = run(CHECK, ROOT, env)
        after = tables(db)
        rollback = run(ROLLBACK, args.v34.resolve(), env)   # the original data stays usable by V3.4
        changed = sorted(name for name in before if before[name] != after.get(name))
        repeat = sorted(name for name in middle if middle[name] != after.get(name))
        report = {"v34_commit": subprocess.run(["git", "-C", str(args.v34), "rev-parse", "HEAD"], capture_output=True,
                                               text=True).stdout.strip(),
                  "v34_seed": seeded, "v35_first_open": first, "v35_second_open": second,
                  "v34_after_v35": rollback,
                  "v34_tables": sorted(before), "added_by_v35": sorted(set(after) - set(before)),
                  "v34_tables_changed": changed, "changed_between_v35_opens": repeat}
        (args.out / "upgrade.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n")
        print(json.dumps(report, indent=2, ensure_ascii=False))
        assert not changed, changed
        assert first == second


if __name__ == "__main__":
    main()
