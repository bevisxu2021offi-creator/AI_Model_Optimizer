"""Insights: personal outcome evidence and cost/rework evidence."""
import pandas as pd
import streamlit as st

from src.i18n import t
from src.navigation import next_steps


def render(ctx):
    usage = ctx.state.usage
    feedback = ctx.state.feedback
    evidence = ctx.prefs.evidence
    st.subheader(t("insights.outcomes"))
    if evidence.empty:
        st.info(t("insights.empty"))
        next_steps((t("usage.empty.recommend"), "Recommend"), (t("goto.history"), "History"))
    else:
        insights = evidence.assign(weighted_quality=evidence["total"] / evidence["weight"])
        range_dates = pd.to_datetime(feedback["timestamp"], utc=True, errors="coerce", format="mixed")
        st.caption(t("insights.range", start=f"{range_dates.min():%Y-%m-%d}", end=f"{range_dates.max():%Y-%m-%d}"))
        insights["evidence"] = insights["count"].map(
            lambda n: t("insights.sparse") if n < 5 else t("insights.descriptive"))
        st.dataframe(insights.drop(columns="total").reset_index(), hide_index=True)
    comparisons = usage.dropna(subset=["model_id", "task_category"])
    if not comparisons.empty:
        profile = comparisons.groupby(["task_category", "model_id"]).agg(
            events=("event_id", "count"), retries_reported=("retry_count", "count"),
            mean_reported_retries=("retry_count", "mean"),
            billed_events=("actual_cost", "count"), mean_actual_cost=("actual_cost", "mean"),
            timed_events=("duration", "count"), mean_duration_seconds=("duration", "mean"),
        )
        st.subheader(t("insights.cost"))
        st.caption(t("insights.cost.help"))
        st.dataframe(profile.reset_index(), hide_index=True)
