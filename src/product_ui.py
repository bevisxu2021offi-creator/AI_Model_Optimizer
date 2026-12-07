"""Streamlit user-facing flows for V3.1."""
import json
import sqlite3
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

import pandas as pd
import streamlit as st

from src.browser_pairing import BrowserBridge, clear_pairing, pairing
from src.collectors.base import database
from src.config import BRIDGE_PORT, DEFAULT_BUDGET, DEFAULT_QUALITY_FLOOR, DEMO_PORT, DEMO_TASKS_PATH, RATING_SCORES
from src.decisions import save_recommendation
from src.hosting import demo_launch_supported
from src.quick_recommend import PRIORITIES, recommendation
from src.state import load_registry
from src.usage_report import PERIODS, display, html_report, metrics, window

TOOLS = ["ChatGPT", "Claude", "Gemini", "Claude Code", "Codex", "Gemini CLI"]
BRIDGE_BUSY = (f"Browser bridge port {BRIDGE_PORT} is already in use, so Chrome cannot connect. "
               "Close any `python -m src.collectors.browser_bridge` window or other copy of AI Optimizer, then reload.")


@st.cache_resource
def cached_bridge(path):
    return BrowserBridge(path)


def connect_browser(path):
    bridge = cached_bridge(path)
    saved = pairing(path)
    if saved:
        st.caption("Chrome pairing saved. The local bridge starts with this app.")
        st.code(saved[1], language=None)
        st.caption("Paste this code into the extension’s Settings. Keep it private.")
        if st.button("Disconnect Chrome"):
            bridge.stop()
            clear_pairing(path)
            st.rerun()
    else:
        st.caption("Load the extension from the extensions/chrome folder in Chrome Developer mode.")
        with st.form("browser-pairing"):
            extension = st.text_input("Extension ID", help="Copy the ID shown in the extension’s Settings.")
            if st.form_submit_button("Create pairing code"):
                try:
                    bridge.start(pairing(path, extension))
                except OSError:
                    st.error(BRIDGE_BUSY)
                except ValueError as error:
                    st.error(str(error))
                else:
                    st.rerun()


def onboarding_done(path, finish=False):
    with database(path) as db:
        db.execute("CREATE TABLE IF NOT EXISTS ux_preferences(key TEXT PRIMARY KEY,value TEXT)")
        if finish:
            db.execute("INSERT OR REPLACE INTO ux_preferences VALUES('onboarding','complete')")
        return bool(db.execute("SELECT 1 FROM ux_preferences WHERE key='onboarding'").fetchone())


def launch_demo():
    root = Path(__file__).resolve().parents[1]
    subprocess.Popen([sys.executable, str(root / "run.py"), "demo"], cwd=root, start_new_session=True,
                     stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)


def onboarding(path, hosted=False):
    st.markdown("## Start here")
    stage = st.session_state.get("onboarding", 0)
    if stage == 0:
        st.write("Get a model recommendation from local evidence, then connect your tools when you are ready.")
        if st.button("Start using", type="primary"):
            st.session_state.onboarding = 1
            st.rerun()
        if demo_launch_supported(hosted)[0] and st.button("Try Demo"):
            launch_demo()
            st.link_button("Open Demo", f"http://127.0.0.1:{DEMO_PORT}/")
        if st.button("Skip setup"):
            onboarding_done(path, finish=True)
            st.rerun()
        return
    if stage == 1:
        st.multiselect("Which AI tools do you use?", TOOLS, key="setup_tools")
    elif stage == 2:
        st.write("You can connect browser tools and local logs in Settings after your first recommendation.")
        if st.session_state.get("setup_tools"):
            st.caption(", ".join(st.session_state.setup_tools))
    elif stage == 3:
        st.write("Your task is processed locally. Collection stays off until you explicitly enable a source.")
    if st.button("Continue to recommendation" if stage == 3 else "Continue", type="primary"):
        if stage == 3:
            onboarding_done(path, finish=True)
        else:
            st.session_state.onboarding = stage + 1
        st.rerun()


def recommend_page(path, demo=False):
    if demo and st.button("Load example task"):
        st.session_state.quick_task = json.loads(DEMO_TASKS_PATH.read_text())["Coding"]
    st.caption("Find the right AI for your next task.")
    with st.form("quick-recommend"):
        task = st.text_area("What do you want to accomplish?", key="quick_task",
                            placeholder="Help me check this project plan for risks…", max_chars=6000)
        priority = st.radio("Priority", PRIORITIES, horizontal=True)
        with st.expander("Advanced Options"):
            budget = st.number_input("Maximum budget (USD)", min_value=0., value=DEFAULT_BUDGET, format="%.6f")
            floor = st.slider("Minimum estimated quality", 0., 1., DEFAULT_QUALITY_FLOOR, .01)
            source = st.selectbox("Evidence", ["Automatic", "Current models", "Benchmark preview"],
                                  disabled=demo, index=2 if demo else 0)
            st.caption("For capacity, reasoning, privacy, tools or batch constraints, use Advanced routing in More.")
        submitted = st.form_submit_button("Recommend", type="primary")
    if submitted:
        st.session_state.pop("quick_result", None)
        try:
            with st.spinner("Finding an eligible model…"):
                result = recommendation(path, task, priority, budget, floor, source, demo)
        except (ValueError, OSError, sqlite3.Error) as error:
            st.error(str(error))
        else:
            st.session_state.quick_result = (task, priority, result)
    if "quick_result" not in st.session_state:
        return
    prompt, chosen_priority, result = st.session_state.quick_result
    model = result["recommendation"]
    if model is None:
        st.warning(result["reason"])
        if result["tools"]:
            st.caption("Required tools: " + ", ".join(result["tools"]))
        st.caption("Your limits stayed in effect. Review the evidence in Models or use Advanced routing in More.")
        return
    with st.container(border=True):
        st.caption("BENCHMARK PREVIEW" if model["historical"] else "RECOMMENDATION")
        st.subheader(model["label"])
        if model["historical"]:
            st.caption("Historical configuration. Live availability is unverified.")
        st.write(f"**Why this model?** It fits your limits and ranks highest for {chosen_priority.lower()}.")
        st.write(f"**Estimated cost** ${model['cost']:.6f} · **Estimated quality** {model['quality']:.0%}")
        st.caption(f"{model['evidence']} · {result['category'].title()} · {result['difficulty'].title()} task")
        if model["samples"]:
            st.caption(f"Evidence count: {model['samples']}")
        if model["destination"]:
            st.link_button("Open AI provider", model["destination"], help="Choose the exact model on the provider if available.")
    with st.expander("Copy prompt"):
        st.code(prompt, language=None)
    with st.expander("View alternatives"):
        if result["alternatives"]:
            st.dataframe(pd.DataFrame(result["alternatives"])[["label","quality","cost","evidence"]],
                         column_config={"label":"Model","quality":st.column_config.NumberColumn("Quality",format="percent"),
                                        "cost":st.column_config.NumberColumn("Est. cost",format="$%.6f"),
                                        "evidence":"Evidence"}, hide_index=True)
        else:
            st.caption("No other configuration meets the current limits.")
    task_id = result.get("saved_task")
    if not task_id and st.button("Save recommendation"):
        with database(path) as db:
            result["saved_task"] = save_recommendation(db,result["category"],result["difficulty"],len(prompt),
                                                      model["model"],model["cost"],model["quality"],model["environment"],None)
        st.rerun()
    if result.get("saved_task"):
        st.caption("Recommendation saved to History.")
    with st.expander("Record result"):
        st.caption("Rate the model you actually used. Historical previews may not be available today.")
        registry = load_registry()
        model_labels = registry.display_name.to_dict()
        models = list(model_labels) + ([model["model"]] if demo else [])
        with st.form("record-quick"):
            actual = st.selectbox("Model used", models, index=None, format_func=lambda item: model_labels.get(item,item))
            rating = st.radio("How did it go?", list(RATING_SCORES), horizontal=True)
            if st.form_submit_button("Save result"):
                if not actual:
                    st.error("Choose the model you used.")
                else:
                    score = RATING_SCORES[rating]
                    with database(path) as db:
                        db.execute("""INSERT INTO history(task_id,timestamp,task_category,task_difficulty,
                                   model_recommended,model_used,quality_score) VALUES(?,?,?,?,?,?,?)""",
                                   (str(uuid4()),datetime.now(timezone.utc).isoformat(),result["category"],
                                    result["difficulty"],model["model"],actual,score))
                    st.success("Result saved. Future recommendations can use this feedback.")


def usage_page(data, demo=False):
    period = st.selectbox("Period", [*PERIODS, "All time"], index=3 if demo else 0)
    chosen = window(data, period)
    totals = metrics(chosen)
    for col, (label,value) in zip(st.columns(3),list(totals.items())[:3]):
        col.metric(label, display(label,value))
    for col, label in zip(st.columns(2),["Actual cost","Estimated cost"]):
        col.metric(label,display(label,totals[label]))
    if chosen.empty:
        st.info("No activity in this period. Connect an AI tool in Settings or select a wider period.")
    else:
        chart = chosen.assign(day=pd.to_datetime(chosen.timestamp,utc=True,format="mixed",errors="coerce").dt.date)
        st.subheader("Activity over time")
        st.bar_chart(chart.groupby("day").size())
        left,right = st.columns(2)
        with left:
            st.subheader("By model")
            st.bar_chart(chosen.model_id.fillna("Unknown").value_counts())
        with right:
            st.subheader("By task")
            st.bar_chart(chosen.task_category.fillna("Uncategorized").value_counts())
        with st.expander("Cost by model"):
            cost = chosen.groupby(chosen.model_id.fillna("Unknown"))[["actual_cost","estimated_cost"]].sum(min_count=1)
            st.dataframe(cost)
    st.caption("Measured and estimated numbers are shown separately. Missing usage or billing is shown as unavailable.")
    st.download_button("Export report (HTML)",html_report(chosen,period,demo),"ai-usage-report.html","text/html")
    with st.expander("Export activity data"):
        st.download_button("Download CSV",chosen.drop(columns=["source_event_id"],errors="ignore").to_csv(index=False),
                           "ai-usage.csv","text/csv")
