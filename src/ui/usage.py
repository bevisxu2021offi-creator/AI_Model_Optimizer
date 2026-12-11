"""Usage page (spec 4.3): three cards → by model / by source → detail with source and trust → export."""
from datetime import datetime

import pandas as pd
import streamlit as st

from src.entry_feedback import (cost_comparison, link_usage, outcome_summary, subscription_option, summary,
                                unlinked)
from src.web_routes import catalog_stale, free_name
from src.frame import go
from src.i18n import error, lang, t
from src.plan import get_plan
from src.ui.tokens import TOKENS
from src.usage_report import html_report, window
from src.usage_summary import cost_text, month_pace, spend, trust

PERIODS = ("This month", "Today", "Last 7 days", "Last 30 days", "All time")


def _money(value):
    return "< $0.01" if 0 < value < 0.01 else f"${value:,.2f}"


def _focus(group):
    st.session_state.settings_focus = group
    go("Settings")


def outcome_stats(db_path):
    """Spec 5: entry availability, time and actions, redo rate and linked cost, with counts before rates."""
    stats = outcome_summary(db_path)
    if stats["attempts"]:
        st.caption(t("v35.attempts", n=stats["attempts"], ok=stats["executable"], ms=f"{stats['median_ms']:.0f}",
                     actions=f"{stats['median_actions']:g}"))
    if stats["availability"] is not None:
        st.caption(t("v35.availability", pct=stats["availability"], n=stats["used"] + stats["unavailable"]))
    if stats["redo_rate"] is not None:
        st.caption(t("v35.redo_rate", pct=stats["redo_rate"]))
    groups = cost_comparison(db_path)
    if groups:
        st.markdown(f"**{t('v35.cost_heading')}**")
        st.caption(t("v35.cost_note"))
        columns = t("v35.cost_cols").split("|")
        rows = [[g["category"], g["attachments"] or "—", g["entry_id"], t("v35.cost_basis." + g["measurement"]),
                 g["n"]] + ([g["within_estimate"], _money(g["median_actual"]),
                             f"{_money(g['estimate_low'])}–{_money(g['estimate_high'])}"] if g["n"] >= 20 else
                            ["—", "—", "—"]) for g in groups]
        st.dataframe(pd.DataFrame(rows, columns=columns), hide_index=True)


def empty_state():
    st.info(t("use.empty"))
    first, second, third = st.columns(3)
    first.button(t("use.empty.browser"), type="primary", on_click=_focus, args=("browser",), width="stretch")
    second.button(t("use.empty.import"), on_click=_focus, args=("sources",), width="stretch")
    third.button(t("use.empty.discover"), on_click=_focus, args=("sources",), width="stretch")


def cards(chosen, period, registry, plan):
    money = spend(chosen, registry)
    spent, budget = money["total"], plan["monthly_budget"]
    first, second, third = st.columns(3)
    with first.container(border=True):
        st.metric(t("use.spent." + ("month" if period == "This month" else "period")), _money(spent))
        st.caption(t("use.spent.split", actual=_money(money["actual"]), estimated=_money(money["estimated"])))
        if money["unpriced"]:
            st.caption(t("use.unpriced", n=money["unpriced"]))
        if money.get("reconciled"):
            st.caption(t("use.reconciled", n=money["reconciled"]))
    with second.container(border=True):
        if budget:
            st.metric(t("use.budget"), _money(budget - spent))
            st.caption(t("use.budget.of", budget=_money(budget)))
        else:
            st.metric(t("use.budget"), t("use.none"))
            st.button(t("use.budget.set"), on_click=_focus, args=("plan",), key="set-budget")
    with third.container(border=True):
        if period == "This month":
            projected = month_pace(spent, datetime.now().astimezone())
            st.metric(t("use.pace"), _money(projected))
            if budget:
                st.caption(t("use.pace.within") if projected <= budget
                           else t("use.pace.over", amount=_money(projected - budget)))
        else:
            st.metric(t("use.records"), f"{len(chosen):,}")


def details(chosen, registry):
    rows = chosen.assign(
        trust=[t("trust." + trust(row)) for row in chosen.to_dict("records")],
        time=pd.to_datetime(chosen.timestamp, utc=True, format="mixed", errors="coerce").dt.tz_convert(None),
        model=chosen.model_id.fillna(t("use.model.unknown")),
        total_tokens=pd.to_numeric(chosen.total_tokens, errors="coerce"),
        actual_cost=[cost_text(row, registry) for row in chosen.to_dict("records")])
    shown = rows[["time", "source", "model", "trust", "total_tokens", "actual_cost"]].rename(columns={
        "time": t("use.col.time"), "source": t("use.col.source"), "model": t("use.col.model"),
        "trust": t("use.col.trust"), "total_tokens": t("use.col.tokens"), "actual_cost": t("use.col.billed")})
    st.dataframe(shown, hide_index=True, column_config={
        t("use.col.time"): st.column_config.DatetimeColumn(format="YYYY-MM-DD HH:mm")})
    st.caption(t("use.trust.note"))


def execution_links(path, usage):
    pending = unlinked(path)
    if not pending or usage.empty:
        return
    candidates = usage.sort_values("timestamp", ascending=False).head(100).set_index("event_id")
    choices = {item["number"]: item for item in pending}
    with st.expander(t("v35.link_heading")):
        left, right = st.columns(2)
        left.caption(t("v35.link_recommendation"))
        left.dataframe([{"#": index, t("v35.link_recommendation"): item["entry_id"],
                         t("use.col.time"): item["created_at"]} for index, item in choices.items()],
                       hide_index=True, height=165)
        right.caption(t("v35.link_event"))
        right.dataframe(candidates.reset_index()[["event_id", "timestamp", "source", "model_id"]].rename(
            columns={"event_id": "#", "timestamp": t("use.col.time"), "source": t("use.col.source"),
                     "model_id": t("use.col.model")}), hide_index=True, height=165)
        with st.form("v35-usage-link"):
            one, two = st.columns(2)
            index = one.number_input(t("v35.link_recommendation_number"), min_value=1, value=None)
            event = two.number_input(t("v35.link_event_number"), min_value=1, value=None)
            if st.form_submit_button(t("v35.link_save")):
                try:
                    if index not in choices or event is None:
                        raise ValueError("Choose one recommendation and one usage record.")
                    link_usage(path, choices[index]["id"], int(event))
                    st.toast(t("v35.recorded"))
                    st.rerun()
                except ValueError as problem:
                    st.error(error(problem))


def page(ctx):
    usage, registry = ctx.state.usage, ctx.state.registry
    heading, choice = st.columns([3, 1], vertical_alignment="bottom")
    heading.header(t("page.My Usage"), anchor=False)
    period = choice.selectbox(t("use.period"), PERIODS, format_func=lambda value: t("use.period." + value),
                              label_visibility="collapsed", key="usage_period")
    if not ctx.demo and not ctx.hosted:
        option = subscription_option(ctx.db_path, get_plan(ctx.db_path), stale=catalog_stale())
        if option:
            with st.expander(t("v35.monthly_summary")):
                st.write(t("v35.upgrade", days=option["days"], events=option["events"],
                           plan_from=free_name(option["from"], lang()), plan_to=free_name(option["plan"], lang()),
                           price=f"${option['price']:g}"))
                st.caption(t("v35.upgrade_allowance", allowance=option["allowance"][lang()]))
                st.caption(t("v35.upgrade_uncertainty", date=option["checked_on"]))
                st.link_button(t("v35.source"), option["source"])
        stats = summary(ctx.db_path)
        if stats["total"]:   # measurements for checking the recommender: kept, but out of the first screen
            with st.expander(t("use.outcomes")):
                outcome_stats(ctx.db_path)
                st.caption(t("v35.observed_n", n=stats["total"], used=stats["self_reported"],
                             rated=stats["rated"], redone=stats["redone"], matched=stats["matched"]))
                if stats["total"] >= 20:
                    st.caption(t("v35.adoption", pct=stats["self_reported"] / stats["total"]))
                    st.caption(t("v35.matched_rate", pct=stats["matched"] / stats["total"]))
                if stats["rated"] >= 20:
                    st.caption(t("v35.satisfaction", pct=stats["good"] / stats["rated"]))
        execution_links(ctx.db_path, usage)
    if usage.empty:
        empty_state()
        return
    chosen = window(usage, period)
    cards(chosen, period, registry, get_plan(ctx.db_path))
    if chosen.empty:
        st.caption(t("use.period.empty"))
    else:
        left, right = st.columns(2)
        with left:
            st.markdown(f"**{t('use.by_model')}**")
            st.bar_chart(chosen.model_id.fillna(t("use.model.unknown")).value_counts().rename(t("use.count")),
                         horizontal=True, x_label="", y_label=t("use.count"), color=TOKENS["brand"])
        with right:
            st.markdown(f"**{t('use.by_source')}**")
            st.bar_chart(chosen.source.value_counts().rename(t("use.count")), horizontal=True,
                         x_label="", y_label=t("use.count"), color=TOKENS["brand"])
        st.markdown(f"**{t('use.details')}**")
        details(chosen, registry)
    with st.expander(t("use.export")):
        st.download_button(t("use.export.html"), html_report(chosen, t("use.period." + period), ctx.demo),
                           "ai-usage-report.html", "text/html")
        st.download_button(t("use.export.csv"), chosen.drop(columns=["source_event_id"], errors="ignore").to_csv(index=False),
                           "ai-usage.csv", "text/csv")
