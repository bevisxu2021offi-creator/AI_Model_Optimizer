"""V3.4 stage 4 before/after in real Chrome: P1 catalog, P2 confidence basis, P3 cheap strong models, P6 missing
matching model, P7 alternative cards, P10 models I can use, plus the script A additions (after only).

    # before: the v3.3.0 tag checked out elsewhere (git worktree add <dir> v3.3.0)
    .venv/bin/python QA/v3_4_stage4.py before <dir>
    .venv/bin/python QA/v3_4_stage4.py after

Every run uses fresh data, catalog and model folders; HOME is the temporary folder so no local path shows.
P6 runs with the matching model switched on, an empty model folder and the network blocked (a proxy that
refuses connections), which is what a fresh install behind a failing Hugging Face download looks like.
PLAYWRIGHT_CHROMIUM_EXECUTABLE picks the browser.
"""
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from playwright.sync_api import sync_playwright  # noqa: E402

from tests.e2e.conftest import bridge_port, free_port  # noqa: E402
from tests.playwright_browser import launch_options  # noqa: E402

STAGE = sys.argv[1] if len(sys.argv) > 1 else "after"
CODE = Path(sys.argv[2]).resolve() if len(sys.argv) > 2 else ROOT
SHOTS = ROOT / "QA/screenshots/v3_4/stage4" / STAGE
SHOTS.mkdir(parents=True, exist_ok=True)
BOX = "你想让 AI 帮你做什么？"
OFFLINE = {"HTTPS_PROXY": "http://127.0.0.1:9", "HTTP_PROXY": "http://127.0.0.1:9", "NO_PROXY": "127.0.0.1,localhost"}


@contextmanager
def app(folder, **extra):
    folder = Path(folder)
    port, (bridge, _) = free_port(), bridge_port()
    env = {**os.environ, "HOME": str(folder), "ROUTER_DATA_DIR": str(folder / "data"),
           "ROUTER_HISTORY_PATH": str(folder / "data/personal_history.sqlite"), "ROUTER_BRIDGE_PORT": str(bridge),
           "ROUTER_CATALOG_DIR": str(folder / "catalog"), "ROUTER_EMBEDDINGS": "0", **extra}
    for name in ("ROUTER_LANG", "ROUTER_DEMO", "ROUTER_HOSTED"):
        env.pop(name, None)
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.port", str(port), "--browser.gatherUsageStats", "false"],
                              cwd=CODE, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        yield url, folder / "data/personal_history.sqlite"
    finally:
        server.terminate()
        server.wait(10)


def ask(page, task):
    box = page.get_by_role("textbox", name=BOX)
    box.wait_for(timeout=60000)
    box.fill(task)
    page.get_by_role("button", name="推荐模型").click()
    page.locator(".aio-result").wait_for(timeout=60000)
    page.wait_for_timeout(1000)
    return {"model": page.locator(".aio-model").first.inner_text(),
            "chip": page.locator(".aio-chip").first.inner_text(),
            "card": page.locator(".aio-result").first.inner_text()}


def alternatives(page):
    buttons = page.get_by_role("button", name="选它", exact=True)
    return [buttons.nth(i).locator("xpath=ancestor::div[@data-testid='stVerticalBlock'][1]").inner_text()
            .replace("\n\n", " | ") for i in range(buttons.count())]


def open_why(page):
    page.get_by_text("为什么这样推荐", exact=True).first.click()
    page.wait_for_timeout(600)


def settings(page, group):
    page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).click()
    box = page.locator(f".st-key-{group}")
    box.wait_for(timeout=60000)
    page.wait_for_timeout(800)
    return box


def main():
    facts = {"stage": STAGE}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**launch_options())

        # P1, P2, P3, P7 and script A: a fresh install with default settings
        with tempfile.TemporaryDirectory() as folder, app(folder) as (url, _):
            page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1500})
            page.goto(url)
            facts["p2_card"] = ask(page, "Write a Python function that sums sales by month.")
            facts["p7_alternatives"] = alternatives(page)
            page.screenshot(path=SHOTS / "p2-p7-card-and-alternatives.png", full_page=True)
            facts["p3_card"] = ask(page, "帮我写一封委婉拒绝客户加价要求的商务邮件")
            facts["p3_alternatives"] = alternatives(page)
            page.screenshot(path=SHOTS / "p3-zh-writing.png", full_page=True)
            for name, task in (("a1-deadlock", "帮我调试一个 Python 多线程死锁问题"),
                               ("a2-proof", "证明闭区间上连续函数一致连续"),
                               ("a3-polite", "帮我把这段英文邮件改得更礼貌")):
                facts[f"script_a_{name}"] = ask(page, task)
                page.screenshot(path=SHOTS / f"script-{name}.png", full_page=True)
            box = settings(page, "set-models")
            table = box.locator("[data-testid=stDataFrame]").first
            table.scroll_into_view_if_needed()
            facts["p1_models_caption"] = box.inner_text()[:400]
            box.screenshot(path=SHOTS / "p1-models.png")
            plan = page.locator(".st-key-set-plan")
            plan.scroll_into_view_if_needed()
            facts["p10_plan_group"] = plan.inner_text()[:600]
            plan.screenshot(path=SHOTS / "p10-settings-plan.png")
            page.close()

        # P10: only Claude Pro ticked (after only: v3.3 has no such setting)
        if STAGE == "after":
            with tempfile.TemporaryDirectory() as folder, app(folder) as (url, history):
                subprocess.run([sys.executable, "-c", "import sys; from src.plan import save_plan; "
                                f"save_plan(sys.argv[1], subscriptions=['claude-pro'])", str(history)],
                               cwd=CODE, check=True, env={**os.environ, "HOME": folder})
                page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1500})
                page.goto(url)
                picks = {}
                for name, task in (("deadlock", "帮我调试一个 Python 多线程死锁问题"),
                                   ("polite", "帮我把这段英文邮件改得更礼貌"),
                                   ("code", "Write a Python function that sums sales by month.")):
                    picks[name] = ask(page, task)
                    picks[name]["alternatives"] = alternatives(page)
                    page.screenshot(path=SHOTS / f"p10-claude-pro-{name}.png", full_page=True)
                facts["p10_claude_pro"] = picks
                page.close()

        # P6: matching model on, nothing installed, network blocked
        with tempfile.TemporaryDirectory() as folder, \
                app(folder, ROUTER_EMBEDDINGS="1", ROUTER_EMBEDDING_CACHE=str(Path(folder) / "models"), **OFFLINE) \
                as (url, _):
            page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 2600})
            page.goto(url)
            ask(page, "帮我写一封委婉拒绝客户加价要求的商务邮件")
            page.wait_for_timeout(4000)  # let the background download fail
            facts["p6_card"] = ask(page, "帮我把这段文字翻译成英文：我们下周三开会")
            page.screenshot(path=SHOTS / "p6-card.png", full_page=True)
            open_why(page)
            facts["p6_why"] = page.locator("[data-testid=stExpander]").filter(has_text="为什么这样推荐").first.inner_text()[-700:]
            page.screenshot(path=SHOTS / "p6-why.png", full_page=True)
            page.close()

        # P6 after: offline install from the bundle, then the same question
        bundle = os.environ.get("QA_EMBEDDING_BUNDLE")
        if STAGE == "after" and bundle:
            with tempfile.TemporaryDirectory() as folder:
                models = Path(folder) / "models"
                subprocess.run([sys.executable, "-m", "src.ml.embedding_install", "install", "--from", bundle],
                               cwd=CODE, check=True, env={**os.environ, **OFFLINE, "ROUTER_EMBEDDING_CACHE": str(models)})
                with app(folder, ROUTER_EMBEDDINGS="1", ROUTER_EMBEDDING_CACHE=str(models), **OFFLINE) as (url, _):
                    page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 2600})
                    page.goto(url)
                    ask(page, "帮我写一封委婉拒绝客户加价要求的商务邮件")
                    page.wait_for_timeout(4000)  # the model loads in the background on first use
                    facts["p6_installed_card"] = ask(page, "帮我把这段文字翻译成英文：我们下周三开会")
                    open_why(page)
                    facts["p6_installed_why"] = page.locator("[data-testid=stExpander]").filter(has_text="为什么这样推荐").first.inner_text()[-500:]
                    page.screenshot(path=SHOTS / "p6-installed-offline.png", full_page=True)
                    page.close()
        browser.close()
    (SHOTS / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2) + "\n")
    print(json.dumps(facts, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
