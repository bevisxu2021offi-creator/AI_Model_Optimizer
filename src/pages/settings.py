"""Settings: browser pairing, catalog checks, public evidence, local sources and data management."""
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from src.browser_pairing import clear_pairing
from src.collectors.__main__ import PARSERS, sync
from src.collectors.base import database, files_for
from src.model_updates.catalog import check_all as check_catalog, schedule
from src.privacy import delete_usage
from src.product_ui import cached_bridge, connect_browser
from src.hosting import background_sync_supported
from src.public_evidence import save as save_public_evidence
from src.task_analyzer import CATEGORIES


def render(ctx):
    db_path = ctx.db_path
    usage = ctx.state.usage
    registry = ctx.state.registry
    public_rows = ctx.state.public_rows
    hosted = ctx.hosted
    if not hosted:
        st.subheader("Connected AI tools")
        with st.expander("Connect Browser", expanded=True):
            connect_browser(db_path)
        st.subheader("Model catalog updates")
        st.caption("Checks five entries on official OpenAI, Google, Anthropic and DeepSeek pages. Other entries are maintained manually.")
        with database(db_path) as db:
            cadence = schedule(db)
        options = ["Off", "Daily", "Weekly"]
        planned = st.selectbox("Background catalog check", options, index=options.index(cadence))
        if st.button("Save update schedule"):
            with database(db_path) as db:
                schedule(db, planned)
            st.success("Saved. Scheduled checks run when the optional macOS background sync is enabled."
                       if background_sync_supported() else
                       "Saved. Background sync is not available on this system yet. Use Check public catalog now.")
        if st.button("Check public catalog now"):
            with database(db_path) as db:
                st.write(check_catalog(db))
    with st.expander("Add reviewed public quality evidence"):
        st.caption("Enter comparable binary pass/fail results for an exact configuration. The app uses a conservative Wilson score when personal evidence is unavailable.")
        model = st.selectbox("Evidence model", registry.index)
        version = st.text_input("Version reported in the evaluation", str(registry.at[model, "version"]),
                                key=f"public-version-{model}")
        environment = st.text_input("Environment reported in the evaluation", str(registry.at[model, "environment"]),
                                    key=f"public-environment-{model}")
        category = st.selectbox("Evaluated category", CATEGORIES, key="public-evidence-category")
        url = st.text_input("Public benchmark results URL")
        samples = st.number_input("Binary outcomes", min_value=10, max_value=1_000_000, value=10)
        successes = st.number_input("Successful outcomes", min_value=0, max_value=samples)
        reviewed = st.checkbox("I checked the source, exact configuration and outcome definition")
        if st.button("Save reviewed evidence", disabled=not reviewed):
            try:
                with database(db_path) as db:
                    save_public_evidence(db, registry, model=model, version=version, environment=environment,
                                         category=category, url=url, successes=successes, samples=samples)
            except ValueError as error:
                st.error(str(error))
            else:
                st.rerun()
        if public_rows:
            st.dataframe(pd.DataFrame(public_rows.values()), hide_index=True)
    if not hosted:
        with database(db_path) as db:
            st.dataframe(pd.read_sql_query("SELECT checked_at, model_id, status FROM catalog_checks "
                                          "ORDER BY id DESC LIMIT 10", db), hide_index=True)
        st.subheader("Local data sources")
        st.caption("Select a specific JSONL file or dedicated log folder. Only metadata is stored. "
                   "Collection starts when you save the source and sync.")
        with database(db_path) as db:
            sources = {row["source"]: dict(row) for row in db.execute("SELECT * FROM data_sources")}
            learning = dict(db.execute("SELECT source, task_learning FROM source_options"))
        for name, parser in PARSERS.items():
            current = sources.get(name, {})
            with st.expander(name, expanded=False):
                location = st.text_input("Authorized log path", current.get("path", ""), key=f"{name}-path")
                enabled = st.checkbox("Enable source", bool(current.get("enabled")), key=f"{name}-enabled")
                feature_opt_in = st.checkbox("Analyze task text locally and retain derived features",
                                             bool(learning.get(name)), key=f"{name}-learn")
                if st.button("Save source", key=f"{name}-save"):
                    candidate = Path(location).expanduser().resolve() if location.strip() else None
                    if enabled and (candidate is None or not candidate.exists() or
                                    candidate in {*Path.home().parents, Path.home()}):
                        st.error("Select an existing dedicated log folder or JSONL file.")
                    else:
                        with database(db_path) as db:
                            db.execute("INSERT INTO data_sources(source, path, enabled) VALUES (?, ?, ?) "
                                       "ON CONFLICT(source) DO UPDATE SET path=excluded.path, enabled=excluded.enabled",
                                       (name, str(candidate or ""), int(enabled)))
                            db.execute("INSERT OR REPLACE INTO source_options VALUES (?, ?)",
                                       (name, int(feature_opt_in)))
                            if feature_opt_in != bool(learning.get(name)):
                                db.execute("DELETE FROM log_cursors WHERE source=?", (name,))
                        st.rerun()
                if st.button("Preview saved source", key=f"{name}-preview", disabled=not current.get("enabled")):
                    try:
                        file = next(files_for(Path(current["path"])), None)
                        sample = list(parser(file.read_bytes(), file, {}, bool(learning.get(name))))[:10] if file else []
                        if sample:
                            st.dataframe(pd.DataFrame(sample), hide_index=True)
                        else:
                            st.info("No usage-bearing records in the first log file.")
                    except (OSError, ValueError) as error:
                        st.error(str(error))
                if current.get("last_sync"):
                    st.caption(f"{current['last_sync']} · {current['status']}")
        if not background_sync_supported():
            st.caption("Background sync (`python run.py sync enable`) is only available on macOS for now. "
                       "Click Sync enabled sources whenever you want to import new usage.")
        if st.button("Sync enabled sources"):
            st.write(sync(db_path))
        if st.button("Rebuild enabled source cursors"):
            with database(db_path) as db:
                db.execute("DELETE FROM log_cursors WHERE source IN (SELECT source FROM data_sources WHERE enabled=1)")
            st.success("Cursors cleared. Deleted event IDs remain blocked.")
    if not usage.empty:
        st.download_button("Export usage metadata", usage.to_csv(index=False), "ai-usage.csv", "text/csv")
        with st.form("delete-usage-slice"):
            selected_source = st.selectbox("Usage source to delete", ["All", *sorted(usage.source.unique())])
            event_id = st.selectbox("Delete only this event (optional)", [None, *usage.event_id])
            use_dates = st.checkbox("Restrict to a UTC date range")
            date_range = st.date_input("UTC date range (both endpoints included)", value=(date.today(), date.today()))
            confirm_slice = st.checkbox("Confirm deletion of the selected usage")
            if st.form_submit_button("Delete selected usage") and confirm_slice:
                if use_dates and len(date_range) != 2:
                    st.error("Select both date endpoints.")
                else:
                    try:
                        with database(db_path) as db:
                            delete_usage(db, None if selected_source == "All" else selected_source,
                                         None if event_id is None else int(event_id),
                                         *(date_range if use_dates else (None, None)))
                    except ValueError as error:
                        st.error(str(error))
                    else:
                        st.rerun()
    if not hosted:
        if st.checkbox("Confirm deletion and pause of all usage sources"):
            if st.button("Delete usage metadata"):
                cached_bridge(db_path).stop()
                clear_pairing(db_path)
                with database(db_path) as db:
                    db.execute("UPDATE data_sources SET enabled=0, last_sync=NULL, status=NULL")
                    db.execute("DELETE FROM usage_events")
                    if db.execute("SELECT 1 FROM sqlite_master WHERE name='browser_feedback'").fetchone():
                        db.execute("DELETE FROM browser_feedback")
                    st.rerun()
