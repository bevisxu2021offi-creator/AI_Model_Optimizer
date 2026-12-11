"""Every case in shared/route_cases.json, run through the Python app and the Chrome extension rules (D2)."""
import json
import shutil
import subprocess
from datetime import date, timedelta
from pathlib import Path

import pytest

from src.classifier import classify_rules
from src.entry_recommend import recommend_entry
from src.plan import get_plan, save_plan
from src import web_ratings
from src.task_analyzer import demand, required_tools
from tests.v35_fixtures import access

ROOT = Path(__file__).resolve().parents[1]
CASES = json.loads((ROOT / "shared/route_cases.json").read_text(encoding="utf-8"))
JS = """
for (const file of ['shared_data','classify','entry_routes']) require('./extensions/chrome/' + file + '.js');
const {tasks, routes} = JSON.parse(require('fs').readFileSync(0, 'utf8'));
const c = optimizerClassify;
process.stdout.write(JSON.stringify({
  tasks: tasks.map(task => ({tools: c.requiredTools(task), demand: c.demand(task, c.classifyRules(task)[0])})),
  routes: routes.map(([input, settings]) => optimizerEntryRoutes.route(input, settings)),
}));
"""


def label(case):
    return f"{case['issue']}: {case.get('task') or case['input']['task']}"[:70]


def configured(tmp_path, case):
    path = tmp_path / "settings.sqlite"
    access(path, subs=case["settings"].get("subs", ()), free=case["settings"].get("free", ()))
    if "strongest" in case["settings"]:
        save_plan(path, strongest=case["settings"]["strongest"])
    if ratings(case):
        with web_ratings.database(path) as db:
            web_ratings._schema(db)
            db.executemany("INSERT INTO web_ratings VALUES (?,?,?,?,?)",
                           [(r["day"], "claude.ai", r["model"], r["category"], int(r["good"])) for r in ratings(case)])
    return path


def ratings(case):
    """P7: the person's own ratings for a case, dated from today."""
    return [{**{k: v for k, v in item.items() if k != "days_ago"},
             "day": (date.today() - timedelta(days=item["days_ago"])).isoformat()}
            for item in case["settings"].get("ratings", ())]


def check_task(case, tools, level):
    if "tools" in case:
        assert sorted(tools) == sorted(case["tools"]), label(case)
    if "demand" in case:
        assert level == case["demand"], label(case)


def check_route(case, result):
    pick = result["recommendation"]
    assert pick, label(case)
    for key in ("model", "family"):
        if key in case["expect"]:
            assert pick[key] == case["expect"][key], label(case)
    assert result["vs_current"] == case["expect"]["vs_current"], label(case)
    if "tier" in case["expect"]:   # U19: the "lighter / spared" note belongs to the pick only when it is lighter
        assert pick["tier"] == case["expect"]["tier"], label(case)
    if "ratings" in case["expect"]:   # P7: how many of the person's ratings went into the pick
        assert pick["ratings"] == case["expect"]["ratings"], label(case)
    if "options" in case["expect"]:   # U16: which sites are offered, and why another site is
        options = [[row["host"], row.get("elsewhere")] for row in [pick, *result["alternatives"]]]
        assert options == case["expect"]["options"], label(case)


@pytest.mark.parametrize("case", CASES["tasks"], ids=label)
def test_python_task_rules(case):
    check_task(case, required_tools(case["task"]), demand(case["task"], classify_rules(case["task"])[0]))


@pytest.mark.parametrize("case", CASES["routes"], ids=label)
def test_python_routes(tmp_path, case):
    check_route(case, recommend_entry(configured(tmp_path, case), **case["input"], api=False))


def test_javascript_runs_the_same_cases(tmp_path):
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is needed to run the extension rules: install Node.js 20+ (https://nodejs.org) and rerun (the Python half of these cases still ran)")
    routes = []
    for index, case in enumerate(CASES["routes"]):
        (tmp_path / str(index)).mkdir()
        routes.append([case["input"], {**get_plan(configured(tmp_path / str(index), case)), "ratings": ratings(case)}])
    payload = json.dumps({"tasks": [case["task"] for case in CASES["tasks"]], "routes": routes})
    output = json.loads(subprocess.run([node, "-e", JS], cwd=ROOT, input=payload, check=True, text=True,
                                       capture_output=True).stdout)
    failures = []
    for case, result in zip(CASES["tasks"], output["tasks"], strict=True):
        try:
            check_task(case, result["tools"], result["demand"])
        except AssertionError as problem:
            failures.append(str(problem))
    for case, result in zip(CASES["routes"], output["routes"], strict=True):
        try:
            check_route(case, result)
        except (AssertionError, KeyError) as problem:
            failures.append(f"{label(case)} ({problem!r})")
    assert not failures, "JavaScript differs:\n" + "\n".join(failures)
