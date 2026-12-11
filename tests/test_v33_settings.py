"""Settings page (spec 4.4, W7): grouped by goal, technical fields under Advanced, delete needs typing 删除."""
import shutil
import sqlite3
from contextlib import closing
from pathlib import Path

from streamlit.testing.v1 import AppTest

from src.collectors.base import database, store

APP = str(Path(__file__).resolve().parents[1] / "app.py")
FIXTURES = Path(__file__).resolve().parent / "fixtures"
GROUPS = ["连接我的浏览器（推荐）", "我的方案与预算", "连接其他来源（可选）", "模型与价格", "数据与隐私"]


def settings(path, monkeypatch, home=None):
    from src import browser_pairing
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(path))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    if home:
        monkeypatch.setenv("HOME", str(home))
        monkeypatch.setenv("USERPROFILE", str(home))   # Path.home() on Windows
    monkeypatch.setattr(browser_pairing.BrowserBridge, "start", lambda self, app_port=None, port=None: None)
    at = AppTest.from_file(APP, default_timeout=60)
    at.run()
    from src.frame import FILES
    at.switch_page(FILES["Settings"])
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def headings(at):
    return [m.value.removeprefix("#### ") for m in at.markdown if m.value.startswith("#### ")]


def test_groups_in_order_and_no_technical_fields_on_top(tmp_path, monkeypatch):
    at = settings(tmp_path / "h.sqlite", monkeypatch, home=tmp_path)
    assert headings(at) == GROUPS
    assert any("高级" in e.label for e in at.expander), "log paths and other technical fields sit under Advanced"
    assert "生成配对码" not in [b.label for b in at.button]


def test_plan_and_budget_are_saved(tmp_path, monkeypatch):
    from src.plan import get_plan
    path = tmp_path / "h.sqlite"
    at = settings(path, monkeypatch, home=tmp_path)
    at.button_group(key="settings-access-spend").set_value("api")   # U3: one question about paying more
    at.number_input(key="settings-access-monthly").set_value(50.0)
    next(b for b in at.button if b.label == "保存").click()
    at.run()
    saved = get_plan(path)
    assert saved["access_config"]["allow_api"] and saved["access_config"]["api_monthly"] == 50.0
    assert saved["monthly_budget"] == 50.0 and saved["access_config"]["configured"]


def test_discovered_tool_is_enabled_and_synced_in_one_click(tmp_path, monkeypatch):
    path = tmp_path / "h.sqlite"
    shutil.copytree(FIXTURES / "gemini_cli", tmp_path / ".gemini/tmp/project")
    at = settings(path, monkeypatch, home=tmp_path)
    next(b for b in at.button if b.key == "discover-gemini-cli").click()
    at.run()
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT source, token_measurement FROM usage_events").fetchall() == [("Gemini CLI", "measured")]


def test_delete_all_requires_typing_the_word(tmp_path, monkeypatch):
    path = tmp_path / "h.sqlite"
    with database(path) as db:
        store(db, "Codex", [dict(source_event_id="a", timestamp="2026-12-01T00:00:00+00:00", token_measurement="measured")])
    at = settings(path, monkeypatch, home=tmp_path)
    next(b for b in at.button if b.label == "删除全部数据…").click()
    at.run()
    confirm = next(b for b in at.button if b.label == "永久删除")
    assert confirm.disabled
    at.text_input(key="delete-word").set_value("删除")
    at.run()
    next(b for b in at.button if b.label == "永久删除").click()
    at.run()
    with closing(sqlite3.connect(path)) as db:
        assert db.execute("SELECT COUNT(*) FROM usage_events").fetchone() == (0,)


def test_trying_new_models_is_off_by_default_and_can_be_saved(tmp_path, monkeypatch):
    from src.plan import get_plan
    path = tmp_path / "explore.sqlite"
    at = settings(path, monkeypatch)
    toggle = at.toggle(key="plan-explore")
    assert toggle.value is False
    toggle.set_value(True).run()
    next(b for b in at.button if b.label == "保存方案").click().run()
    assert get_plan(path)["explore"] is True
