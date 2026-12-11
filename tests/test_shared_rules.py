"""The app and the Chrome extension classify tasks and estimate tokens the same way (shared/*.json)."""
import csv
import json
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

from src.classifier import classify, classify_rules
from src.tokens import METHOD, estimate_tokens

ROOT = Path(__file__).resolve().parents[1]
FIXTURES = ROOT / "tests/fixtures"
SAMPLES = list(csv.DictReader((FIXTURES / "shared_samples.csv").open(encoding="utf-8")))
EVERY_TEXT = [row["text"] for row in SAMPLES] + [
    row["text"] for name in ("category_cases", "category_holdout", "category_blind")
    for row in csv.DictReader((FIXTURES / f"{name}.csv").open(encoding="utf-8"))]


def test_extension_copy_of_the_shared_data_is_up_to_date():
    check = subprocess.run([sys.executable, "scripts/sync_shared.py", "--check"], cwd=ROOT)
    assert check.returncode == 0, "run: python scripts/sync_shared.py"


@pytest.fixture(scope="module")
def javascript():
    node = shutil.which("node")
    if not node:
        pytest.skip("Node.js is needed to run the extension rules: install Node.js 20+ (https://nodejs.org) and rerun")
    output = subprocess.run([node, str(ROOT / "tests/js/run_shared.js")], input=json.dumps(EVERY_TEXT),
                            capture_output=True, text=True, check=True).stdout
    data = json.loads(output)
    return data["method"], dict(zip(EVERY_TEXT, data["results"]))


def test_python_and_javascript_agree_on_the_20_samples_and_every_fixture(javascript):
    method, results = javascript
    assert len(SAMPLES) == 20 and method == METHOD
    disagreements = []
    for text in EVERY_TEXT:
        category, confidence, kind = classify_rules(text)
        js_category, js_confidence, js_kind = results[text]["category"]
        if (category, kind) != (js_category, js_kind) or abs(confidence - js_confidence) > 0.011:
            disagreements.append((text, (category, confidence, kind), results[text]["category"]))
        if estimate_tokens(text) != results[text]["tokens"]:
            disagreements.append((text, estimate_tokens(text), results[text]["tokens"]))
    assert disagreements == []


def test_full_classifier_uses_the_shared_rules_first():
    for text in EVERY_TEXT:
        category, confidence, kind = classify_rules(text)
        if kind == "rules":
            assert classify(text) == (category, confidence, "rules")


def mape(column, estimate):
    return sum(abs(estimate(row["text"]) - int(row[column])) / int(row[column]) for row in SAMPLES) / len(SAMPLES)


def test_token_estimate_is_closer_to_tiktoken_than_bytes_over_four():
    old = lambda text: -(-len(text.encode()) // 4)  # noqa: E731  the extension's previous estimate
    assert mape("o200k_base", estimate_tokens) <= 0.15          # measured 12.8%
    assert mape("o200k_base", estimate_tokens) < mape("o200k_base", old)   # 17.5%
    assert mape("cl100k_base", estimate_tokens) < mape("cl100k_base", old)  # 18.8% vs 25.9%


def test_mixed_chinese_and_english_code_questions_are_code():
    for text in ("用python写一个爬虫", "这个SQL查询怎么优化", "帮我debug这段代码"):
        assert classify_rules(text)[0] == "code"


def _bridge_post(tmp_path, payload):
    from concurrent.futures import ThreadPoolExecutor
    from http.server import HTTPServer
    from urllib.error import HTTPError
    from urllib.request import Request, urlopen

    from src.collectors.browser_bridge import handler_for
    identifier, token = "a" * 32, "test-code"
    with HTTPServer(("127.0.0.1", 0), handler_for(tmp_path / "web.sqlite", identifier, token)) as server, \
            ThreadPoolExecutor(1) as thread:
        thread.submit(server.serve_forever)
        try:
            request = Request(f"http://127.0.0.1:{server.server_port}/events", data=json.dumps(payload).encode(),
                              headers={"Origin": f"chrome-extension://{identifier}",
                                       "Authorization": f"Bearer {token}", "Content-Type": "application/json"})
            try:
                with urlopen(request, timeout=3) as response:
                    return response.status
            except HTTPError as problem:
                return problem.code
        finally:
            server.shutdown()


EVENT = dict(provider="ChatGPT", source_event_id="d" * 64, session_id="a" * 64, task_category="code",
             timestamp="2026-12-08T12:00:00Z", input_tokens=20, output_tokens=40, total_tokens=60)


def test_bridge_stores_the_token_estimate_method(tmp_path):
    from src.collectors.base import database
    assert _bridge_post(tmp_path, dict(EVENT, token_estimate_method=METHOD)) == 200
    with database(tmp_path / "web.sqlite") as db:
        row = db.execute("SELECT token_measurement, token_estimate_method FROM usage_events").fetchone()
    assert tuple(row) == ("estimated", METHOD)


def test_bridge_rejects_a_malformed_method_and_accepts_older_extensions(tmp_path):
    assert _bridge_post(tmp_path, dict(EVENT, token_estimate_method="<script>")) == 400
    assert _bridge_post(tmp_path, EVENT) == 200   # an extension without the field still syncs


def test_existing_databases_gain_the_column(tmp_path):
    import sqlite3
    from contextlib import closing

    from src.collectors.base import database
    path = tmp_path / "old.sqlite"
    with closing(sqlite3.connect(path)) as db, db:
        db.execute("CREATE TABLE usage_events (event_id INTEGER PRIMARY KEY, source TEXT NOT NULL, "
                   "source_event_id TEXT NOT NULL, timestamp TEXT, token_measurement TEXT, "
                   "UNIQUE(source, source_event_id))")
        db.execute("INSERT INTO usage_events(source, source_event_id, timestamp) VALUES('x', 'y', 'z')")
    with database(path) as db:
        columns = {row[1] for row in db.execute("PRAGMA table_info(usage_events)")}
        assert "token_estimate_method" in columns
        assert db.execute("SELECT COUNT(*) FROM usage_events").fetchone()[0] == 1


def test_app_input_estimates_use_the_shared_token_estimate():
    """The recommendation and routing pages size the prompt with the same estimate the extension records."""
    import inspect
    from src import quick_recommend
    from src.pages import routing
    for module in (quick_recommend, routing):
        source = inspect.getsource(module)
        assert "estimate_tokens(" in source, module.__name__
        assert ".encode()) + 3) // 4" not in source, module.__name__
