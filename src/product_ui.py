"""Streamlit user-facing flows: onboarding tip, quick recommendation, My Usage and Chrome pairing."""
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
from src.config import (BRIDGE_PORT, CATEGORIES, DEFAULT_BUDGET, DEFAULT_QUALITY_FLOOR, DEMO_PORT,
                        RATING_SCORES, RETRY_BUDGET, RETRY_QUALITY_FLOOR)
from src.decisions import save_recommendation
from src.hosting import demo_launch_supported
from src.demo import demo_tasks
from src.extension_id import EXTENSION_ID
from src.i18n import error, label, lang, t
from src.navigation import go, next_steps
from src.quick_recommend import PRIORITIES, recommendation
from src.state import load_registry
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
    """The three-step introduction as a dismissible tip bar. It never blocks the recommendation form."""
    stage = st.session_state.get("onboarding", 0)
    with st.container(border=True):
        st.markdown(f"**{t('onb.title')}** {t(f'onb.{stage}')}")
        if stage == 1:
            st.multiselect(t("onb.1"), TOOLS, key="setup_tools", label_visibility="collapsed")
        elif stage == 2 and st.session_state.get("setup_tools"):
            st.caption(", ".join(st.session_state.setup_tools))
        primary, demo_column, skip = st.columns([1, 1, 1])
        start = t("onb.start") if stage == 0 else t("onb.finish") if stage == 3 else t("onb.next")
        if primary.button(start, key="onb-primary"):
            if stage == 3:
                onboarding_done(path, finish=True)
            else:
                st.session_state.onboarding = stage + 1
            st.rerun()
        if demo_launch_supported(hosted)[0] and demo_column.button(t("onb.demo")):
            launch_demo()
            demo_column.link_button(t("demo.open"), f"http://127.0.0.1:{DEMO_PORT}/")
        if skip.button(t("onb.skip"), key="onb-skip"):
            onboarding_done(path, finish=True)
            st.rerun()


# ---------------------------------------------------------------------------- recommendation

def _fill(text):
    st.session_state.quick_task = text


def _retry(**changes):
    """Retry buttons: change the form's own widgets, then recommend again on the next run."""
    for key, value in changes.items():
        st.session_state[key] = value
    st.session_state.quick_autorun = True


def _category_changed():
    st.session_state.quick_category_override = st.session_state.quick_category
    st.session_state.quick_autorun = True


def _save_rating(path, result, actual, rating):
    with database(path) as db:
        db.execute("""INSERT INTO history(task_id,timestamp,task_category,task_difficulty,
                   model_recommended,model_used,quality_score) VALUES(?,?,?,?,?,?,?)""",
                   (str(uuid4()), datetime.now(timezone.utc).isoformat(), result["category"],
                    result["difficulty"], result["recommendation"]["model"], actual, RATING_SCORES[rating]))


def _rate_click(path, result, rating):
    _save_rating(path, result, result["recommendation"]["model"], rating)
    st.session_state.quick_rated = rating


def _defaults(demo):
    st.session_state.setdefault("quick_budget", DEFAULT_BUDGET)
    st.session_state.setdefault("quick_floor", DEFAULT_QUALITY_FLOOR)
    st.session_state.setdefault("quick_priority", PRIORITIES[0])
    st.session_state.setdefault("quick_source", SOURCES[0])
    if demo:
        st.session_state.quick_source = "Benchmark preview"


def _examples(demo):
    if demo:
        st.button(t("rec.demo_example"), on_click=_fill, args=(demo_tasks(lang())["Coding"],))
    examples = st.columns([1.2, 1, 1, 1])
    examples[0].caption(t("rec.examples"))
    for column, name in zip(examples[1:], EXAMPLES):
        column.button(t(f"rec.ex.{name}"), on_click=_fill, args=(t(f"rec.ex.{name}.text"),), key=f"example-{name}")


def recommend_page(path, demo=False, hosted=False, show_onboarding=False):
    """Layout, top to bottom: intro (onboarding tip + examples) → result → task form.

    The result sits above the form so the recommended model is on the first screen. Once a recommendation
    exists, quick_collapsed hides the onboarding tip for this session and folds the examples into an expander.
    The containers are filled after the form is processed, so they already reflect this run's result.
    """
    _defaults(demo)
    st.caption(t("rec.tagline"))
    intro, results = st.container(), st.container()
    with st.form("quick-recommend"):
        task = st.text_area(t("rec.task"), key="quick_task", placeholder=t("rec.placeholder"), max_chars=6000)
        priority = st.radio(t("rec.priority"), PRIORITIES, key="quick_priority", horizontal=True,
                            format_func=lambda value: label("prio", value))
        with st.expander(t("rec.advanced")):
            budget = st.number_input(t("rec.budget"), min_value=0., format="%.6f", key="quick_budget",
                                     help=t("rec.budget.help"))
            st.caption(t("rec.budget.explain"))
            floor = st.slider(t("rec.floor"), 0., 1., step=.01, key="quick_floor", help=t("rec.floor.help"))
            st.caption(t("rec.floor.explain", floor=floor, pct=floor))
            source = st.selectbox(t("rec.source"), SOURCES, key="quick_source", disabled=demo,
                                  format_func=lambda value: label("src", value), help=t("rec.source.help"))
            st.caption(t("rec.more_constraints"))
        submitted = st.form_submit_button(t("rec.submit"), type="primary")
    autorun = st.session_state.pop("quick_autorun", False)
    if submitted:
        st.session_state.pop("quick_category_override", None)
    if submitted or autorun:
        st.session_state.pop("quick_result", None)
        st.session_state.pop("quick_rated", None)
        try:
            with results, st.spinner(t("rec.spinner")):
                result = recommendation(path, task, priority, budget, floor, source, demo,
                                        category=st.session_state.get("quick_category_override"))
        except (ValueError, OSError, sqlite3.Error) as problem:
            with results:
                st.error(error(problem))
        else:
            st.session_state.quick_result = (task, priority, result)
            st.session_state.quick_category = result["category"]
            st.session_state.quick_collapsed = True
    with intro:
        if st.session_state.get("quick_collapsed"):
            with st.expander(t("rec.examples.more")):
                _examples(demo)
        else:
            if show_onboarding:
                onboarding(path, hosted)
            _examples(demo)
    if "quick_result" not in st.session_state:
        return
    with results:
        _show_result(path, demo, budget, floor, source)


def _show_result(path, demo, budget, floor, source):
    prompt, chosen_priority, result = st.session_state.quick_result
    model = result["recommendation"]
    status = result.get("evidence_status")
    if status == "out_of_distribution" or (status == "embeddings_off" and model is not None
                                           and model["evidence"] == "Historical benchmark category averages"):
        st.warning(t(f"rec.evidence.{status}", similarity=result.get("nearest_similarity") or 0))
    if model is not None:
        result_card(path, result, model, chosen_priority)
    st.selectbox(t("rec.category"), CATEGORIES, key="quick_category", on_change=_category_changed,
                 format_func=lambda value: label("cat", value), help=t("rec.category.help"))
    if result.get("category_uncertain") and "quick_category_override" not in st.session_state:
        st.caption(t("rec.category.unsure"))
    if model is None:
        no_result(result, budget, floor, source)
        return
    with st.expander(t("rec.details")):
        st.caption(t("rec.details.text", evidence=label("basis", model["evidence"]),
                     category=label("cat", result["category"]), difficulty=label("difficulty", result["difficulty"])))
        if model["samples"]:
            st.caption(t("rec.details.count", count=model["samples"]))
    with st.expander(t("rec.alternatives")):
        if result["alternatives"]:
            st.dataframe(pd.DataFrame(result["alternatives"])[["label", "quality", "cost", "evidence"]],
                         column_config={"label": t("col.model"),
                                        "quality": st.column_config.NumberColumn(t("col.quality"), format="percent"),
                                        "cost": st.column_config.NumberColumn(t("col.cost"), format="$%.6f"),
                                        "evidence": t("col.evidence")}, hide_index=True)
        else:
            st.caption(t("rec.alternatives.none"))
    with st.expander(t("rec.copy")):
        st.code(prompt, language=None)
    if not result.get("saved_task") and st.button(t("rec.save")):
        with database(path) as db:
            result["saved_task"] = save_recommendation(db, result["category"], result["difficulty"], len(prompt),
                                                       model["model"], model["cost"], model["quality"],
                                                       model["environment"], None)
        st.rerun()
    if result.get("saved_task"):
        st.caption(t("rec.saved"))
    record_result(path, result, model, demo)
    st.divider()


def result_card(path, result, model, priority):
    """Name → one-line reason → cost and quality → Go → one-click rating."""
    with st.container(border=True):
        st.caption(t("rec.badge_hist") if model["historical"] else t("rec.badge"))
        st.markdown(f"## {model['label']}")
        st.write(t("rec.why", priority=label("prio", priority)))
        cost, quality = st.columns(2)
        cost.metric(t("rec.cost"), f"${model['cost']:.6f}")
        quality.metric(t("rec.quality"), f"{model['quality']:.0%}")
        if model["destination"]:
            st.link_button(t("rec.go"), model["destination"], help=t("rec.go.help"), type="primary")
        if model["historical"]:
            historical_note(result)
        st.write(f"**{t('rec.feedback')}**")
        buttons = st.columns(len(RATING_SCORES) + 2)
        for column, rating in zip(buttons, RATING_SCORES):
            column.button(label("rate", rating), key=f"rate-{rating}", on_click=_rate_click, args=(path, result, rating))
        if st.session_state.get("quick_rated"):
            st.success(t("rec.feedback.saved"))


def _add_evidence():
    st.session_state.open_catalog = True
    go("Settings")


def historical_note(result):
    """A 2023–24 benchmark model: say so, list current catalog models instead, and point to where evidence goes."""
    st.info(t("rec.hist_note"))
    alternatives = result.get("current_alternatives", [])
    st.markdown(f"**{t('rec.current_alts')}**")
    if alternatives:
        frame = pd.DataFrame(alternatives)[["label", "provider", "cost"]]
        st.dataframe(frame, hide_index=True, column_config={
            "label": t("col.model"), "provider": t("col.provider"),
            "cost": st.column_config.NumberColumn(t("col.cost"), format="$%.6f")})
        st.caption(t("rec.current_alts.note"))
    else:
        st.caption(t("rec.current_alts.none"))
    st.button(t("rec.add_evidence"), on_click=_add_evidence)


def record_result(path, result, model, demo):
    with st.expander(t("rec.record")):
        st.caption(t("rec.record.caption"))
        registry = load_registry()
        model_labels = registry.display_name.to_dict()
        models = list(model_labels) + ([model["model"]] if demo else [])
        with st.form("record-quick"):
            actual = st.selectbox(t("rec.record.model"), models, index=None,
                                  format_func=lambda item: model_labels.get(item, item))
            rating = st.radio(t("rec.record.rating"), list(RATING_SCORES), horizontal=True,
                              format_func=lambda value: label("rate", value))
            if st.form_submit_button(t("rec.record.save")):
                if not actual:
                    st.error(t("rec.record.missing"))
                else:
                    _save_rating(path, result, actual, rating)
                    st.success(t("rec.feedback.saved"))


def no_result(result, budget, floor, source):
    """Say why in plain words and offer one-click retries with relaxed settings."""
    code = result.get("reason_code") or "solver"
    st.warning(t(f"none.{code}", tools=", ".join(result.get("tools", []))))
    st.caption(t("none.kept"))
    retries = []
    if budget < RETRY_BUDGET and code in {"budget", "budget_and_quality", "solver"}:
        retries.append((t("retry.budget", value=RETRY_BUDGET), {"quick_budget": RETRY_BUDGET}))
    if floor > RETRY_QUALITY_FLOOR and code in {"quality", "budget_and_quality", "solver"}:
        retries.append((t("retry.quality", value=RETRY_QUALITY_FLOOR), {"quick_floor": RETRY_QUALITY_FLOOR}))
    if source != "Benchmark preview" and not result.get("tools"):
        retries.append((t("retry.benchmark"), {"quick_source": "Benchmark preview"}))
    if retries:
        for column, (text, change) in zip(st.columns(len(retries)), retries):
            column.button(text, on_click=_retry, kwargs=change, key=f"retry-{text}")
    if result.get("tools"):
        st.button(t("retry.models"), on_click=go, args=("Models",))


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
