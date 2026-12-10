"""V3.4 stage 0: e2e tests run on a system Chrome given by PLAYWRIGHT_CHROMIUM_EXECUTABLE instead of skipping."""
from tests.playwright_browser import launch_options


def test_bundled_chromium_by_default(monkeypatch):
    monkeypatch.delenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", raising=False)
    assert launch_options() == {"channel": "chromium"}


def test_system_browser_from_the_environment(monkeypatch, tmp_path):
    chrome = tmp_path / "Google Chrome"
    chrome.write_text("", encoding="utf-8")
    monkeypatch.setenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", str(chrome))
    assert launch_options() == {"executable_path": str(chrome)}
    assert launch_options(headless=True) == {"executable_path": str(chrome), "headless": True}


def test_every_browser_launch_in_tests_and_qa_uses_the_shared_options():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1]
    offenders = [str(path.relative_to(root)) for folder in ("tests", "QA") for path in (root / folder).rglob("*.py")
                 if 'channel="chromium"' in path.read_text(encoding="utf-8") and path.name not in {"playwright_browser.py", "test_v34_browser.py"}]
    assert offenders == []


def test_extension_tests_never_use_branded_chrome(monkeypatch):
    """Google Chrome 137+ ignores --load-extension, so extension tests use Chromium / Chrome for Testing."""
    from tests.playwright_browser import extension_launch_options
    monkeypatch.setenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome")
    assert extension_launch_options(headless=True) == {"channel": "chromium", "headless": True}
    testing = "/opt/chrome-for-testing/Google Chrome for Testing.app/Contents/MacOS/Google Chrome for Testing"
    monkeypatch.setenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", testing)
    assert extension_launch_options() == {"executable_path": testing}
    monkeypatch.setenv("PLAYWRIGHT_CHROMIUM_EXECUTABLE", "/usr/bin/chromium")
    assert extension_launch_options() == {"executable_path": "/usr/bin/chromium"}
