"""Shared set-up for the new-user scripts (spec section 8): a fresh app and a fresh Chromium for every script."""
import os
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SHOTS = ROOT / "QA/screenshots/v3_3/after"
sync_api = pytest.importorskip("playwright.sync_api")


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


class App:
    def __init__(self, url, data, history, bridge_port):
        self.url, self.data, self.history, self.bridge_port = url, data, history, bridge_port


@pytest.fixture
def app(tmp_path):
    """A fresh app: empty data folder, no language override (the browser's language decides)."""
    port, bridge = free_port(), free_port()
    data = tmp_path / "data"
    env = {**os.environ, "ROUTER_DATA_DIR": str(data), "ROUTER_BRIDGE_PORT": str(bridge),
           "ROUTER_HISTORY_PATH": str(data / "personal_history.sqlite")}
    for name in ("ROUTER_LANG", "ROUTER_DEMO", "ROUTER_HOSTED"):
        env.pop(name, None)
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.port", str(port), "--browser.gatherUsageStats", "false"],
                              cwd=ROOT, env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    try:
        for _ in range(120):
            try:
                with urllib.request.urlopen(f"{url}/_stcore/health", timeout=1):
                    break
            except OSError:
                time.sleep(0.5)
        else:
            pytest.fail("the app did not start")
        yield App(url, data, Path(env["ROUTER_HISTORY_PATH"]), bridge)
    finally:
        server.terminate()
        server.wait(10)


@pytest.fixture
def chromium():
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(channel="chromium")
        except Exception as problem:  # pragma: no cover - depends on the machine
            if "Executable doesn't exist" in str(problem):
                pytest.skip("Playwright Chromium is not installed (python -m playwright install chromium)")
            raise
        yield browser
        browser.close()
