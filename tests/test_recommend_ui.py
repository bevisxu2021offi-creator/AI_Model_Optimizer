"""The main path: describe a task → get a recommendation → rate it, plus the no-result retries."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def click(at, text):
    button = next(b for b in at.button if b.label == text)
    button.click()
    return run(at)


def card_title(at):
    return [m.value for m in at.markdown if m.value.startswith("## ")]


@pytest.fixture
def home(tmp_path, monkeypatch):
    path = tmp_path / "history.sqlite"
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    at = run(AppTest.from_file(APP, default_timeout=120))
    at.db_path = path
    return at


def test_first_visit_gets_a_recommendation_in_two_clicks(home):
    assert any("First time here?" in m.value for m in home.markdown), "onboarding tip is shown but not blocking"
    click(home, "Write an email")           # click 1: example fills the task
    assert "professor" in home.text_area(key="quick_task").value
    click(home, "Recommend")                # click 2
    assert card_title(home), [w.value for w in home.warning]
    assert any(b.label == "Good" for b in home.button)


def test_skip_dismisses_onboarding_in_one_click(home):
    click(home, "Skip setup")
    assert not any("First time here?" in m.value for m in home.markdown)


def test_one_click_rating_is_saved(home):
    click(home, "Write an email")
    click(home, "Recommend")
    click(home, "Good")
    assert any("Result saved" in s.value for s in home.success)
    with closing(sqlite3.connect(home.db_path)) as db:
        assert db.execute("SELECT quality_score FROM history").fetchall() == [(1.0,)]


def test_no_result_explains_and_retry_relaxes_the_budget(home):
    click(home, "Write an email")
    home.number_input(key="quick_budget").set_value(0.0)
    click(home, "Recommend")
    assert not card_title(home)
    assert any("Budget too low" in w.value for w in home.warning)
    retry = next(b.label for b in home.button if b.label.startswith("Raise budget"))
    click(home, retry)
    assert home.number_input(key="quick_budget").value == 0.05
    assert card_title(home)


def test_quality_retry_lowers_the_bar(home):
    click(home, "Write an email")
    home.slider(key="quick_floor").set_value(0.99)
    click(home, "Recommend")
    assert any("Quality bar too high" in w.value for w in home.warning)
    click(home, next(b.label for b in home.button if b.label.startswith("Lower quality bar")))
    assert home.slider(key="quick_floor").value == 0.40


def test_changing_the_category_recommends_again(home):
    click(home, "Write an email")
    click(home, "Recommend")
    home.selectbox(key="quick_category").set_value("math")
    run(home)
    assert home.session_state["quick_result"][2]["category"] == "math"
    assert home.selectbox(key="quick_category").value == "math"
