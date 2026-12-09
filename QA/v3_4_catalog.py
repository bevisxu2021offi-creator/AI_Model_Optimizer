"""V3.4 stage 2 (script E) in real Chrome: Settings → 模型与价格 shows the waiting update, Apply, a later update
prepared from the fixture, Apply again, Roll back. Fresh data and catalog folders; HOME is the temporary folder.

    PLAYWRIGHT_CHROMIUM_EXECUTABLE=".../Google Chrome" .venv/bin/python QA/v3_4_catalog.py
"""
import json
import os
import sys
import tempfile
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from playwright.sync_api import sync_playwright  # noqa: E402

from tests.catalog_fixture import build  # noqa: E402
from tests.e2e.conftest import running_app  # noqa: E402
from tests.playwright_browser import launch_options  # noqa: E402

SHOTS = ROOT / "QA/screenshots/v3_4/catalog"
SHOTS.mkdir(parents=True, exist_ok=True)


def settings(page, app):
    page.goto(app.url)
    page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).wait_for(timeout=60000)
    page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).click()
    group = page.locator(".st-key-set-models")
    group.wait_for(timeout=60000)
    group.scroll_into_view_if_needed()
    page.wait_for_timeout(1200)
    return group


def shot(page, group, name):
    group.screenshot(path=SHOTS / f"{name}.png")


def main():
    facts = {}
    with tempfile.TemporaryDirectory() as folder:
        catalog = Path(folder) / "catalog"
        os.environ["ROUTER_CATALOG_DIR"] = str(catalog)  # the fixture update below writes where the app reads
        with running_app(Path(folder), HOME=folder, ROUTER_CATALOG_DIR=str(catalog)) as app, \
                sync_playwright() as playwright:
            browser = playwright.chromium.launch(**launch_options())
            page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 2600})

            group = settings(page, app)
            facts["1_before"] = group.locator("[data-testid=stCaptionContainer]").first.inner_text()
            facts["1_waiting"] = group.get_by_text("项更新").first.inner_text()
            shot(page, group, "1-waiting-bundled")
            group.get_by_text("查看变化明细").click()
            page.wait_for_timeout(800)
            shot(page, group, "2-details-bundled")
            group.get_by_role("button", name="应用", exact=True).click()
            group.get_by_text("已应用").wait_for(timeout=30000)
            page.wait_for_timeout(800)
            facts["3_after_apply"] = group.locator("[data-testid=stCaptionContainer]").first.inner_text()
            shot(page, group, "3-applied")

            from src.catalog import update
            snapshot, sources, lists = build(Path(folder) / "fixture")
            result = update.run(snapshot, json.loads(sources.read_text()), json.loads(lists.read_text()), date(2027, 1, 15))
            facts["4_fixture_status"] = result["status"]
            group = settings(page, app)
            facts["4_waiting"] = group.get_by_text("项更新").first.inner_text()
            group.get_by_text("查看变化明细").click()
            page.wait_for_timeout(800)
            shot(page, group, "4-details-fixture")
            group.get_by_role("button", name="应用", exact=True).click()
            group.get_by_text("已应用").wait_for(timeout=30000)
            page.wait_for_timeout(800)
            # The model table is drawn on a canvas, so the check reads the registry the app reads.
            facts["5_registry_has_new_model"] = "deepseek-v5-pro" in update.store.active_registry().index
            shot(page, group, "5-applied-fixture")
            group.get_by_role("button", name="回滚到上一个目录版本").click()
            group.get_by_text("已回滚").wait_for(timeout=30000)
            page.wait_for_timeout(800)
            facts["6_after_rollback_active"] = update.store.active_ref()
            facts["6_new_model_after_rollback"] = "deepseek-v5-pro" in update.store.active_registry().index
            shot(page, group, "6-rolled-back")
            browser.close()
    (SHOTS / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2))
    print(json.dumps(facts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
