"""Hosted mode: no local bridge, no local-file settings, and one database per browser session."""
import sqlite3
from contextlib import closing
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import browser_pairing, hosting

APP = str(Path(__file__).resolve().parents[1] / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def open_page(at, page):
    radio = at.sidebar.radio[0] if page in at.sidebar.radio[0].options else at.sidebar.radio[1]
    radio.set_value(page)
    return run(at)


def test_hosted_flag_sources(monkeypatch):
    monkeypatch.delenv("ROUTER_HOSTED", raising=False)
    assert not hosting.hosted({})
    assert hosting.hosted({"hosted": True})
    assert hosting.hosted({"hosted": "true"})
    assert not hosting.hosted({"hosted": False})
    assert hosting.hosted({"ROUTER_HOSTED": "1"})
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    assert hosting.hosted({})


@pytest.fixture
def paired(monkeypatch):
    """Pretend Chrome was paired and record bridge starts instead of opening a port."""
    starts = []
    # Import product_ui first so its own `from src.browser_pairing import pairing` binds the real function;
    # then patch both names. Otherwise the fake would stay bound in product_ui after this test.
    import src.product_ui as product_ui
    fake = lambda path, extension=None: ("a" * 32, "token")  # noqa: E731
    monkeypatch.setattr(browser_pairing, "pairing", fake)
    monkeypatch.setattr(product_ui, "pairing", fake)
    monkeypatch.setattr(browser_pairing.BrowserBridge, "start", lambda self, config, port=None: starts.append(config))
    return starts


def test_bridge_starts_locally_but_never_when_hosted(paired, tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "local.sqlite"))
    monkeypatch.delenv("ROUTER_HOSTED", raising=False)
    run(AppTest.from_file(APP, default_timeout=120))
    assert paired, "control: the local app starts the bridge when paired"
    paired.clear()
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    at = run(AppTest.from_file(APP, default_timeout=120))
    open_page(at, "Settings")
    assert paired == []


def test_hosted_hides_local_machine_features(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    at = run(AppTest.from_file(APP, default_timeout=120))
    assert any("Trial version" in w.value for w in at.warning)
    open_page(at, "Settings")
    text = " ".join([*(e.label for e in at.expander), *(s.value for s in at.subheader),
                     *(b.label for b in at.button), *(c.label for c in at.checkbox), *(t.label for t in at.text_input)])
    for hidden in ("Connect tools", "Create pairing code", "Authorized log path", "Check public catalog now",
                   "Delete usage metadata", "Confirm deletion and pause of all usage sources"):
        assert hidden not in text
    open_page(at, "History")
    assert "Delete all personal history" not in [b.label for b in at.button]
    assert "Launch offline Demo" not in [b.label for b in at.sidebar.button]


def history_rows(session_id):
    path = hosting.sessions_dir() / f"{session_id}.sqlite"
    with closing(sqlite3.connect(path)) as db:
        return db.execute("SELECT model_used FROM history").fetchall()


def test_two_hosted_sessions_do_not_share_data(monkeypatch):
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    first = run(AppTest.from_file(APP, default_timeout=120))
    second = run(AppTest.from_file(APP, default_timeout=120))
    a, b = first.session_state[hosting.SESSION_KEY], second.session_state[hosting.SESSION_KEY]
    assert a != b
    open_page(first, "History")
    next(btn for btn in first.button if btn.label == "Save rating").click()
    run(first)
    assert len(history_rows(a)) == 1
    open_page(second, "History")
    assert history_rows(b) == []
    assert all(frame.value.empty for frame in second.dataframe)


def test_old_session_databases_are_pruned(tmp_path, monkeypatch):
    import os
    monkeypatch.setattr(hosting, "sessions_dir", lambda: tmp_path)
    old, fresh = tmp_path / "old.sqlite", tmp_path / "fresh.sqlite"
    old.write_text(""); fresh.write_text("")
    os.utime(old, (0, 0))
    hosting.prune_sessions()
    assert not old.exists() and fresh.exists()
