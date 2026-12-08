"""Streamlit user-facing flows: My Usage, Chrome pairing and the Demo launcher. Recommend is in src/ui/recommend.py."""
import subprocess
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

from src.browser_pairing import BrowserBridge, clear_pairing, pairing
from src.config import (BRIDGE_PORT)
from src.extension_id import EXTENSION_ID
from src.i18n import error, label, t
from src.frame import next_steps
from src.usage_report import PERIODS, display, html_report, metrics, window

TOOLS = ["ChatGPT", "Claude", "Gemini", "Claude Code", "Codex", "Gemini CLI"]
SOURCES = ["Automatic", "Current models", "Benchmark preview"]
EXAMPLES = ["code", "email", "math"]


def bridge_busy():
    return t("bridge.busy", port=BRIDGE_PORT)


@st.cache_resource
def cached_bridge(path):
    return BrowserBridge(path)


def connect_browser(path):
    bridge = cached_bridge(path)
    saved = pairing(path)
    if saved:
        st.caption(t("set.chrome.saved"))
        st.code(saved[1], language=None)
        st.caption(t("set.chrome.paste"))
        if st.button(t("set.chrome.disconnect")):
            bridge.stop()
            clear_pairing(path)
            st.rerun()
    else:
        st.caption(t("set.chrome.load"))
        with st.form("browser-pairing"):
            # The manifest's public key fixes the ID, so it is filled in; a self-packed build can still override it.
            extension = st.text_input(t("set.chrome.id"), value=EXTENSION_ID or "", help=t("set.chrome.id.help"))
            if st.form_submit_button(t("set.chrome.create")):
                try:
                    bridge.start(pairing(path, extension))
                except OSError:
                    st.error(bridge_busy())
                except ValueError as problem:
                    st.error(error(problem))
                else:
                    st.rerun()


def launch_demo():
    root = Path(__file__).resolve().parents[1]
    subprocess.Popen([sys.executable, str(root / "run.py"), "demo"], cwd=root, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


# ---------------------------------------------------------------------------- my usage

def usage_page(data, demo=False, hosted=False):
    periods = [*PERIODS, "All time"]
    period = st.selectbox(t("usage.period"), periods, index=3 if demo else 0,
                          format_func=lambda value: label("period", value))
    chosen = window(data, period)
    totals = metrics(chosen)

    def shown(name, value):
        text = display(name, value)
        return t("metric.Unavailable") if text == "Unavailable" else text

    for col, (name, value) in zip(st.columns(3), list(totals.items())[:3]):
        col.metric(label("metric", name), shown(name, value))
    for col, name in zip(st.columns(2), ["Actual cost", "Estimated cost"]):
        col.metric(label("metric", name), shown(name, totals[name]))
    if chosen.empty:
        st.info(t("usage.empty"))
        steps = [(t("usage.empty.recommend"), "Recommend"), (t("usage.empty.import"), "History")]
        if not hosted:
            steps.insert(0, (t("usage.empty.connect"), "Settings"))
        next_steps(*steps)
    else:
        chart = chosen.assign(day=pd.to_datetime(chosen.timestamp, utc=True, format="mixed", errors="coerce").dt.date)
        st.subheader(t("usage.over_time"))
        st.bar_chart(chart.groupby("day").size())
        left, right = st.columns(2)
        with left:
            st.subheader(t("usage.by_model"))
            st.bar_chart(chosen.model_id.fillna(t("usage.unknown")).value_counts())
        with right:
            st.subheader(t("usage.by_task"))
            st.bar_chart(chosen.task_category.fillna(t("usage.uncategorized")).value_counts())
        with st.expander(t("usage.cost_by_model")):
            cost = chosen.groupby(chosen.model_id.fillna(t("usage.unknown")))[["actual_cost", "estimated_cost"]].sum(min_count=1)
            st.dataframe(cost)
    st.caption(t("usage.note"))
    st.download_button(t("usage.export_html"), html_report(chosen, period, demo), "ai-usage-report.html", "text/html")
    with st.expander(t("usage.export_data")):
        st.download_button(t("usage.download_csv"),
                           chosen.drop(columns=["source_event_id"], errors="ignore").to_csv(index=False),
                           "ai-usage.csv", "text/csv")
