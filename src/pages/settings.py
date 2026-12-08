"""Settings, grouped: Connect tools · Data management · Model catalog · Personalization · Danger zone."""
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from src.browser_pairing import clear_pairing
from src.collectors.__main__ import PARSERS, sync
from src.collectors.base import database, files_for
from src.hosting import background_sync_supported
from src.i18n import error, label, t
from src.model_updates.catalog import check_all as check_catalog, schedule
from src.privacy import delete_usage
from src.product_ui import cached_bridge, connect_browser
from src.public_evidence import evaluation_guide, import_csv, save as save_public_evidence, template_csv
from src.task_analyzer import CATEGORIES


def render(ctx, learning_preferences):
    db_path, usage, hosted = ctx.db_path, ctx.state.usage, ctx.hosted
    if not hosted:  # browser pairing and server-side log paths only make sense on your own computer
        with st.expander(t("set.connect"), expanded=True):
            st.markdown(f"**{t('set.chrome')}**")
            connect_browser(db_path)
            st.divider()
            st.markdown(f"**{t('set.logs')}**")
            local_logs(db_path)
    with st.expander(t("set.data")):
        data_management(db_path, usage)
    with st.expander(t("set.catalog"), expanded=st.session_state.pop("open_catalog", False)):
        model_catalog(ctx)
    with st.expander(t("set.personal")):
        st.caption(t("set.personal.caption"))
        learning_preferences()
    if not hosted:
        st.markdown(f"#### {t('set.danger')}")
        if st.checkbox(t("set.danger.confirm")):
            if st.button(t("set.danger.delete"), type="primary"):
                cached_bridge(db_path).stop()
                clear_pairing(db_path)
                with database(db_path) as db:
                    db.execute("UPDATE data_sources SET enabled=0, last_sync=NULL, status=NULL")
                    db.execute("DELETE FROM usage_events")
                    db.execute("DELETE FROM browser_feedback")
                st.rerun()


def local_logs(db_path):
    st.caption(t("set.logs.caption"))
    with database(db_path) as db:
        sources = {row["source"]: dict(row) for row in db.execute("SELECT * FROM data_sources")}
        learning = dict(db.execute("SELECT source, task_learning FROM source_options"))
    for name, parser in PARSERS.items():
        current = sources.get(name, {})
        with st.container(border=True):
            st.markdown(f"**{name}**")
            location = st.text_input(t("set.logs.path"), current.get("path", ""), key=f"{name}-path")
            enabled = st.checkbox(t("set.logs.enable"), bool(current.get("enabled")), key=f"{name}-enabled")
            feature_opt_in = st.checkbox(t("set.logs.learn"), bool(learning.get(name)), key=f"{name}-learn")
            save, preview = st.columns(2)
            if save.button(t("set.logs.save"), key=f"{name}-save"):
                candidate = Path(location).expanduser().resolve() if location.strip() else None
                if enabled and (candidate is None or not candidate.exists() or
                                candidate in {*Path.home().parents, Path.home()}):
                    st.error(t("set.logs.bad_path"))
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
            if preview.button(t("set.logs.preview"), key=f"{name}-preview", disabled=not current.get("enabled")):
                try:
                    file = next(files_for(Path(current["path"])), None)
                    sample = list(parser(file.read_bytes(), file, {}, bool(learning.get(name))))[:10] if file else []
                    if sample:
                        st.dataframe(pd.DataFrame(sample), hide_index=True)
                    else:
                        st.info(t("set.logs.preview.empty"))
                except (OSError, ValueError) as problem:
                    st.error(error(problem))
            if current.get("last_sync"):
                st.caption(f"{current['last_sync']} · {current['status']}")
    st.caption(t("set.logs.background") if background_sync_supported() else t("set.logs.no_background"))
    sync_now, rebuild = st.columns(2)
    if sync_now.button(t("set.logs.sync")):
        st.write(sync(db_path))
    if rebuild.button(t("set.logs.rebuild")):
        with database(db_path) as db:
            db.execute("DELETE FROM log_cursors WHERE source IN (SELECT source FROM data_sources WHERE enabled=1)")
        st.success(t("set.logs.rebuilt"))


def data_management(db_path, usage):
    if usage.empty:
        st.caption(t("set.data.empty"))
        return
    st.download_button(t("set.data.export"), usage.to_csv(index=False), "ai-usage.csv", "text/csv")
    with st.form("delete-usage-slice"):
        selected_source = st.selectbox(t("set.data.source"), ["All", *sorted(usage.source.unique())],
                                       format_func=lambda value: t("set.data.all") if value == "All" else value)
        event_id = st.selectbox(t("set.data.event"), [None, *usage.event_id])
        use_dates = st.checkbox(t("set.data.use_dates"))
        date_range = st.date_input(t("set.data.dates"), value=(date.today(), date.today()))
        confirm_slice = st.checkbox(t("set.data.confirm"))
        if st.form_submit_button(t("set.data.delete")) and confirm_slice:
            if use_dates and len(date_range) != 2:
                st.error(t("set.data.both_dates"))
            else:
                try:
                    with database(db_path) as db:
                        delete_usage(db, None if selected_source == "All" else selected_source,
                                     None if event_id is None else int(event_id),
                                     *(date_range if use_dates else (None, None)))
                except ValueError as problem:
                    st.error(error(problem))
                else:
                    st.rerun()


def model_catalog(ctx):
    db_path, registry, public_rows = ctx.db_path, ctx.state.registry, ctx.state.public_rows
    if not ctx.hosted:  # network checks of provider pages are a local-only feature
        st.caption(t("set.catalog.caption"))
        with database(db_path) as db:
            cadence = schedule(db)
        options = ["Off", "Daily", "Weekly"]
        planned = st.selectbox(t("set.catalog.schedule"), options, index=options.index(cadence),
                               format_func=lambda value: label("sched", value))
        save, check = st.columns(2)
        if save.button(t("set.catalog.save")):
            with database(db_path) as db:
                schedule(db, planned)
            st.success(t("set.catalog.saved_mac") if background_sync_supported() else t("set.catalog.saved_other"))
        if check.button(t("set.catalog.check")):
            with database(db_path) as db:
                st.write(check_catalog(db))
        with database(db_path) as db:
            checks = pd.read_sql_query("SELECT checked_at, model_id, status FROM catalog_checks "
                                       "ORDER BY id DESC LIMIT 10", db)
        if not checks.empty:
            st.caption(t("set.catalog.log"))
            st.dataframe(checks, hide_index=True)
        st.divider()
    evidence_guide(registry)
    st.divider()
    st.markdown(f"**{t('set.evidence')}**")
    st.caption(t("set.evidence.caption"))
    model = st.selectbox(t("set.evidence.model"), registry.index, key="public-evidence-model")
    version = st.text_input(t("set.evidence.version"), str(registry.at[model, "version"]),
                            key=f"public-version-{model}")
    environment = st.text_input(t("set.evidence.environment"), str(registry.at[model, "environment"]),
                                key=f"public-environment-{model}")
    category = st.selectbox(t("set.evidence.category"), CATEGORIES, key="public-evidence-category",
                            format_func=lambda value: label("cat", value))
    url = st.text_input(t("set.evidence.url"))
    samples = st.number_input(t("set.evidence.samples"), min_value=10, max_value=1_000_000, value=10)
    successes = st.number_input(t("set.evidence.successes"), min_value=0, max_value=samples)
    reviewed = st.checkbox(t("set.evidence.reviewed"))
    if st.button(t("set.evidence.save"), disabled=not reviewed):
        try:
            with database(db_path) as db:
                save_public_evidence(db, registry, model=model, version=version, environment=environment,
                                     category=category, url=url, successes=successes, samples=samples)
        except ValueError as problem:
            st.error(error(problem))
        else:
            st.rerun()
    st.divider()
    bulk_evidence(db_path, registry)
    if public_rows:
        st.dataframe(pd.DataFrame(public_rows.values()), hide_index=True)


def evidence_guide(registry):
    """Official links only; no scores are shown or guessed."""
    st.markdown(f"**{t('set.guide')}**")
    st.caption(t("set.guide.caption"))
    st.dataframe(evaluation_guide(registry), hide_index=True, column_order=(
        "name", "provider", "version", "environment", "model_page", "evaluations"), column_config={
        "name": t("col.model"), "provider": t("col.provider"), "version": t("col.version"),
        "environment": t("col.environment"),
        "model_page": st.column_config.LinkColumn(t("col.model_page")),
        "evaluations": st.column_config.LinkColumn(t("col.evaluations"))})


def bulk_evidence(db_path, registry):
    st.markdown(f"**{t('set.bulk')}**")
    st.caption(t("set.bulk.caption"))
    st.download_button(t("set.bulk.template"), template_csv(registry), "public_evidence_template.csv", "text/csv")
    upload = st.file_uploader(t("set.bulk.file"), type="csv", key="public-evidence-csv")
    reviewed = st.checkbox(t("set.bulk.reviewed"), key="public-evidence-csv-reviewed")
    if st.button(t("set.bulk.import"), disabled=upload is None or not reviewed):
        with database(db_path) as db:
            saved, problems = import_csv(db, registry, upload.getvalue())
        if problems:
            st.error(t("set.bulk.failed"))
            for line, message in problems:
                st.caption(t("set.bulk.row", line=line, message=error(message)))
        else:
            st.session_state.evidence_imported = saved
            st.rerun()
    if "evidence_imported" in st.session_state:
        st.success(t("set.bulk.done", n=st.session_state.pop("evidence_imported")))
