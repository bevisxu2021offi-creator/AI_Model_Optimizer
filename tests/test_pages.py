"""Open every page of the real app with Streamlit's test runner and fail on any exception."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def button(at, label):
    return next(b for b in [*at.sidebar.button, *at.button] if b.label == label)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    return AppTest.from_file(APP, default_timeout=120)


MAIN = ["Recommend", "My Usage", "Models", "Settings"]
MORE = ["New Task", "Batch Optimization", "History", "Insights", "Research"]


def test_every_page_opens(app):
    run(app)
    for page in MAIN:
        app.sidebar.radio[0].set_value(page)
        run(app)
        assert app.sidebar.radio[1].value is None
    for page in MORE:
        app.sidebar.radio[1].set_value(page)
        run(app)
        assert app.sidebar.radio[0].value is None
        assert app.subheader


def test_chinese_is_the_default_language(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.delenv("ROUTER_LANG")
    at = run(AppTest.from_file(APP, default_timeout=120))
    assert at.sidebar.selectbox[0].value == "zh"
    assert "描述你要做的事" in " ".join(c.value for c in at.caption)
    for page in MAIN:
        at.sidebar.radio[0].set_value(page)
        run(at)
    for page in MORE:
        at.sidebar.radio[1].set_value(page)
        run(at)


def test_demo_guide_walks_all_six_steps(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_DEMO", "1")
    at = AppTest.from_file(APP, default_timeout=120)
    run(at)
    button(at, "Start Guided Demo").click()
    run(at)
    seen = [at.sidebar.radio[0].value]
    for _ in range(5):
        button(at, "Next").click()
        run(at)
        seen.append(at.sidebar.radio[0].value)
    assert seen == ["AI Usage", "Recommend", "Recommend", "Batch Optimization", "Recommend", "Research"]
    assert "Step 6 of 6" in [c.value for c in at.sidebar.caption]
