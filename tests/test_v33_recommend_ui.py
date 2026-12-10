"""V3.3 Recommend page (spec 4.1), result (4.2), connect tip (4.5) and next-visit feedback."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tests.v35_fixtures import access

APP = str(Path(__file__).resolve().parents[1] / "app.py")
W1_TASK = "帮我把这段英文邮件改得更礼貌，并翻译成中文"
BANNED = ("历史基准", "证据", "游标")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def new_session(path, monkeypatch, lang="zh"):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    monkeypatch.setenv("ROUTER_LANG", lang)
    return run(AppTest.from_file(APP, default_timeout=120))


@pytest.fixture
def home(tmp_path, monkeypatch):
    access(tmp_path / "history.sqlite", subs=("claude-pro",), free=("chatgpt-free",))
    at = new_session(tmp_path / "history.sqlite", monkeypatch)
    at.db_path = tmp_path / "history.sqlite"
    return at


def primary_buttons(at):
    return [b for b in at.button if b.proto.type == "primary"]


def text_of(at):
    parts = [m.value for m in at.markdown] + [c.value for c in at.caption] + [b.label for b in at.button]
    parts += [h.value for h in at.title] + [h.value for h in at.subheader] + [e.label for e in at.expander]
    parts += [w.value for w in at.warning] + [e.value for e in at.error] + [i.value for i in at.info]
    return "\n".join(str(p) for p in parts)


def html_of(at):
    return "\n".join(str(node.proto.body) for node in at.get("html"))


def recommend(at, task=W1_TASK):
    at.text_area(key="quick_task").set_value(task)
    run(at)
    next(b for b in at.button if b.label == "推荐模型").click()
    return run(at)


def test_home_has_title_field_examples_priority_and_one_primary_button(home):
    assert home.title[0].value == "帮你挑一个合适又不浪费的 AI 模型"
    assert home.text_area(key="quick_task").label == "你想让 AI 帮你做什么？"
    assert [b.label for b in primary_buttons(home)] == ["推荐模型"]
    assert home.button_group(key="quick_example") is not None
    assert home.button_group(key="quick_priority").value == "Balanced"
    assert "第一次使用" not in text_of(home), "the onboarding card is gone (W2)"


def test_example_fills_the_task(home):
    home.button_group(key="quick_example").set_value("email")
    run(home)
    assert "教授" in home.text_area(key="quick_task").value


def test_empty_task_says_what_to_do(home):
    next(b for b in home.button if b.label == "推荐模型").click()
    run(home)
    assert [e.value for e in home.error] == ["先写一句你要做的事"]
    assert "quick_result" not in home.session_state


def test_result_names_a_current_model_without_jargon(home):
    recommend(home)
    pick = home.session_state["quick_result"][1]["recommendation"]
    assert pick["plan"] == "claude-pro" and pick["family"] in {"Opus", "Sonnet", "Haiku"}
    card = html_of(home)
    assert pick["label"] in card and "把握：" in text_of(home) and "推荐使用" in card
    assert "厂商自己的套餐说明" in text_of(home), "the card says what the recommendation rests on"
    everything = text_of(home) + card
    for word in BANNED:
        assert word not in everything, word
    assert [b.label for b in primary_buttons(home)] == ["推荐模型"], "the result's one primary action is the copy component"


def test_choose_an_alternative_replaces_the_pick(home):
    recommend(home)
    first = home.session_state["quick_result"][1]
    other = first["alternatives"][0]
    next(b for b in home.button if b.key == f"choose-{other['entry_id']}").click()
    run(home)
    assert home.session_state["quick_result"][1]["recommendation"]["entry_id"] == other["entry_id"]
    assert other["label"] in html_of(home)


def test_changing_the_task_type_recommends_again(home):
    recommend(home)
    home.selectbox(key="quick_category").set_value("math")
    run(home)
    assert home.session_state["quick_result"][1]["category"] == "math"


def test_connect_tip_appears_after_the_first_result_and_can_be_closed(home):
    assert "连接浏览器" not in [b.label for b in home.button]
    recommend(home)
    assert "连接浏览器" in [b.label for b in home.button]
    next(b for b in home.button if b.label == "关闭").click()
    run(home)
    assert "连接浏览器" not in [b.label for b in home.button]


def test_recommendation_is_saved_and_asked_about_next_visit(home, tmp_path, monkeypatch):
    recommend(home)
    pick = home.session_state["quick_result"][1]["recommendation"]
    assert not any("效果怎么样" in m.value for m in home.markdown), "not asked in the same visit"
    later = new_session(home.db_path, monkeypatch)
    assert any("效果怎么样" in m.value and pick["label"] in m.value for m in later.markdown)
    next(b for b in later.button if b.label == "好").click()
    run(later)
    with closing(sqlite3.connect(home.db_path)) as db:
        assert db.execute("SELECT value FROM entry_feedback WHERE dimension='outcome'").fetchall() == [("good",)]
        assert db.execute("SELECT model_used FROM history").fetchall() == [], "web family feedback does not train API models"
    again = new_session(home.db_path, monkeypatch)
    assert not any("效果怎么样" in m.value for m in again.markdown), "asked once"


def test_english_interface(tmp_path, monkeypatch):
    at = new_session(tmp_path / "en.sqlite", monkeypatch, lang="en")
    assert at.title[0].value == "Pick an AI model that fits the task and the budget"
    assert [b.label for b in primary_buttons(at)] == ["Recommend a model"]


def test_a_failed_recommendation_says_why(home, monkeypatch):
    import src.ui.recommend as page

    def broken(*args, **kwargs):
        raise ValueError("Enter one task, up to 6,000 characters.")
    monkeypatch.setattr(page, "recommend_entry", broken)
    recommend(home)
    assert len(home.error) == 1, "the error is shown, not swallowed"
    assert "quick_result" not in home.session_state


def test_card_says_when_a_configured_quota_changed_the_pick(home):
    from datetime import datetime, timezone
    from src.collectors.base import database, store
    from src.plan import save_plan
    from src.state import load_registry

    access(home.db_path, subs=("claude-pro",))
    model = "claude-sonnet-5-5"
    name = load_registry().loc[model, "display_name"]
    save_plan(home.db_path, plan="both", monthly_budget=1.0,
              quotas={"rows": [{"model": name, "messages": 1, "hours": 5}]})
    with database(home.db_path) as db:
        store(db, "Browser Claude", [dict(source_event_id="observed-1", timestamp=datetime.now(timezone.utc).isoformat(),
                                          model_id=model, token_measurement="estimated")])
    recommend(home, "Write a Python function that sums sales by month, grouped by region.")
    assert "5 小时" in text_of(home)
    result = home.session_state["quick_result"][1]
    assert all(row["family"] != "Sonnet" for row in [result["recommendation"], *result["alternatives"]])
