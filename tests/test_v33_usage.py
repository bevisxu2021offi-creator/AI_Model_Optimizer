"""Usage page (spec 4.3): spend split by trust, budget left, month-end pace, source labels, empty state."""
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd
import pytest
from streamlit.testing.v1 import AppTest

from src.collectors.base import database, store
from src.state import load_registry

APP = str(Path(__file__).resolve().parents[1] / "app.py")
NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)


def frame(*rows):
    columns = ["timestamp", "source", "model_id", "token_measurement", "input_tokens", "output_tokens",
               "cached_input_tokens", "total_tokens", "actual_cost", "estimated_cost"]
    return pd.DataFrame([dict(zip(columns, row)) for row in rows], columns=columns)


def test_trust_labels():
    from src.usage_summary import trust
    assert trust({"source": "Codex", "token_measurement": "measured"}) == "measured"
    assert trust({"source": "Browser ChatGPT", "token_measurement": "estimated"}) == "estimated"
    assert trust({"source": "Metadata import", "token_measurement": "measured"}) == "manual"


def test_spend_keeps_billed_and_estimated_apart_and_counts_unpriced():
    from src.usage_summary import spend
    registry = load_registry()
    model = "gpt-5.4-mini-2026-03-17"
    data = frame(("2026-12-01T00:00Z", "API", model, "measured", 1000, 1000, 0, 2000, 0.5, None),
                 ("2026-12-02T00:00Z", "Codex", model, "measured", 1_000_000, 0, 0, 1_000_000, None, None),
                 ("2026-12-03T00:00Z", "Browser ChatGPT", "GPT-5.4", "estimated", 10, 10, None, 20, None, None))
    result = spend(data, registry)
    assert result["actual"] == pytest.approx(0.5)
    assert result["estimated"] == pytest.approx(registry.loc[model, "input_usd_per_million"])
    assert result["unpriced"] == 1


def test_month_pace_projects_to_month_end():
    from src.usage_summary import month_pace
    assert month_pace(10.0, NOW) == pytest.approx(10.0 / 9.5 * 31)   # 9.5 days into a 31-day month


def test_this_month_window():
    from src.usage_report import window
    data = frame(("2026-11-30T12:00Z", "x", None, None, None, None, None, None, None, None),
                 ("2026-12-05T12:00Z", "x", None, None, None, None, None, None, None, None))
    assert len(window(data, "This month", now=NOW)) == 1


def _app(path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    from src.frame import FILES
    at.switch_page(FILES["My Usage"])
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_empty_usage_invites_three_actions(tmp_path, monkeypatch):
    at = _app(tmp_path / "h.sqlite", monkeypatch)
    labels = [b.label for b in at.button]
    for label in ("连接浏览器", "导入 ChatGPT / Claude 导出", "发现本机的编程工具"):
        assert label in labels
    primary = [b.label for b in at.button if b.proto.type == "primary"]
    assert primary == ["连接浏览器"]


def test_usage_with_data_shows_cards_and_labels(tmp_path, monkeypatch):
    from src.plan import save_plan
    path = tmp_path / "h.sqlite"
    stamp = datetime.now(timezone.utc).isoformat()
    with database(path) as db:
        store(db, "Codex", [dict(source_event_id="a", timestamp=stamp, model_id="gpt-5.4-mini-2026-03-17",
                                 input_tokens=100000, output_tokens=1000, cached_input_tokens=0, total_tokens=101000,
                                 token_measurement="measured")])
        store(db, "ChatGPT export", [dict(source_event_id="b", timestamp=stamp, model_id="gpt-5-4-mini",
                                          input_tokens=10, output_tokens=10, total_tokens=20,
                                          token_measurement="estimated")])
    save_plan(path, plan="api", monthly_budget=20.0)
    at = _app(path, monkeypatch)
    text = " ".join([m.label for m in at.metric] + [str(m.value) for m in at.metric] + [c.value for c in at.caption]
                    + [m.value for m in at.markdown])
    assert "本月花费" in text and "预算剩余" in text and "$20.00" in text
    assert "按这个节奏" in text
    table = at.dataframe[0].value
    assert set(table["可信度"]) == {"实测", "估算"}


def test_cost_text_shows_bill_then_estimate_then_dash_never_none():
    from src.usage_summary import cost_text
    registry = load_registry()
    model = registry.index[0]
    assert cost_text({"actual_cost": 0.5}, registry) == "$0.5000"
    assert cost_text({"model_id": model, "token_measurement": "measured", "input_tokens": 1_000_000,
                      "output_tokens": 0, "actual_cost": None}, registry).startswith("≈ $")
    assert cost_text({"model_id": "GPT-5.4", "token_measurement": "estimated", "actual_cost": None}, registry) == "—"
