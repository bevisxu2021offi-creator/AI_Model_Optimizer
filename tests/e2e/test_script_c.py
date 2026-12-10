"""New-user script C (spec section 8): data sources, in real Chromium with real clicks.

- Import a (synthetic) ChatGPT export in Settings: Usage shows "估算" records with the right model.
- Discover → enable in one click (which also syncs) a CLI log fixture: Usage shows "实测" records.

The app runs with HOME pointing at a scratch folder holding only the Gemini CLI fixture, so discovery finds the
fixture and never the tester's own logs.
"""
import json
import os
import tempfile
import zipfile
from pathlib import Path

from playwright.sync_api import expect

ROOT = Path(__file__).resolve().parents[2]
SHOTS = Path(os.environ.get("ROUTER_QA_SCREENSHOTS") or Path(tempfile.gettempdir()) / "aio-qa-screenshots")  # evidence runs set the folder
EXPORT = ROOT / "tests/fixtures/exports/chatgpt_conversations.json"


def nav(page, name):
    page.get_by_test_id("stTopNav").get_by_role("link", name=name, exact=True).click()


def grid_text(page):
    """The usage detail table's cells (the data grid keeps an accessible copy of its rows)."""
    grid = page.get_by_test_id("stDataFrame").last
    expect(grid).to_be_visible(timeout=20000)
    page.wait_for_timeout(500)
    return grid.locator("[role=gridcell]").all_inner_texts()


def test_script_c(app_with_cli_logs, chromium, tmp_path):
    app = app_with_cli_logs
    SHOTS.mkdir(parents=True, exist_ok=True)
    archive = tmp_path / "chatgpt-export.zip"
    with zipfile.ZipFile(archive, "w") as bundle:
        bundle.write(EXPORT, "conversations.json")
    page = chromium.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1000})
    errors = []
    page.on("pageerror", lambda problem: errors.append(str(problem)))
    page.goto(app.url)
    expect(page.get_by_label("你想让 AI 帮你做什么？")).to_be_visible(timeout=30000)

    # Empty usage page invites three actions
    nav(page, "用量")
    expect(page.get_by_role("button", name="导入 ChatGPT / Claude 导出")).to_be_visible(timeout=20000)
    page.screenshot(path=SHOTS / "c-01-usage-empty.png")
    page.get_by_role("button", name="导入 ChatGPT / Claude 导出").click()

    # Official export
    expect(page.get_by_text("导入官方导出", exact=True)).to_be_visible(timeout=20000)
    page.locator(".st-key-export-file input[type=file]").set_input_files(str(archive))
    expect(page.get_by_text("chatgpt-export.zip")).to_be_visible(timeout=20000)
    page.get_by_role("button", name="导入", exact=True).click()
    expect(page.get_by_text("从 ChatGPT export 导入了 2 条新记录。")).to_be_visible(timeout=20000)
    page.screenshot(path=SHOTS / "c-02-export-imported.png")

    # Discovery: one click enables and syncs the Gemini CLI fixture
    expect(page.get_by_text("找到 1 个日志文件", exact=False)).to_be_visible()
    page.locator(".st-key-discover-gemini-cli button").click()
    expect(page.get_by_text("已启用 Gemini CLI，同步了 1 条记录（只有元数据）。")).to_be_visible(timeout=20000)
    page.screenshot(path=SHOTS / "c-03-cli-enabled.png")

    # Usage shows both, with their trust labels
    nav(page, "用量")
    cells = grid_text(page)
    page.screenshot(path=SHOTS / "c-04-usage-sources.png", full_page=True)
    result = {"cells": cells, "page_errors": errors}
    (SHOTS / "script_c.json").write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    assert "估算" in cells and "gpt-5-4-mini" in cells and "ChatGPT export" in cells
    assert "实测" in cells and "gemini-3.1-flash-lite" in cells and "Gemini CLI" in cells
    assert not errors, errors
