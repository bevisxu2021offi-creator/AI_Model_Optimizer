"""History: recommendation log, linked executions, ratings and imports."""

import pandas as pd
import streamlit as st

from src.collectors.base import database, store
from src.collectors.history_import import records
from src.decisions import link_execution
from src.state import save_ratings
from src.task_analyzer import CATEGORIES
from src.usage_cost import estimated_text_cost
from src.i18n import error as translate, t
from src.navigation import next_steps

FIELDS = ["task_category", "model_used", "quality_score"]


def render(ctx):
    db_path = ctx.db_path
    usage = ctx.state.usage
    history = ctx.state.history
    registry = ctx.state.registry
    all_models = ctx.state.all_models
    st.subheader("Personal History")
    with database(db_path) as db:
        recommendation_log = pd.read_sql_query(
            "SELECT r.task_id,r.recommended_model,r.estimated_quality,t.category "
            "FROM recommendations r JOIN tasks t USING(task_id) ORDER BY r.created_at DESC LIMIT 100", db)
    if not recommendation_log.empty:
        st.dataframe(recommendation_log, hide_index=True)
    pending = usage[usage["task_id"].isna()]
    if not recommendation_log.empty and not pending.empty:
        with st.form("link-usage"):
            task_id = st.selectbox("Task to link", recommendation_log.task_id)
            event_id = st.selectbox("Usage event to link", pending.event_id)
            if st.form_submit_button("Link observed usage"):
                with database(db_path) as db:
                    link_execution(db, int(event_id), task_id)
                st.rerun()
    linked = usage[usage["task_id"].notna() & usage["model_id"].notna()
                   & usage["task_id"].isin(recommendation_log.task_id)]
    if not linked.empty:
        with st.form("observed-result"):
            event = st.selectbox("Score a linked execution", linked.event_id,
                                 format_func=lambda event: f"{event} · {linked.set_index('event_id').at[event, 'model_id']}")
            observed_score = st.slider("Execution quality rating", 0.0, 1.0, 0.5, 0.05)
            if st.form_submit_button("Save execution feedback"):
                actual = linked.set_index("event_id").loc[event]
                category = recommendation_log.set_index("task_id").at[actual.task_id, "category"]
                with database(db_path) as db:
                    db.execute("UPDATE usage_events SET quality_score=?, quality_measurement='user_rating', "
                               "task_category=COALESCE(task_category,?) WHERE event_id=?",
                               (observed_score, category, int(event)))
                st.rerun()
    if history.empty:
        st.info(t("history.empty"))
        steps = [(t("usage.empty.recommend"), "Recommend")]
        if not ctx.hosted:
            steps.append((t("usage.empty.connect"), "Settings"))
        next_steps(*steps)
    query = st.text_input("Search ratings by category or model")
    selected_history = history[history["task_category"].fillna("").str.contains(query, case=False, regex=False)
                               | history["model_used"].fillna("").str.contains(query, case=False, regex=False)]
    st.dataframe(selected_history, hide_index=True)
    st.subheader("Import usage metadata")
    event_file = st.file_uploader("Usage CSV or JSON", type=["csv", "json"], key="usage-file")
    if event_file:
        try:
            preview = list(records(event_file.getvalue(), event_file.name.rsplit(".", 1)[-1].lower()))
            for item in preview:
                model = item.get("model_id")
                if (item.get("environment") == "OpenAI Responses API" and model in registry.index
                        and registry.at[model, "provider"] == "OpenAI"
                        and not {"actual_cost", "estimated_cost"} & item.keys()):
                    estimate = estimated_text_cost(item, registry.loc[model])
                    if estimate is not None:
                        item.update(estimated_cost=estimate, cost_measurement="estimated_current_api_rate")
            st.dataframe(pd.DataFrame(preview[:10]), hide_index=True)
            if st.button("Import usage"):
                with database(db_path) as db:
                    st.success(f"Imported {store(db, 'Metadata import', preview)} events.")
        except (ValueError, TypeError, UnicodeError, OverflowError) as error:
            st.error(translate(error))
    selected_history = selected_history.dropna(subset=["model_used", "quality_score"])
    if not selected_history.empty:
        rating_id = st.selectbox("Select a rating to edit or delete", selected_history["task_id"],
                                 index=None, format_func=lambda key: (
                                     selected_history.set_index("task_id").at[key, "model_used"] + " · " + key[:8]))
        if rating_id:
            with st.form("edit-rating"):
                old = float(selected_history.set_index("task_id").at[rating_id, "quality_score"])
                revised = st.slider("Revised quality rating", 0.0, 1.0, old, 0.05)
                save = st.form_submit_button("Update selected rating")
                remove = st.form_submit_button("Delete selected rating")
                if save or remove:
                    with database(db_path) as db:
                        if save:
                            db.execute("UPDATE history SET quality_score=? WHERE task_id=?", (revised, rating_id))
                        else:
                            db.execute("DELETE FROM history WHERE task_id=?", (rating_id,))
                    st.rerun()
    with st.form("feedback", clear_on_submit=True):
        category = st.selectbox("Feedback category", CATEGORIES)
        model = st.selectbox("Exact model used", all_models)
        score = st.slider("Personal quality rating", 0.0, 1.0, 0.5, 0.05)
        if st.form_submit_button("Save rating"):
            save_ratings(db_path, [(category, model, score)])
            st.rerun()
    st.caption("CSV columns: task_category, model_used, quality_score.")
    upload = st.file_uploader("Import personal ratings", type="csv")
    if st.button("Import CSV", disabled=upload is None):
        try:
            frame = pd.read_csv(upload, usecols=FIELDS)[FIELDS]
            frame["quality_score"] = pd.to_numeric(frame["quality_score"], errors="coerce")
            if (frame.empty or not frame["task_category"].isin(CATEGORIES).all()
                    or not frame["model_used"].isin(all_models).all()
                    or not frame["quality_score"].between(0, 1).all()):
                raise ValueError("Use known categories, exact model IDs and scores from 0 to 1.")
        except ValueError as error:
            st.error(translate(error))
        else:
            import hashlib
            signature = hashlib.sha256(upload.getvalue()).hexdigest()
            save_ratings(db_path, frame.itertuples(index=False, name=None),
                         [f"ratings:{signature}:{i}" for i in range(len(frame))])
            st.rerun()
    if ctx.hosted:
        return
    st.markdown(f"#### {t('set.danger')}")
    confirm = st.checkbox("Confirm deletion of all local ratings")
    if st.button("Delete all personal history", disabled=not confirm):
        with database(db_path) as db:
            db.execute("DELETE FROM history")
        st.rerun()
