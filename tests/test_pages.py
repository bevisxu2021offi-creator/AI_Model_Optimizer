"""Open every page of the real app with Streamlit's test runner and fail on any exception."""
import re
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def open_page(at, page):
    from src.frame import FILES
    at.switch_page(FILES[page])
    return run(at)


def button(at, label):
    return next(b for b in [*at.sidebar.button, *at.button] if b.label == label)


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    return AppTest.from_file(APP, default_timeout=120)


MAIN = ["Recommend", "My Usage", "Settings"]
MORE = ["Lab", "New Task", "Batch Optimization", "History", "Insights", "Research", "Privacy"]


def test_every_page_opens(app):
    run(app)
    for page in MAIN + MORE:
        open_page(app, page)
        assert app.session_state["current_page"] == page
        assert page == "Recommend" or app.subheader


def test_chinese_is_the_default_language(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.delenv("ROUTER_LANG")
    at = run(AppTest.from_file(APP, default_timeout=120))
    from src.i18n import STATE_KEY
    assert at.session_state[STATE_KEY] == "zh"
    assert at.title[0].value == "帮你挑一个合适又不浪费的 AI 模型"
    for page in MAIN + MORE:
        open_page(at, page)


def test_demo_guide_walks_all_six_steps(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_DEMO", "1")
    at = AppTest.from_file(APP, default_timeout=120)
    run(at)
    button(at, "Start Guided Demo").click()
    run(at)
    seen = [at.session_state["current_page"]]
    for _ in range(5):
        button(at, "Next").click()
        run(at)
        seen.append(at.session_state["current_page"])
    assert seen == ["AI Usage", "Recommend", "Recommend", "Batch Optimization", "Recommend", "Research"]
    assert "Step 6 of 6" in [c.value for c in at.sidebar.caption]


# Six or more plain English words in a row. Tokens with digits, hyphens or slashes (model IDs, paths, URLs)
# break a run, and tables are never inspected, so model names and table contents are exempt.
ENGLISH_RUN = re.compile(r"[A-Za-z][A-Za-z'’]*(?:[\s,.;:!?()\"'·]+[A-Za-z][A-Za-z'’]*){5,}")
TEXT_ELEMENTS = ["title", "header", "subheader", "markdown", "caption", "info", "warning", "error", "success",
                 "text", "exception"]
LABELLED = ["button", "checkbox", "toggle", "radio", "selectbox", "multiselect", "slider", "select_slider",
            "text_input", "text_area", "number_input", "date_input", "metric", "expander", "tabs"]


def english_runs(container):
    texts = []
    for kind in TEXT_ELEMENTS:
        texts += [str(element.value) for element in getattr(container, kind, [])]
    for kind in LABELLED:
        for element in getattr(container, kind, []):
            texts.append(str(getattr(element, "label", "") or ""))
            texts += [str(option) for option in getattr(element, "options", None) or []]
    return [match.group(0) for text in texts for match in ENGLISH_RUN.finditer(text)]


@pytest.fixture
def chinese(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    return AppTest.from_file(APP, default_timeout=120)


def test_chinese_pages_have_no_english_sentences(chinese):
    at = run(chinese)
    found = {}
    for pages in (MAIN, MORE):
        for page in pages:
            open_page(at, page)
            found[page] = english_runs(at.main)
            if page == "New Task":  # the API catalog mode shows a second set of controls
                at.main.radio[0].set_value("API catalog + personal ratings")
                run(at)
                found[page + " (catalog)"] = english_runs(at.main)
    assert not {page: runs for page, runs in found.items() if runs}, found


def test_chinese_demo_has_no_english_sentences(monkeypatch):
    monkeypatch.setenv("ROUTER_DEMO", "1")
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = run(AppTest.from_file(APP, default_timeout=120))
    found = {"start": english_runs(at.main) + english_runs(at.sidebar)}
    next(b for b in at.sidebar.button if b.label == "开始引导演示").click()
    run(at)
    actions = {0: ["运行示例采集器"], 3: ["载入批量示例", "优化分配"]}  # fill the pages with data and results
    for step in range(6):
        for action in actions.get(step, []):
            next(b for b in at.main.button if b.label == action).click()
            run(at)
        found[f"step {step + 1}"] = english_runs(at.main) + english_runs(at.sidebar)
        if step < 5:
            next(b for b in at.sidebar.button if b.label == "下一步").click()
            run(at)
    assert not {key: runs for key, runs in found.items() if runs}, found


def test_settings_shows_the_fixed_extension_id(app):
    from src.extension_id import EXTENSION_ID
    run(app)
    open_page(app, "Settings")
    assert any(EXTENSION_ID in c.value for c in app.caption)
    assert not any(box.label == "Extension ID" for box in app.text_input), "nothing to paste (X3)"
