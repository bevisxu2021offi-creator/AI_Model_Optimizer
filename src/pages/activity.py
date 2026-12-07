"""Demo-only AI Usage page with the sample collectors."""
import pandas as pd
import streamlit as st

from src.collectors.base import database
from src.demo import sample_usage


def render(ctx):
    db_path = ctx.db_path
    demo = ctx.demo
    usage = ctx.state.usage
    if demo and st.button("Run Sample Collectors"):
        st.write(f"Imported {sample_usage(db_path)} new sample events.")
        with database(db_path) as db:
            usage = pd.read_sql_query("SELECT * FROM usage_events ORDER BY timestamp DESC", db)
    days = st.selectbox("Time range", [1, 7, 30, "All time"], index=3 if demo else 1)
    dates = pd.to_datetime(usage["timestamp"], utc=True, errors="coerce", format="mixed")
    visible = usage if days == "All time" else usage[dates >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)]
    if visible.empty:
        st.info("No usage in this time range. Connect a local source in Settings or import metadata in History.")
    else:
        columns = st.columns(5)
        columns[0].metric("Usage events", len(visible))
        for column, field, label, measurement in zip(
                columns[1:], ["total_tokens", "total_tokens", "actual_cost", "estimated_cost"],
                ["Reported total tokens", "Estimated tokens", "Actual cost", "Estimated cost"],
                ["measured", "estimated", None, None]):
            values = visible[field] if measurement is None else visible.loc[
                visible["token_measurement"] == measurement, field]
            value = values.sum(min_count=1)
            column.metric(label, "Unknown" if pd.isna(value) else f"{value:,.0f}" if field == "total_tokens"
                          else f"${value:,.4f}")
        st.bar_chart(visible["model_id"].fillna("Unknown").value_counts())
        st.dataframe(visible.drop(columns=["source_event_id"]), hide_index=True)
