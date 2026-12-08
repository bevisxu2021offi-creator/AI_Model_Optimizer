"""The main path in English: describe a task → get a current model in two clicks, plus edge cases.

V3.3 removed the onboarding card (W2), the historical-benchmark card (W1), the in-card rating (now asked on the
next visit) and the retry buttons (a tight limit now still recommends and says which limit was not met).
"""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.state import load_registry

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


def test_first_visit_gets_a_current_model_in_two_clicks(home):
    home.button_group(key="quick_example").set_value("email")   # click 1: example fills the task
    run(home)
    assert "professor" in home.text_area(key="quick_task").value
    click(home, "Recommend a model")                             # click 2
    assert pick(home)["model"] in load_registry().index
    assert cards(home) and "Recommended" in cards(home)[0]


def test_tight_budget_still_recommends_and_names_the_limit(home):
    home.text_area(key="quick_task").set_value("Write an email to my professor")
    home.number_input(key="quick_budget").set_value(0.0)
    run(home)
    click(home, "Recommend a model")
    assert pick(home) is not None
    assert "No model fits" in cards(home)[0]


def test_priority_changes_the_pick(home):
    home.text_area(key="quick_task").set_value("Write an email to my professor")
    home.button_group(key="quick_priority").set_value("Lowest Cost")
    run(home)
    click(home, "Recommend a model")
    cheapest = pick(home)
    home.button_group(key="quick_priority").set_value("Best Quality")
    run(home)
    click(home, "Recommend a model")
    assert pick(home)["cost"] > cheapest["cost"]


def test_chinese_examples_get_recommendations(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "zh.sqlite"))
    monkeypatch.delenv("ROUTER_LANG")
    at = run(AppTest.from_file(APP, default_timeout=120))
    for example, category in [("email", "general"), ("math", "math"), ("code", "code")]:
        at.button_group(key="quick_example").set_value(example)
        run(at)
        click(at, "推荐模型")
        assert pick(at)["model"] in load_registry().index
        assert at.selectbox(key="quick_category").value == category
