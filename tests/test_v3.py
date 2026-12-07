import json
from concurrent.futures import ThreadPoolExecutor
from http.server import HTTPServer
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from src.collectors import claude_code, codex
from src.collectors.base import database, store, sync_source
from src.collectors.browser_bridge import handler_for
from src.decisions import link_execution, migrate_decisions, save_recommendation
from src.demo import sample_usage
from src.model_updates.catalog import MODEL_ID, check, parse_official

SOURCE = f"""# Model
- Default snapshot: `{MODEL_ID}`
- 400,000 context window
- Maximum input tokens: 272,000
- 128,000 max output tokens
## Pricing
| Input | $0.75 | 1M tokens |
| Cached input | $0.075 | 1M tokens |
| Output | $4.5 | 1M tokens |
"""


def test_versioned_prices_keep_last_verified_on_parse_failure(tmp_path):
    with database(tmp_path / "index.sqlite") as db:
        assert check(db, lambda: SOURCE) == "verified"
        assert check(db, lambda: SOURCE.replace(MODEL_ID, "different")).startswith("stale:")
        assert db.execute("SELECT count(*) FROM catalog_checks WHERE status='verified'").fetchone()[0] == 1
    result = parse_official(SOURCE)
    assert result["cached_input_usd_per_million"] == 0.075
    assert result["price_max_input_tokens"] == 272000


def test_browser_bridge_local_auth_and_dedup(tmp_path):
    db_path = tmp_path / "web.sqlite"
    identifier = "a" * 32
    token = "test-code"
    payload = dict(provider="ChatGPT", source_event_id="d"*64, session_id="a"*64,
                   task_category="code", timestamp="2026-12-07T12:00:00Z", input_tokens=20,
                   output_tokens=40, total_tokens=60, displayed_model="UI alias")
    with HTTPServer(("127.0.0.1", 0), handler_for(db_path, identifier, token)) as server:
        def post(data, credentials=token, origin=f"chrome-extension://{identifier}"):
            request = Request(f"http://127.0.0.1:{server.server_port}/events", data=json.dumps(data).encode(),
                              headers={"Origin":origin, "Authorization":f"Bearer {credentials}",
                                       "Content-Type":"application/json"})
            with urlopen(request, timeout=3) as response:
                return json.load(response)
        with ThreadPoolExecutor(1) as thread:
            thread.submit(server.serve_forever)
            try:
                for value in [dict(credentials="wrong"),dict(origin="https://example.test")]:
                    with pytest.raises(HTTPError) as rejected:
                        post(payload, **value)
                    assert rejected.value.code == 403
                with pytest.raises(HTTPError) as rejected:
                    post(dict(payload, raw_text="disallowed"))
                assert rejected.value.code == 400
                assert post(payload)["imported"] == 1
                assert post(payload)["imported"] == 0
            finally:
                server.shutdown()
    with database(db_path) as db:
        row = db.execute("SELECT * FROM usage_events").fetchone()
        assert row["token_measurement"] == "estimated"
        assert row["model_id"] is None
        assert row["total_tokens"] == 60


def test_partial_tail_and_append_preserve_codex_context(tmp_path):
    fixture = Path("demo/fixtures/codex.jsonl").read_bytes().splitlines(keepends=True)
    log = tmp_path / "codex.jsonl"
    log.write_bytes(b"".join(fixture[:2]) + fixture[2][:40])
    with database(tmp_path / "sync.sqlite") as db:
        db.execute("INSERT INTO data_sources(source,path,enabled) VALUES ('Codex',?,1)", (str(log),))
        assert sync_source(db, "Codex", codex.records) == 0
        with log.open("ab") as handle:
            handle.write(fixture[2][40:])
        assert sync_source(db, "Codex", codex.records) == 1
        assert sync_source(db, "Codex", codex.records) == 0
        row = db.execute("SELECT * FROM usage_events").fetchone()
        assert row["model_id"] == "gpt-5.4-mini-2026-03-17"
        assert row["reasoning_mode"] == "medium"
        db.execute("DELETE FROM usage_events")
        db.execute("DELETE FROM log_cursors")
        assert sync_source(db, "Codex", codex.records) == 0


def test_opt_in_task_features_do_not_save_prompt():
    prompt = b'{"type":"user","message":{"content":"debug SQL secret sample"}}\n'
    assistant = Path("demo/fixtures/claude.jsonl").read_bytes()
    filename = Path("fictional.jsonl")
    loose, = claude_code.records(prompt + assistant, filename)
    learned, = claude_code.records(prompt + assistant, filename, {}, True)
    assert loose["derived"] == {}
    assert learned["task_category"] == "code"
    assert "secret sample" not in json.dumps(learned)


def test_execution_remains_assigned_to_actual_model(tmp_path):
    path = tmp_path / "synthetic.sqlite"
    assert sample_usage(path) == 2
    assert sample_usage(path) == 0
    with database(path) as db:
        migrate_decisions(db)
        task = save_recommendation(db, "code", "standard", 16, "recommended-only", .01, .7, "test", None)
        event = db.execute("SELECT event_id FROM usage_events WHERE model_id='claude-sonnet-5-5'").fetchone()[0]
        link_execution(db, event, task)
        with pytest.raises(ValueError):
            link_execution(db, event, task)
        rows = db.execute("SELECT model_id,recommended_model FROM usage_events "
                          "JOIN recommendations USING(task_id)").fetchone()
        assert tuple(rows) == ("claude-sonnet-5-5", "recommended-only")


def test_snapshot_runs_real_prompt_predictions():
    from src.ml.prediction import PromptPredictor

    predictor = PromptPredictor()
    categories, quality, costs = predictor.predict(["Debug a Python function", "Explain conditional probability"])
    assert len(categories) == 2 and quality.shape == costs.shape == (2,11)
    assert (quality >= 0).all() and (quality <= 1).all()
    assert (costs >= 0).all() and (costs[0] != costs[1]).any()
