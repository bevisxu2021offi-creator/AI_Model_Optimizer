import os
import tempfile


def pytest_configure(config):
    # Keep every test (including app page tests) away from the real per-user data folder.
    os.environ["ROUTER_DATA_DIR"] = tempfile.mkdtemp(prefix="ai-optimizer-tests-")
    os.environ.pop("ROUTER_HISTORY_PATH", None)
    os.environ.pop("ROUTER_DEMO", None)
    os.environ.pop("ROUTER_HOSTED", None)
