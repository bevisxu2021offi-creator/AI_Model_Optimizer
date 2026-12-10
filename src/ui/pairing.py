"""The web side of one-click pairing: "Allow this browser to connect?" (spec 4.6, X3).

A small fragment checks every 2 seconds for a new request, so an already open page asks too.
"""
import streamlit as st

from src import browser_pairing
from src.i18n import error, t


def _later(request_id):
    st.session_state.setdefault("pair_later", set()).add(request_id)


def _answer(path, request_id, allow):
    try:
        browser_pairing.decide(path, request_id, allow)
    except ValueError as problem:
        st.session_state.pair_message = ("error", error(problem))
    else:
        st.session_state.pair_message = ("success", t("pair.allowed") if allow else t("pair.denied"))
    _later(request_id)


def _open(path):
    later = st.session_state.get("pair_later", set())
    return next((r for r in browser_pairing.pending_requests(path) if r["request_id"] not in later), None)


def version_gap(path):
    """O8: the paired extension is not the version this app ships."""
    gap = browser_pairing.version_gap(path)
    if gap:
        st.warning(t("v36.version_gap", extension=gap["extension"], app=gap["app"]))
        st.code("python run.py update", language="bash")  # the code block has a copy button


def ask(path):
    """Show the question while a request is open; say what happened after an answer."""
    kind, text = st.session_state.pop("pair_message", (None, None))
    if kind:
        st.toast(text)
    request = _open(path)
    st.session_state.pair_shown = request["request_id"] if request else None
    if request is None:
        return

    @st.dialog(t("pair.dialog"), on_dismiss=lambda: _later(request["request_id"]))
    def dialog():
        st.write(t("pair.body"))
        allow, deny = st.columns(2)
        choice = (True if allow.button(t("pair.allow"), type="primary", width="stretch")
                  else False if deny.button(t("pair.deny"), width="stretch") else None)
        if choice is not None:
            _answer(path, request["request_id"], choice)
            st.rerun()  # a button inside a dialog reruns only the dialog; this closes it

    dialog()


@st.fragment(run_every=2)
def watch(path):
    request = _open(path)
    if request and request["request_id"] != st.session_state.get("pair_shown"):
        st.rerun(scope="app")
