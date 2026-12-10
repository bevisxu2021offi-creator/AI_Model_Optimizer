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
    # Never touch the real system keychain from tests; tests that need one install an in-memory stand-in.
    os.environ["PYTHON_KEYRING_BACKEND"] = "keyring.backends.fail.Keyring"
    # Tests look widgets up by their English labels; test_pages checks the Chinese default separately.
    os.environ["ROUTER_LANG"] = "en"
    # Catalog versions applied on this computer (data/catalog/active.json) must not change test results.
    os.environ["ROUTER_CATALOG_DIR"] = tempfile.mkdtemp(prefix="ai-optimizer-catalog-")
    # A catalog apply or rollback rewrites the generated shared files (D5); in tests they go to a temp folder.
    os.environ["ROUTER_SHARED_OUT"] = tempfile.mkdtemp(prefix="ai-optimizer-shared-")
    # The v3.3 tests were written against the 8-model v3.3 list; pin it here. A new install uses the newest
    # bundled catalog (src/catalog/store.py); tests of that use their own empty ROUTER_CATALOG_DIR.
    with open(os.path.join(os.environ["ROUTER_CATALOG_DIR"], "active.json"), "w", encoding="utf-8") as file:
        file.write('{"active": "legacy", "history": [], "dismissed": []}\n')
