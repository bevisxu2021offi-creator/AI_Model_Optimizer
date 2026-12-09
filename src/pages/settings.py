"""Settings (spec 4.4): browser · plan and budget · other sources · models and prices · data and privacy."""
from datetime import date
from pathlib import Path

import pandas as pd
import streamlit as st

from src.browser_pairing import clear_pairing
from src.collectors import api_usage
from src.collectors.__main__ import PARSERS, sync
from src.collectors.base import database, files_for
from src.config import ROOT
from src.collectors.discover import discover, enable
from src.collectors.exports import import_any
from src.hosting import sync_instructions
from src.entry_recommend import WEB, free_name
from src.i18n import error, label, lang, t
from src.catalog import store as catalog_store, update as catalog_update
from src.ml import embedding, embedding_install
from src.access import plans, subscriptions as access_data, vendors
from src.plan import PLANS, get_plan, save_plan
from src.privacy import delete_usage
from src.product_ui import connect_browser
from src.public_evidence import evaluation_guide, import_csv, save as save_public_evidence, template_csv
from src.task_analyzer import CATEGORIES


def _group(title, key):
    box = st.container(border=True, key=key)
    box.markdown(f"#### {title}")
    return box


def render(ctx, learning_preferences):
    """Five groups in a fixed order (spec 4.4). Paths, cursors and ports live under Advanced."""
    db_path, usage, hosted = ctx.db_path, ctx.state.usage, ctx.hosted
    focus = st.session_state.pop("settings_focus", None)
    if not hosted:  # browser pairing and local logs only make sense on your own computer
        with _group(t("set.g.browser"), "set-browser"):
            connect_browser(db_path)
            st.caption(t("set.chrome.install"))
    with _group(t("set.g.plan"), "set-plan"):
        plan_and_budget(db_path, ctx.state.registry)
    if not hosted:
        with _group(t("set.g.sources"), "set-sources"):
            discovered(db_path)
            st.divider()
            official_exports(db_path)
            st.divider()
            api_keys(db_path)
            with st.expander(t("set.advanced.logs")):
                local_logs(db_path)
    with _group(t("set.g.models"), "set-models"):
        models_and_prices(ctx)
        if not hosted:
            st.divider()
            matching_model()
    with _group(t("set.g.data"), "set-data"):
        st.caption(t("set.data.what"))
        if not hosted:
            st.caption(t("set.data.where", path=db_path))
        if not usage.empty:
            st.download_button(t("set.data.export"), usage.to_csv(index=False), "ai-usage.csv", "text/csv")
        with st.expander(t("set.personal")):
            st.caption(t("set.personal.caption"))
            learning_preferences()
        with st.expander(t("set.data.some")):
            data_management(db_path, usage)
        if not hosted:
            st.button(t("set.delete.open"), on_click=_ask_delete, key="delete-open")
            if st.session_state.get("delete_asked"):
                delete_dialog(db_path)
    if focus:
        st.html(f"<script>setTimeout(() => document.querySelector('.st-key-set-{focus}')"
                "?.scrollIntoView({block: 'start'}), 100)</script>", unsafe_allow_javascript=True)


def _save_api_key(provider):
    field = f"api-key-{provider}"
    try:
        api_usage.save_key(provider, st.session_state.get(field))
        st.session_state["api-message"] = ("success", t("set.api.saved"))
    except ValueError:
        st.session_state["api-message"] = ("error", t("set.api.empty"))
    except Exception:  # no keychain backend on this system
        st.session_state["api-message"] = ("error", t("set.api.nokeychain"))
    st.session_state[field] = ""  # the key never stays in the page


def api_keys(db_path):
    """7.3: admin keys go straight into the system keychain; only "saved" or "not saved" is ever shown."""
    st.markdown(f"**{t('set.api')}**")
    st.caption(t("set.api.help"))
    for provider, name in (("openai", "OpenAI"), ("anthropic", "Anthropic")):
        try:
            saved = api_usage.has_key(provider)
        except Exception:
            saved = False
        if saved:
            st.caption(t("set.api.stored", name=name))
            sync, remove = st.columns(2)
            if sync.button(t("set.api.sync", name=name), key=f"api-sync-{provider}"):
                try:
                    added = api_usage.sync(db_path, provider)
                    st.success(t("set.api.synced", n=added))
                except api_usage.ApiError as problem:
                    st.error(t("set.api.failed", reason=str(problem)))
            if remove.button(t("set.api.remove"), key=f"api-remove-{provider}"):
                api_usage.delete_key(provider)
                st.rerun()
        else:
            field, button = st.columns([3, 1], vertical_alignment="bottom")
            field.text_input(t("set.api.key", name=name), type="password", key=f"api-key-{provider}",
                             autocomplete="off")
            button.button(t("set.api.save"), key=f"api-save-{provider}", on_click=_save_api_key, args=(provider,))
    message = st.session_state.pop("api-message", None)
    if message:
        (st.success if message[0] == "success" else st.error)(message[1])


def plan_and_budget(db_path, registry):
    current = get_plan(db_path)
    my_models(current, registry)
    config = access_questions({**current["access_config"], "free_entries": list(dict.fromkeys(
        [*current["access_config"]["free_entries"], *(p for p in current["subscriptions"] if p in FREE_ENTRIES)]))})
    st.radio(t("set.plan.kind"), PLANS, index=PLANS.index(current["plan"]), key="plan-kind", horizontal=True,
             format_func=lambda value: t("set.plan." + value))
    st.number_input(t("set.plan.budget"), min_value=0.0, step=5.0, format="%.2f", key="plan-budget",
                    value=float(current["monthly_budget"] or 0), help=t("set.plan.budget.help"))
    quotas = None
    if st.session_state["plan-kind"] != "api":
        st.caption(t("set.plan.quotas.caption"))
        rows = pd.DataFrame(current["quotas"].get("rows", []), columns=["model", "messages", "hours"])
        quotas = st.data_editor(rows, num_rows="dynamic", hide_index=True, key="plan-quotas", column_config={
            "model": st.column_config.SelectboxColumn(t("col.model"), options=list(registry.display_name)),
            "messages": st.column_config.NumberColumn(t("set.plan.messages"), min_value=1, step=1),
            "hours": st.column_config.NumberColumn(t("set.plan.hours"), min_value=1, step=1)})
    st.toggle(t("set.plan.explore"), value=current["explore"], key="plan-explore", help=t("set.plan.explore.help"))
    if st.button(t("set.plan.save")):
        values = {"plan": st.session_state["plan-kind"], "explore": bool(st.session_state["plan-explore"]),
                  "monthly_budget": float(st.session_state["plan-budget"]) or None,
                  "subscriptions": list(dict.fromkeys([*st.session_state["plan-subs"], *(p for p in config["free_entries"] if p in plans())])),
                  "access_config": config,
                  "api_vendors": list(st.session_state["plan-vendors"])}
        if quotas is not None:
            values["quotas"] = {"rows": quotas.dropna().to_dict("records")}
        save_plan(db_path, **values)
        st.success(t("set.plan.saved"))


FREE_ENTRIES = tuple(site["free"] for site in WEB["sites"].values())


def access_questions(config):
    today = date.today().isoformat()
    st.multiselect(t("v35.free"), FREE_ENTRIES, default=config["free_entries"],
                   format_func=lambda key: free_name(key, lang()), key="v35-free")
    region = st.radio(t("v35.region"), ["None", "US", "other"], key="v35-region", horizontal=True,
                      index=["None", "US", "other"].index(str(config["region"])),
                      format_func=lambda value: t("v35.region." + value))
    st.caption(t("v35.local_authority"))
    api = st.checkbox(t("v35.api"), value=config["allow_api"])
    subscribe = st.checkbox(t("v35.subscribe"), value=config["consider_subscription"])
    updated = dict(config, configured=True, region=None if region == "None" else region, free_entries=st.session_state["v35-free"],
                   allow_api=api, consider_subscription=subscribe)
    if api:
        for key in ("api_monthly", "api_per_task", "api_billed"):
            updated[key] = st.number_input(t("v35." + key), min_value=0., step=.01, format="%.4f",
                                           value=config[key], key="v35-" + key)
        st.caption(t("v35.billing_note"))
        updated["api_billed_on"] = today if updated["api_billed"] is not None else None
    if subscribe:
        updated["subscription_monthly"] = st.number_input(t("v35.subscription_monthly"), min_value=0.,
                                                          value=config["subscription_monthly"])
    return updated


def my_models(current, registry):
    """Spec 2.4: the subscriptions and API vendors the user has. Yes / no only; no key is asked for here."""
    every = plans()
    st.markdown(f"**{t('set.plan.mine')}**")
    st.multiselect(t("set.plan.subs"), [p for p in every if p not in FREE_ENTRIES],
                   default=[p for p in current["subscriptions"] if p in every and p not in FREE_ENTRIES],
                   key="plan-subs", format_func=lambda plan: every[plan]["name"][lang()],
                   help=t("set.plan.subs.help", date=access_data()["checked_on"]),
                   placeholder=t("set.plan.choose"))
    options = vendors(registry)
    st.multiselect(t("set.plan.vendors"), options, default=[v for v in current["api_vendors"] if v in options],
                   key="plan-vendors", help=t("set.plan.vendors.help"), placeholder=t("set.plan.choose"))
    unclear = [every[p]["name"][lang()] for p in st.session_state["plan-subs"] if not every[p]["verified"]]
    if unclear:
        st.caption(t("set.plan.unverified", plans="、".join(unclear) if lang() == "zh" else ", ".join(unclear)))
    if not st.session_state["plan-subs"] and not st.session_state["plan-vendors"]:
        st.caption(t("set.plan.mine.none"))


def _install_matching():
    embedding_install.set_source(st.session_state["matching-source"])
    embedding.warm(st.session_state["matching-source"], retry=True)


def matching_model():
    """P6: the multilingual matching model: whether it is installed, where it downloads from, one-click install."""
    st.markdown(f"**{t('set.match.title')}**")
    state = embedding.status()
    folder = embedding_install.folder()
    try:  # a path inside the project reads shorter and leaves the home folder out of screenshots
        folder = folder.resolve().relative_to(ROOT)
    except ValueError:
        pass
    st.caption(t(f"set.match.{state}", folder=folder))
    st.selectbox(t("set.match.source"), embedding_install.CHOICES, key="matching-source",
                 index=embedding_install.CHOICES.index(embedding_install.source()),
                 format_func=lambda name: t(f"set.match.src.{name}"), help=t("set.match.source.help"))
    attempt = embedding_install.last_attempt()
    if state == "failed" and attempt:
        st.caption(t("set.match.errors", errors="; ".join(f"{k}: {v[:160]}" for k, v in attempt["errors"].items())))
    if state in ("missing", "failed"):
        st.button(t("set.match.install"), key="matching-install", on_click=_install_matching)
    st.caption(t("set.match.offline"))


def discovered(db_path):
    """Claude Code, Codex and Gemini CLI found on this computer, each enabled (and synced) in one click."""
    st.markdown(f"**{t('set.discover')}**")
    with database(db_path) as db:
        enabled = {row["source"] for row in db.execute("SELECT source FROM data_sources WHERE enabled=1")}
    for item in discover():
        name, info, action = st.columns([2, 4, 2], vertical_alignment="center")
        name.write(item["source"])
        info.caption(t("set.discover.found", n=item["files"], path=item["path"]) if item["exists"]
                     else t("set.discover.missing", path=item["path"]))
        on = item["source"] in enabled
        if action.button(t("set.discover.on") if on else t("set.discover.enable"), key="discover-" + item["source"].lower().replace(" ", "-"),
                         disabled=on or not item["exists"]):
            with database(db_path) as db:
                enable(db, item["source"], item["path"])
            st.session_state.discover_result = (item["source"], sync(db_path).get(item["source"], 0))
            st.rerun()
    if "discover_result" in st.session_state:
        source, count = st.session_state.pop("discover_result")
        st.success(t("set.discover.synced", source=source, n=count))
    if enabled and st.button(t("set.logs.sync"), key="sync-enabled"):
        st.success(t("set.discover.synced_all", n=sum(sync(db_path).values())))
    st.caption(sync_instructions())


def official_exports(db_path):
    st.markdown(f"**{t('set.exports')}**")
    st.markdown(t("set.exports.steps"))
    upload = st.file_uploader(t("set.exports.file"), type=["zip", "json"], key="export-file")
    if st.button(t("set.exports.import"), disabled=upload is None, key="export-import"):
        try:
            with database(db_path) as db:
                source, count = import_any(db, upload.getvalue(), upload.name)
        except (ValueError, OSError) as problem:
            st.error(error(problem))
        else:
            st.success(t("set.exports.done", n=count, source=source))


def _price_note(row):
    """Promotion end dates and shutdown dates next to the price, so neither surprises anyone."""
    notes = []
    if row.get("price_kind") == "promotional" and isinstance(row.get("price_until"), str):
        notes.append(t("set.models.promo", date=row["price_until"]))
    if str(row.get("availability", "")).startswith("Shuts down "):
        notes.append(t("set.models.shuts", date=row["availability"].removeprefix("Shuts down ")))
    elif row.get("availability") == "Legacy API":
        notes.append(t("set.models.legacy"))
    return " · ".join(notes)


def _money(pair):
    return f"${pair[0]:g} / ${pair[1]:g}" if pair else "—"


DIFF_SECTIONS = ("added", "price_up", "price_down", "deprecating", "retired", "removed", "conflicts", "needs_review",
                 "carried_over", "discovered")


def _diff_rows(key, items):
    model, price, detail = t("col.model"), t("set.catver.col.price"), t("set.catver.col.detail")
    if key == "added":
        return [{model: x["display_name"], "ID": x["model_id"], price: _money(x["price"])} for x in items]
    if key in ("price_up", "price_down"):
        return [{model: x["display_name"], price: f"{_money(x['old'])} → {_money(x['new'])}"} for x in items]
    if key in ("deprecating", "retired"):
        return [{model: x["display_name"], t("set.catver.col.date"): x["date"],
                 t("set.catver.col.replacement"): x.get("replacement") or ""} for x in items]
    if key == "removed":
        return [{model: x["display_name"], "ID": x["model_id"]} for x in items]
    if key == "conflicts":
        return [{model: x["display_name"], t("set.catver.col.field"): t(f"set.catver.field.{x['field']}"),
                 t("set.catver.col.official"): f"${x['official']:g}",
                 t("set.catver.col.aggregator"): f"{x['source']} ${x['aggregator']:g}",
                 detail: x["url"]} for x in items]
    if key == "needs_review":
        return [{model: x["display_name"], t("set.catver.col.reason"): "; ".join(x["reasons"])} for x in items]
    if key == "carried_over":
        return [{"ID": x} for x in items]
    return [{model: x["name"], t("set.catver.col.listed"): x["listed_on"], detail: x["url"]} for x in items]


def _diff_tables(report):
    """The diff report as one small table per kind of change (prices are USD per million tokens)."""
    st.caption(t("set.catver.units"))
    for key in DIFF_SECTIONS:
        items = report.get(key) or []
        if items:
            st.markdown(f"**{t(f'set.catver.sec.{key}', n=len(items))}**")
            st.dataframe(pd.DataFrame(_diff_rows(key, items)), hide_index=True)


def catalog_version(ctx):
    """Which catalog is in use, updates waiting for the user, apply / ignore / roll back (spec 2.5)."""
    info = catalog_store.summary()
    if info["active"] == catalog_store.LEGACY:
        st.caption(t("set.catver.legacy", n=info["models"]))
    else:
        st.caption(t("set.catver.active", date=(info["fetched_at"] or "")[:10], n=info["verified"]))
    if info["candidates"]:
        ref = info["candidates"][0]
        report, _ = catalog_update.report_for(ref)
        counts = {key: len(report.get(key) or []) for key in
                  ("added", "price_up", "price_down", "deprecating", "retired", "removed", "conflicts", "needs_review")}
        with st.container(border=True, key="catalog-update"):
            # Aggregator conflicts and review items are things to look at, not updates: count only real changes.
            real = sum(counts[key] for key in ("added", "price_up", "price_down", "deprecating", "retired", "removed"))
            st.markdown(f"**{t('set.catver.waiting', n=real) if real else t('set.catver.nothing_new')}**")
            st.caption(t("set.catver.source", date=(report.get("fetched_at") or "")[:10]) + " · "
                       + " · ".join(t(f"set.catver.count.{key}", n=n) for key, n in counts.items() if n))
            with st.expander(t("set.catver.details")):
                _diff_tables(report)
            apply, ignore = st.columns(2)
            if apply.button(t("set.catver.apply"), type="primary", key="catalog-apply"):
                catalog_store.apply(ref)
                st.session_state.catalog_notice = "applied"
                st.rerun()
            if ignore.button(t("set.catver.ignore"), key="catalog-ignore"):
                catalog_store.dismiss(ref)
                st.rerun()
    notice = st.session_state.pop("catalog_notice", None)
    if notice:
        st.success(t(f"set.catver.{notice}"))
    if info["can_rollback"] and st.button(t("set.catver.rollback"), key="catalog-rollback"):
        catalog_store.rollback()
        st.session_state.catalog_notice = "rolled_back"
        st.rerun()
    if not ctx.hosted:  # reading the official pages is a local-only feature
        with database(ctx.db_path) as db:
            weekly = catalog_update.cadence(db) == "Weekly"
        chosen = st.toggle(t("set.catver.weekly"), value=weekly, key="catalog-weekly",
                           help=t("set.catver.weekly.help"))
        if chosen != weekly:
            with database(ctx.db_path) as db:
                catalog_update.cadence(db, "Weekly" if chosen else "Off")
        if st.button(t("set.catver.check"), key="catalog-check"):
            with st.spinner(t("set.catver.checking")):
                result = catalog_update.run()
            if result["status"] == "offline":
                st.warning(t("set.catver.offline", date=result["bundled_date"] or "—"))
            elif result["status"] == "no_changes":
                st.success(t("set.catver.none"))
            else:
                st.rerun()


def _save_benchmark_key():
    from src.benchmarks import artificial_analysis
    try:
        artificial_analysis.save_key(st.session_state.pop("aa-key", ""))
        st.session_state["bench-message"] = ("success", t("set.bench.saved"))
    except Exception as problem:  # noqa: BLE001 - a bad value or no keychain: say so, never show the value
        st.session_state["bench-message"] = ("error", t("set.bench.failed", reason=type(problem).__name__))


def benchmark_data(ctx):
    """Where quality estimates come from (spec 3): snapshot dates, the Artificial Analysis key, refresh."""
    from src.benchmarks import artificial_analysis, lmarena, prior
    snapshots = prior.sources()
    aa = snapshots["artificial_analysis"]
    st.markdown(f"**{t('set.bench')}**")
    st.caption(t("set.bench.dates", lmarena=snapshots["lmarena"]["publish_date"], aa=aa["fetched_at"][:10]) if aa
               else t("set.bench.dates.lmarena", lmarena=snapshots["lmarena"]["publish_date"]))
    if ctx.hosted:
        return
    try:
        saved = artificial_analysis.has_key()
    except Exception:  # noqa: BLE001 - no keychain on this system
        saved = False
    if saved:
        st.caption(t("set.bench.stored"))
        refresh, remove = st.columns(2)
        if refresh.button(t("set.bench.refresh"), key="bench-refresh"):
            try:
                with st.spinner(t("set.bench.refreshing")):
                    artificial_analysis.snapshot(artificial_analysis.download())
                    lmarena.snapshot(lmarena.download())
                prior.sources.cache_clear()
                st.session_state["bench-message"] = ("success", t("set.bench.refreshed"))
            except Exception as problem:  # noqa: BLE001
                st.session_state["bench-message"] = ("error", t("set.bench.failed", reason=str(problem)[:200]))
            st.rerun()
        if remove.button(t("set.bench.remove"), key="bench-remove"):
            artificial_analysis.delete_key()
            st.rerun()
    else:
        field, button = st.columns([3, 1], vertical_alignment="bottom")
        field.text_input(t("set.bench.key"), type="password", key="aa-key", autocomplete="off", help=t("set.bench.key.help"))
        button.button(t("set.api.save"), key="aa-save", on_click=_save_benchmark_key)
    message = st.session_state.pop("bench-message", None)
    if message:
        (st.success if message[0] == "success" else st.error)(message[1])


def models_and_prices(ctx):
    catalog_version(ctx)
    benchmark_data(ctx)
    registry = ctx.state.registry
    table = registry.reset_index()
    table["note"] = [_price_note(row) for row in table.to_dict("records")]
    table = table[["display_name", "provider", "input_usd_per_million", "output_usd_per_million", "note",
                   "source", "checked_on"]]
    st.dataframe(table, hide_index=True, column_config={
        "display_name": t("col.model"), "provider": t("col.provider"),
        "input_usd_per_million": st.column_config.NumberColumn(t("set.models.input"), format="$%.2f"),
        "output_usd_per_million": st.column_config.NumberColumn(t("set.models.output"), format="$%.2f"),
        "note": t("set.models.note"),
        "source": st.column_config.LinkColumn(t("set.models.source")), "checked_on": t("set.models.checked")})
    with st.expander(t("set.models.more")):
        model_catalog(ctx)
    with st.expander(t("set.models.reference")):
        st.caption(t("models.training"))
        st.dataframe(ctx.state.stats.reset_index(), hide_index=True)


def _ask_delete():
    st.session_state.delete_asked = True


def _forget_delete():
    st.session_state.delete_asked = False


def delete_dialog(db_path):
    @st.dialog(t("set.delete.title"), on_dismiss=_forget_delete)
    def dialog():
        st.write(t("set.delete.body"))
        word = st.text_input(t("set.delete.type", word=t("set.delete.word")), key="delete-word")
        if st.button(t("set.delete.confirm"), type="primary", disabled=word.strip() != t("set.delete.word")):
            delete_everything(db_path)
            st.session_state.delete_asked = False
            st.session_state.pop("delete-word", None)
            st.rerun()
    dialog()


def delete_everything(db_path):
    """Usage, ratings, recommendations, plan, pairing and preferences. Deleted usage is not imported again."""
    clear_pairing(db_path)
    with database(db_path) as db:
        db.execute("UPDATE data_sources SET enabled=0, last_sync=NULL, status=NULL")
        existing = {row[0] for row in db.execute("SELECT name FROM sqlite_master WHERE type='table'")}
        for table in ("usage_events", "browser_feedback", "history", "recommendations", "tasks", "plan_settings",
                      "ux_preferences", "pair_requests", "entry_feedback", "entry_recommendations", "entry_gaps"):
            if table in existing:
                db.execute(f"DELETE FROM {table}")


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
    st.caption(sync_instructions())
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
