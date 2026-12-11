"""Shared set-up for the new-user scripts (spec section 8): a fresh app and a fresh Chromium for every script."""
import os
import signal
import socket
import subprocess
import sys
import time
import urllib.request
from contextlib import contextmanager
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
from tests.playwright_browser import SKIP_REASON, launch_options, missing  # noqa: E402
sync_api = pytest.importorskip("playwright.sync_api")


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def port_free(port):
    with socket.socket() as probe:
        try:
            probe.bind(("127.0.0.1", port))
        except OSError:
            return False
        return True


def bridge_port():
    """The first free port in the range the extension searches (background.js PORTS), and whether every port
    before it is free too, i.e. whether automatic discovery will reach this app and not another one."""
    for port in range(8515, 8525):
        if port_free(port):
            return port, all(port_free(p) for p in range(8515, port))
    return free_port(), False


class App:
    def __init__(self, url, data, history, bridge_port, discoverable):
        self.url, self.data, self.history, self.bridge_port = url, data, history, bridge_port
        self.discoverable = discoverable
        self.port = int(url.rsplit(":", 1)[1])


@contextmanager
def running_app(tmp_path, **extra_env):
    """A fresh app: empty data folder, no language override (the browser's language decides)."""
    port = free_port()
    bridge, discoverable = bridge_port()
    data = tmp_path / "data"
    env = {**os.environ, "ROUTER_DATA_DIR": str(data), "ROUTER_BRIDGE_PORT": str(bridge),
           "ROUTER_HISTORY_PATH": str(data / "personal_history.sqlite"),
           "ROUTER_CATALOG_DIR": str(tmp_path / "catalog"), **extra_env}
    for name in ("ROUTER_LANG", "ROUTER_DEMO", "ROUTER_HOSTED"):
        env.pop(name, None)
    # The server's own output is kept: when a script fails, pytest shows its tail (with every thread's stack on CI).
    log_path = tmp_path / "server.log"
    log = log_path.open("w", encoding="utf-8")
    env.setdefault("PYTHONFAULTHANDLER", "1")
    server = subprocess.Popen([sys.executable, "-m", "streamlit", "run", "app.py", "--server.headless", "true",
                               "--server.address", "127.0.0.1", "--server.port", str(port),
                               "--browser.gatherUsageStats", "false"],
                              cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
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
        yield App(url, data, Path(env["ROUTER_HISTORY_PATH"]), bridge, discoverable)
    finally:
        if os.environ.get("CI") and os.name != "nt" and server.poll() is None:  # Windows cannot send SIGABRT
            server.send_signal(signal.SIGABRT)  # faulthandler: all thread stacks into the log
            try:
                server.wait(10)
            except subprocess.TimeoutExpired:
                pass
        if server.poll() is None:
            server.terminate()
            server.wait(10)
        log.close()
        print("--- app server log (tail) ---")
        print("\n".join(log_path.read_text(errors="replace", encoding="utf-8").splitlines()[-250:]))


def fresh_install_registry():
    """The catalog a fresh install uses (the newest bundled version, no active.json): what the app under test
    recommends from. The test process itself is pinned to the v3.3 list by tests/conftest.py."""
    import tempfile
    from src.catalog import store
    previous = os.environ.get("ROUTER_CATALOG_DIR")
    os.environ["ROUTER_CATALOG_DIR"] = tempfile.mkdtemp(prefix="fresh-catalog-")
    try:
        store._cached_frame.cache_clear()
        return store.active_registry()
    finally:
        os.environ["ROUTER_CATALOG_DIR"] = previous
        store._cached_frame.cache_clear()


@pytest.fixture
def app(tmp_path):
    with running_app(tmp_path) as started:
        yield started


@pytest.fixture
def chromium():
    with sync_api.sync_playwright() as playwright:
        try:
            browser = playwright.chromium.launch(**launch_options())
        except Exception as problem:  # pragma: no cover - depends on the machine
            if missing(problem):
                pytest.skip(SKIP_REASON)
            raise
        yield browser
        browser.close()


@pytest.fixture
def app_with_cli_logs(tmp_path):
    """A fresh app whose home folder holds only the Gemini CLI log fixture, so discovery finds the fixture."""
    import shutil

    home = tmp_path / "home"
    shutil.copytree(ROOT / "tests/fixtures/gemini_cli", home / ".gemini/tmp/project")
    with running_app(tmp_path, HOME=str(home), USERPROFILE=str(home)) as started:   # Windows reads USERPROFILE
        yield started
