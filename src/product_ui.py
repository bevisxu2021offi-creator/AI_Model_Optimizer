"""Streamlit flows shared by several pages: the Chrome pairing bridge and the Demo launcher."""
import subprocess
import sys
from pathlib import Path

import streamlit as st

from src.browser_pairing import BrowserBridge, clear_pairing, pairing
from src.config import BRIDGE_PORT
from src.extension_id import EXTENSION_ID
from src.i18n import t


def bridge_busy():
    return t("bridge.busy", port=BRIDGE_PORT, port_end=BRIDGE_PORT + 9)


def cached_bridge(path):
    return _cached_bridge(path, BrowserBridge.API)


@st.cache_resource
def _cached_bridge(path, api):
    return BrowserBridge(path)


cached_bridge.clear = _cached_bridge.clear


def connect_browser(path):
    """Connected or not. Connecting starts in the extension ("Connect AI Optimizer"); this app then asks."""
    saved = pairing(path)
    if saved:
        st.success(t("set.chrome.connected"))
        if st.button(t("set.chrome.disconnect")):
            clear_pairing(path)
            st.rerun()
    else:
        st.caption(t("set.chrome.howto"))
    st.caption(t("set.chrome.id.note", id=EXTENSION_ID))


def launch_demo():
    root = Path(__file__).resolve().parents[1]
    subprocess.Popen([sys.executable, str(root / "run.py"), "demo"], cwd=root, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
