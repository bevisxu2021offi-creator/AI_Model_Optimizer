import os
import tempfile


def pytest_configure(config):
    # Keep every test (including app page tests) away from the real per-user data folder.
    os.environ["ROUTER_DATA_DIR"] = tempfile.mkdtemp(prefix="ai-optimizer-tests-")
    os.environ.pop("ROUTER_HISTORY_PATH", None)
    os.environ.pop("ROUTER_DEMO", None)
    os.environ.pop("ROUTER_HOSTED", None)
    # No 240 MB model download inside tests; tests that need embeddings install a fake encoder.
    os.environ["ROUTER_EMBEDDINGS"] = "0"
    # Tests look widgets up by their English labels; test_pages checks the Chinese default separately.
    os.environ["ROUTER_LANG"] = "en"
