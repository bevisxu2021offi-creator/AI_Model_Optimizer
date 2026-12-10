"""O13: the app only listens on this computer, and every bridge path that does something checks the extension's
origin and its token. A new path added to PRODUCT_PATHS is covered here automatically."""
import ast
from pathlib import Path

import pytest

from src import browser_pairing as pairing_store
from src.collectors.browser_bridge import PRODUCT_PATHS
from tests.test_v33_pairing import ORIGIN, bridge, post  # noqa: F401  (bridge is a fixture)

ROOT = Path(__file__).resolve().parents[1]


@pytest.mark.parametrize("path", sorted(PRODUCT_PATHS | {"/events"}))
def test_every_path_refuses_without_the_token(bridge, path):  # noqa: F811
    assert post(bridge, path)[0] == 403
    assert post(bridge, path, token="guess")[0] == 403


@pytest.mark.parametrize("path", sorted(PRODUCT_PATHS | {"/events"}))
def test_every_path_refuses_other_origins_even_with_the_token(bridge, path):  # noqa: F811
    request_id = post(bridge, "/pair-request")[1]["request_id"]
    pairing_store.decide(bridge.db, request_id, allow=True)
    token = pairing_store.pairing(bridge.db)[1]
    assert post(bridge, "/status", token=token)[0] == 200
    for origin in ("https://example.com", "null", "chrome-extension://" + "b" * 32):
        assert post(bridge, path, origin=origin, token=token)[0] == 403, (path, origin)


def test_bridge_listens_on_loopback_only(tmp_path):
    server = pairing_store.BrowserBridge(tmp_path / "b.sqlite")
    try:
        server.start(app_port=8512, port=0)
        assert server.server.server_address[0] == "127.0.0.1"
    finally:
        server.stop()


def test_app_server_listens_on_loopback_only():
    """run.py starts Streamlit with --server.address 127.0.0.1 (the Docker image is the one exception: a
    container has to listen on its own interface for port mapping)."""
    tree = ast.parse((ROOT / "run.py").read_text(encoding="utf-8"))
    lists = [node for node in ast.walk(tree) if isinstance(node, ast.List)
             and any(isinstance(e, ast.Constant) and e.value == "streamlit" for e in node.elts)]
    assert lists, "the Streamlit command moved; update this test"
    for command in lists:
        values = [e.value for e in command.elts if isinstance(e, ast.Constant)]
        assert values[values.index("--server.address") + 1] == "127.0.0.1"
