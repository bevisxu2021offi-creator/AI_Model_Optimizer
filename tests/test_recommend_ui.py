"""The main path in English: describe a task → get a current model in two clicks, plus edge cases.

V3.3 removed the onboarding card (W2), the historical-benchmark card (W1), the in-card rating (now asked on the
next visit) and the retry buttons (a tight limit now still recommends and says which limit was not met).
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from tests.v35_fixtures import access, api_access

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def click(at, text):
    next(b for b in at.button if b.label == text).click()
    return run(at)


def pick(at):
    return at.session_state["quick_result"][1]["recommendation"]


def cards(at):
    return [str(node.proto.body) for node in at.get("html") if "aio-result" in str(node.proto.body)]


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "history.sqlite"
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    at = run(AppTest.from_file(APP, default_timeout=120))
    at.db_path = path
    return at


def test_configured_visit_gets_an_entry_in_two_clicks(home):
    access(home.db_path, free=("chatgpt-free",))
    home.button_group(key="quick_example").set_value("email")   # click 1: example fills the task
    run(home)
    assert "professor" in home.text_area(key="quick_task").value
    click(home, "Recommend a model")                             # click 2
    assert pick(home)["plan"] == "chatgpt-free"
    assert cards(home) and "Recommended" in cards(home)[0]


def test_tight_budget_keeps_eligible_free_entry(home):
    access(home.db_path, free=("chatgpt-free",))
    home.text_area(key="quick_task").set_value("Write an email to my professor")
    home.number_input(key="quick_budget").set_value(0.0)
    run(home)
    click(home, "Recommend a model")
    assert pick(home) is not None
    assert pick(home)["cost_upper"] == 0
    assert any("Free" in row.value for row in home.markdown)


def test_priority_respects_authorized_entries(home):
    access(home.db_path, free=("chatgpt-free","google-ai-free"))
    home.text_area(key="quick_task").set_value("Write an email to my professor")
    home.button_group(key="quick_priority").set_value("Lowest Cost")
    run(home)
    click(home, "Recommend a model")
    cheapest = pick(home)
    home.button_group(key="quick_priority").set_value("Best Quality")
    run(home)
    click(home, "Recommend a model")
    assert pick(home)["cost"] == cheapest["cost"] == 0
    assert pick(home)["plan"] in {"chatgpt-free", "google-ai-free"}


def test_chinese_examples_get_recommendations(tmp_path, monkeypatch):
    access(tmp_path / "zh.sqlite", free=("chatgpt-free",))
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "zh.sqlite"))
    monkeypatch.delenv("ROUTER_LANG")
    at = run(AppTest.from_file(APP, default_timeout=120))
    for example, category in [("email", "general"), ("math", "math"), ("code", "code")]:
        at.button_group(key="quick_example").set_value(example)
        run(at)
        click(at, "推荐模型")
        assert pick(at)["plan"] == "chatgpt-free"
        assert at.selectbox(key="quick_category").value == category


def test_unconfigured_and_hard_zero_are_distinct(home):
    """U1: before any answer there is a free pick; a hard zero budget with nothing free is a stated stop."""
    home.text_area(key="quick_task").set_value("Write an email to my professor")
    run(home)
    click(home, "Recommend a model")
    assert pick(home) is not None and not home.warning
    api_access(home.db_path, monthly=0)
    click(home, "Recommend a model")
    assert pick(home) is None and any("over the limit you set" in w.value for w in home.warning)
