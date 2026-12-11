"""Data beyond the browser (spec 7.1, 7.2): official exports, CLI discovery, Gemini CLI, background sync."""
import io
import json
import sqlite3
import zipfile
from contextlib import closing
from pathlib import Path

import pytest

from src.collectors.base import database

FIXTURES = Path(__file__).resolve().parent / "fixtures"
CHATGPT = FIXTURES / "exports/chatgpt_conversations.json"
CLAUDE = FIXTURES / "exports/claude_conversations.json"


def zipped(name, payload):
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr(name, payload)
    return buffer.getvalue()


def rows(path):
    with closing(sqlite3.connect(path)) as db:
        db.row_factory = sqlite3.Row
        return [dict(row) for row in db.execute("SELECT * FROM usage_events ORDER BY timestamp")]


# ---------------------------------------------------------------- 7.1 ChatGPT export

def test_chatgpt_export_keeps_models_and_estimates_tokens_without_text(tmp_path):
    from src.collectors.chatgpt_export import import_export
    from src.tokens import estimate_tokens

    path = tmp_path / "h.sqlite"
    with database(path) as db:
        assert import_export(db, zipped("conversations.json", CHATGPT.read_bytes()), "export.zip") == 2
    events = rows(path)
    assert [e["model_id"] for e in events] == ["gpt-5-4-mini", "gpt-5-4"]
    assert all(e["token_measurement"] == "estimated" and e["source"] == "ChatGPT export" for e in events)
    assert events[0]["input_tokens"] == estimate_tokens(
        "Write a polite email to my professor asking for a two-day extension.")
    assert events[1]["task_category"] == "code", "the nearest user message, past the tool step"
    stored = json.dumps(events, ensure_ascii=False)
    assert "professor" not in stored and "销售额" not in stored, "no prompt or reply text is stored"


def test_chatgpt_export_is_idempotent_and_accepts_split_files(tmp_path):
    from src.collectors.chatgpt_export import import_export

    path = tmp_path / "h.sqlite"
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w") as archive:
        archive.writestr("conversations-000.json", CHATGPT.read_bytes())
    with database(path) as db:
        assert import_export(db, buffer.getvalue(), "export.zip") == 2
        assert import_export(db, CHATGPT.read_bytes(), "conversations.json") == 0
    assert len(rows(path)) == 2


def test_chatgpt_export_rejects_other_files(tmp_path):
    from src.collectors.chatgpt_export import import_export

    with database(tmp_path / "h.sqlite") as db, pytest.raises(ValueError):
        import_export(db, zipped("notes.txt", b"hello"), "export.zip")


# ---------------------------------------------------------------- 7.1 Claude export

def test_claude_export_records_model_unknown(tmp_path):
    from src.collectors.claude_export import import_export

    path = tmp_path / "h.sqlite"
    with database(path) as db:
        assert import_export(db, zipped("conversations.json", CLAUDE.read_bytes()), "data.zip") == 1
        assert import_export(db, CLAUDE.read_bytes(), "conversations.json") == 0
    event = rows(path)[0]
    assert event["model_id"] is None and "model not recorded" in event["data_confidence"]
    assert event["token_measurement"] == "estimated" and event["source"] == "Claude export"
    assert "礼貌" not in json.dumps(event, ensure_ascii=False)


# ---------------------------------------------------------------- 7.2 discovery and Gemini CLI

def test_discovery_finds_each_tool_under_a_home_folder(tmp_path):
    from src.collectors.discover import discover

    (tmp_path / ".claude/projects/p").mkdir(parents=True)
    (tmp_path / ".claude/projects/p/a.jsonl").write_text("{}\n", encoding="utf-8")
    (tmp_path / ".codex/sessions/2026").mkdir(parents=True)
    found = {item["source"]: item for item in discover(home=tmp_path, environ={})}
    assert found["Claude Code"]["exists"] and found["Claude Code"]["files"] == 1
    assert found["Codex"]["exists"] and found["Codex"]["files"] == 0
    assert not found["Gemini CLI"]["exists"]
    assert found["Gemini CLI"]["path"] == str(tmp_path / ".gemini/tmp")


def test_discovery_honours_the_tools_own_folder_variables(tmp_path):
    from src.collectors.discover import discover

    custom = tmp_path / "codex-home"
    (custom / "sessions").mkdir(parents=True)
    found = {item["source"]: item for item in discover(home=tmp_path, environ={"CODEX_HOME": str(custom)})}
    assert found["Codex"]["path"] == str(custom / "sessions") and found["Codex"]["exists"]


def test_one_click_enable_then_sync_gives_measured_records(tmp_path):
    from src.collectors.__main__ import sync
    from src.collectors.discover import enable

    path = tmp_path / "h.sqlite"
    with database(path) as db:
        enable(db, "Gemini CLI", FIXTURES / "gemini_cli")
    assert sync(path)["Gemini CLI"] == 1
    event = rows(path)[0]
    assert event["model_id"] == "gemini-3.1-flash-lite" and event["token_measurement"] == "measured"
    assert (event["input_tokens"], event["output_tokens"]) == (120, 80)


# ---------------------------------------------------------------- 7.2 background sync on Windows and Linux

def test_windows_sync_uses_task_scheduler(tmp_path):
    import run

    plan = run.sync_plan("win32", tmp_path / "python.exe", tmp_path, tmp_path / "db.sqlite", tmp_path / "runtime")
    script, command = plan["files"][0], plan["enable"][0]
    assert script[0].suffix == ".cmd" and "ROUTER_HISTORY_PATH" in script[1] and "-m src.collectors" in script[1]
    assert command[:2] == ["schtasks", "/Create"] and "MINUTE" in command and "/F" in command
    assert plan["disable"][0][:2] == ["schtasks", "/Delete"]


def test_linux_sync_uses_a_systemd_user_timer(tmp_path):
    import run

    plan = run.sync_plan("linux", tmp_path / "python", tmp_path, tmp_path / "db.sqlite", tmp_path / "runtime",
                         systemd=True, home=tmp_path)
    names = {path.name: text for path, text in plan["files"]}
    assert "OnUnitActiveSec=5min" in names["ai-optimizer-sync.timer"]
    assert "-m src.collectors" in names["ai-optimizer-sync.service"]
    assert ["systemctl", "--user", "enable", "--now", "ai-optimizer-sync.timer"] in plan["enable"]


def test_linux_without_systemd_falls_back_to_cron(tmp_path):
    import run

    plan = run.sync_plan("linux", tmp_path / "python", tmp_path, tmp_path / "db.sqlite", tmp_path / "runtime",
                         systemd=False, home=tmp_path)
    assert plan["cron"].startswith("*/5 * * * * ") and plan["cron"].endswith(run.CRON_MARK)
    assert run.with_cron_line("0 1 * * * backup\n", plan["cron"]).count(run.CRON_MARK) == 1
    assert run.with_cron_line("0 1 * * * backup\n" + plan["cron"] + "\n", None) == "0 1 * * * backup\n"


def test_background_sync_is_offered_on_all_three_systems(monkeypatch):
    from src import hosting

    for platform in ("darwin", "win32", "linux"):
        monkeypatch.setattr(hosting.sys, "platform", platform)
        assert hosting.background_sync_supported()


def test_export_type_is_recognised(tmp_path):
    from src.collectors.exports import import_any

    with database(tmp_path / "h.sqlite") as db:
        assert import_any(db, CHATGPT.read_bytes(), "conversations.json") == ("ChatGPT export", 2)
        assert import_any(db, zipped("conversations.json", CLAUDE.read_bytes()), "x.zip") == ("Claude export", 1)
        with pytest.raises(ValueError):
            import_any(db, b'[{"foo": 1}]', "conversations.json")


def test_export_rows_have_a_token_total(tmp_path):
    from src.collectors.chatgpt_export import import_export

    path = tmp_path / "h.sqlite"
    with database(path) as db:
        import_export(db, CHATGPT.read_bytes(), "conversations.json")
    assert all(e["total_tokens"] == e["input_tokens"] + e["output_tokens"] for e in rows(path))
