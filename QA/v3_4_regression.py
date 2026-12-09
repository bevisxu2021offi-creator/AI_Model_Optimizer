"""V3.4 regression walk in real Chrome before merging: every page (zh / en / demo), every Recommend interaction,
every Settings function, with fresh data folders. Writes what it saw to QA/screenshots/v3_4/regression/.

    PLAYWRIGHT_CHROMIUM_EXECUTABLE=".../Google Chrome" .venv/bin/python QA/v3_4_regression.py
"""
import json
import os
import re
import signal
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

SHOTS = ROOT / "QA/screenshots/v3_4/regression"
SHOTS.mkdir(parents=True, exist_ok=True)
ENGLISH_RUN = re.compile(r"[A-Za-z][A-Za-z'’]*(?:[\s,.;:!?()\"'·]+[A-Za-z][A-Za-z'’]*){5,}")
NOTES = []


def note(area, what, detail=""):
    NOTES.append({"area": area, "what": what, "detail": str(detail)[:600]})
    print(f"[{area}] {what} {str(detail)[:200]}", flush=True)


@contextmanager
def app(folder, **extra):
    folder = Path(folder)
    port, (bridge, _) = free_port(), bridge_port()
    env = {**os.environ, "HOME": str(folder), "ROUTER_DATA_DIR": str(folder / "data"),
           "ROUTER_HISTORY_PATH": str(folder / "data/personal_history.sqlite"), "ROUTER_BRIDGE_PORT": str(bridge),
           "ROUTER_CATALOG_DIR": str(folder / "catalog"), **extra}
    for name in ("ROUTER_LANG", "ROUTER_HOSTED"):
        env.pop(name, None)
    if "ROUTER_DEMO" not in extra:
        env.pop("ROUTER_DEMO", None)
    log = open(folder / "server.log", "w")
    # The wrapper lets a stuck shutdown be explained: SIGUSR1 dumps every thread's stack into the log.
    wrapper = ("import faulthandler, signal, sys; faulthandler.register(signal.SIGUSR1, all_threads=True); "
               "sys.argv = ['streamlit'] + sys.argv[1:]; from streamlit.web.cli import main; main()")
    server = subprocess.Popen([sys.executable, "-c", wrapper, "run", "app.py", "--server.headless", "true",
                               "--server.port", str(port), "--browser.gatherUsageStats", "false",
                               "--server.fileWatcherType", "none"],  # as run.py starts it
                              cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        yield url, folder
    finally:
        server.terminate()
        try:
            server.wait(20)
        except subprocess.TimeoutExpired:
            server.send_signal(signal.SIGUSR1)
            time.sleep(2)
            server.kill()
            server.wait(10)
            log.flush()
            dump = (folder / "server.log").read_text()
            stuck = dump[dump.find("Thread 0x"):] if "Thread 0x" in dump else ""
            (SHOTS / f"stuck-{folder.name}.txt").write_text(stuck)
            note("server", "did not stop within 20 s of SIGTERM; killed (stacks saved)", folder.name)
            server.wait(10)
        log.close()
        text = (folder / "server.log").read_text()
        for line in text.splitlines():
            if "Traceback" in line or "Error" in line and "ScriptRunContext" not in line:
                note("server-log", "error line in server log", line)


def settle(page, ms=900):
    try:
        page.wait_for_load_state("networkidle", timeout=5000)
    except Exception:  # noqa: BLE001 - the app keeps a websocket busy
        pass
    page.wait_for_timeout(ms)
    for _ in range(60):  # wait while Streamlit shows "running"
        if not page.locator("[data-testid=stStatusWidget]").is_visible():
            break
        page.wait_for_timeout(500)


def check_page(page, area, lang):
    errors = page.locator("[data-testid=stException], [data-testid=stAlertContentError]")
    for i in range(errors.count()):
        note(area, "error shown on page", errors.nth(i).inner_text())
    if lang == "zh":
        main = page.locator("[data-testid=stMain]").inner_text()
        for match in ENGLISH_RUN.finditer(main):
            note(area, "English sentence in Chinese UI", match.group(0))
    width = page.evaluate("document.documentElement.scrollWidth")
    if width > page.viewport_size["width"] + 2:
        note(area, "horizontal overflow", width)


def visit_all(browser, url, lang, demo=False):
    from src.frame import DEMO_LAB, DEMO_MAIN, LAB, MAIN, URLS
    keys = (DEMO_MAIN + DEMO_LAB) if demo else (MAIN + LAB + ["Privacy"])
    page = browser.new_page(locale="zh-CN" if lang == "zh" else "en-US", viewport={"width": 1280, "height": 1000})
    page.goto(url)
    settle(page, 2000)
    if lang == "en":  # the language picker, top right
        picker = page.locator("[data-testid=stSelectbox]").filter(has_text="中文").first
        if picker.count():
            picker.click()
            page.get_by_role("option", name="English").click()
            settle(page, 1500)
    for key in keys:
        start = time.time()
        page.goto(f"{url}/{URLS[key]}")
        settle(page, 1500)
        took = time.time() - start
        area = f"{'demo' if demo else 'app'}-{lang}-{key}"
        if took > 10:
            note(area, "slow page", f"{took:.1f}s")
        if lang == "en" and "推荐" in page.get_by_test_id("stTopNav").inner_text():
            note(area, "language choice lost after navigating", "")
        check_page(page, area, lang)
        page.screenshot(path=SHOTS / f"{area}.png", full_page=True)
    page.close()


def ask(page, task, wait=True):
    box = page.get_by_role("textbox", name="你想让 AI 帮你做什么？")
    box.fill(task)
    page.get_by_role("button", name="推荐模型").click()
    if wait:
        page.locator(".aio-result").wait_for(timeout=60000)
    settle(page)
    return page.locator(".aio-result").first.inner_text() if page.locator(".aio-result").count() else None


def recommend_flows(browser, url, folder):
    page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1600})
    page.goto(url)
    page.get_by_role("textbox", name="你想让 AI 帮你做什么？").wait_for(timeout=60000)
    facts = {}
    # examples
    for label in ("写邮件", "改代码", "讲数学题", "总结长文"):
        page.locator("[data-testid=stButtonGroup]").get_by_text(label, exact=True).first.click()
        settle(page)
        text = page.get_by_role("textbox", name="你想让 AI 帮你做什么？").input_value()
        if not text:
            note("recommend", "example button leaves the box empty", label)
        page.get_by_role("button", name="推荐模型").click()
        page.locator(".aio-result").wait_for(timeout=60000)
        settle(page)
        facts[f"example-{label}"] = page.locator(".aio-model").first.inner_text()
    # empty and very long input
    page.get_by_role("textbox", name="你想让 AI 帮你做什么？").fill("")
    page.get_by_role("button", name="推荐模型").click()
    settle(page)
    facts["empty"] = page.locator("[data-testid=stMain]").inner_text()[-300:]
    page.screenshot(path=SHOTS / "flow-empty.png", full_page=True)
    long_task = "请帮我审阅下面的合同条款并指出风险。" + "甲方应在合同签订后三十日内支付全部款项。" * 300
    facts["long_len"] = len(long_task)
    ask(page, long_task[:5990], wait=False)
    page.wait_for_timeout(3000)
    facts["long"] = page.locator("[data-testid=stMain]").inner_text()[:200] if not page.locator(".aio-result").count() \
        else page.locator(".aio-result").first.inner_text()
    # priorities
    task = "帮我写一个 Python 脚本，把文件夹里的 Excel 合并成一个表"
    for label in ("均衡", "效果优先", "省钱优先"):
        page.locator("[data-testid=stButtonGroup]").get_by_text(label, exact=True).first.click()
        settle(page)
        facts[f"priority-{label}"] = ask(page, task)
    page.locator("[data-testid=stButtonGroup]").get_by_text("均衡", exact=True).first.click()
    settle(page)
    # more options: per-task budget and floor
    page.get_by_text("更多选项（预算、效果下限）").first.click()
    settle(page)
    page.screenshot(path=SHOTS / "flow-more-options.png", full_page=True)
    facts["more_options"] = page.locator("[data-testid=stExpander]").first.inner_text()
    numbers = page.locator("[data-testid=stExpander]").first.locator("[data-testid=stNumberInput] input")
    facts["more_options_inputs"] = numbers.count()
    if numbers.count():
        numbers.nth(0).fill("0.001")
        numbers.nth(0).press("Enter")
        settle(page)
        facts["budget-0.001"] = ask(page, "证明根号 2 是无理数")
        page.screenshot(path=SHOTS / "flow-budget.png", full_page=True)
        numbers.nth(0).fill("")
        numbers.nth(0).press("Enter")
        settle(page)
    # choose an alternative
    ask(page, "Write a Python function that sums sales by month.")
    before = page.locator(".aio-model").first.inner_text()
    choose = page.get_by_role("button", name="选它", exact=True)
    if choose.count():
        choose.first.click()
        settle(page)
        after = page.locator(".aio-model").first.inner_text()
        facts["choose"] = [before, after]
        if before == after:
            note("recommend", "choosing an alternative did not change the card", before)
        page.screenshot(path=SHOTS / "flow-chosen.png", full_page=True)
    else:
        note("recommend", "no alternatives shown")
    # change task type in Why
    page.get_by_text("为什么这样推荐", exact=True).first.click()
    settle(page)
    page.screenshot(path=SHOTS / "flow-why.png", full_page=True)
    facts["why"] = page.locator("[data-testid=stExpander]").filter(has_text="为什么这样推荐").first.inner_text()
    select = page.locator("[data-testid=stExpander]").filter(has_text="为什么这样推荐").first.locator(
        "[data-testid=stSelectbox]").first
    select.click()
    page.wait_for_timeout(400)
    page.get_by_role("option", name="数学").first.click()
    settle(page)
    facts["category-math"] = page.locator(".aio-result").first.inner_text()
    # copy and open
    copy = page.get_by_role("button", name=re.compile("复制提问并打开"))
    facts["copy_button"] = copy.count()
    # plan hint button
    hint = page.get_by_role("button", name="填写我的方案")
    if hint.count():
        hint.first.click()
        settle(page, 1500)
        facts["hint_goes_to"] = page.url
        if "settings" not in page.url:
            note("recommend", "plan hint button did not open Settings", page.url)
        page.screenshot(path=SHOTS / "flow-hint-to-settings.png", full_page=True)
    else:
        note("recommend", "plan hint not shown on a fresh install")
    # next visit feedback
    page.goto(url)
    settle(page, 2000)
    facts["next_visit"] = page.locator("[data-testid=stMain]").inner_text()[:400]
    page.screenshot(path=SHOTS / "flow-next-visit.png", full_page=True)
    page.close()
    return facts


def settings_flows(browser, url):
    page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1600})
    page.goto(url)
    settle(page, 2000)
    page.get_by_test_id("stTopNav").get_by_role("link", name="设置", exact=True).click()
    settle(page, 1500)
    facts = {"groups": page.locator("[data-testid=stMain] h4").all_inner_texts()}
    # plan: tick Claude Pro and DeepSeek API, save
    plan = page.locator(".st-key-set-plan")
    plan.locator("[data-testid=stMultiSelect]").nth(0).click()
    page.get_by_role("option", name="Claude Pro", exact=True).click()
    page.keyboard.press("Escape")
    plan.locator("[data-testid=stMultiSelect]").nth(1).click()
    page.get_by_role("option", name="DeepSeek", exact=True).click()
    page.keyboard.press("Escape")
    settle(page)
    plan.get_by_role("button", name="保存方案").click()
    settle(page)
    facts["plan_saved"] = plan.inner_text()
    page.screenshot(path=SHOTS / "settings-plan-saved.png", full_page=True)
    # catalog: check now (real network)
    models = page.locator(".st-key-set-models")
    models.scroll_into_view_if_needed()
    facts["models_group"] = models.inner_text()[:1500]
    check = page.get_by_role("button", name="立即检查")
    if not check.count():
        page.get_by_text("检查目录更新", exact=False).first.click()
        settle(page)
        check = page.get_by_role("button", name="立即检查")
    if check.count():
        start = time.time()
        check.first.click()
        page.wait_for_timeout(1500)
        for _ in range(600):  # the check runs under a spinner; wait for its text to go away
            if not page.get_by_text("正在读取各厂商官方页面").count():
                break
            page.wait_for_timeout(1000)
        facts["catalog_check_seconds"] = round(time.time() - start)
        settle(page)
        facts["catalog_check_result"] = page.locator(".st-key-set-models").inner_text()[:2500]
        page.screenshot(path=SHOTS / "settings-catalog-check.png", full_page=True)
    else:
        note("settings", "no 立即检查 button found")
    # matching model section
    facts["matching"] = page.locator(".st-key-set-models").get_by_text("中文匹配模型").count()
    # privacy page
    page.goto(url + "/privacy")
    settle(page, 1500)
    check_page(page, "privacy", "zh")
    page.close()
    # recommend after the plan: only Claude + DeepSeek
    page = browser.new_page(locale="zh-CN", viewport={"width": 1280, "height": 1600})
    page.goto(url)
    page.get_by_role("textbox", name="你想让 AI 帮你做什么？").wait_for(timeout=60000)
    facts["after_plan"] = {t: ask(page, t).split("\n")[2] for t in
                           ("帮我调试一个 Python 多线程死锁问题", "帮我把这段英文邮件改得更礼貌", "总结一下这篇文章的三个要点")}
    page.screenshot(path=SHOTS / "settings-after-plan-recommend.png", full_page=True)
    page.close()
    return facts


def main():
    facts = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(**launch_options())
        if "--flows-only" not in sys.argv:
            with tempfile.TemporaryDirectory() as folder, app(folder) as (url, _):
                for lang in ("zh", "en"):
                    visit_all(browser, url, lang)
            with tempfile.TemporaryDirectory() as folder, app(folder, ROUTER_DEMO="1") as (url, _):
                visit_all(browser, url, "zh", demo=True)
        with tempfile.TemporaryDirectory() as folder, app(folder) as (url, f):
            facts["recommend"] = recommend_flows(browser, url, f)
            facts["settings"] = settings_flows(browser, url)
        browser.close()
    (SHOTS / "facts.json").write_text(json.dumps({"notes": NOTES, "facts": facts}, ensure_ascii=False, indent=1))
    print(json.dumps(NOTES, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
