"""Models: historical training estimates and the API catalog."""
import streamlit as st


def render(ctx):
    registry = ctx.state.registry
    stats = ctx.state.stats
    st.subheader("Historical training estimates")
    st.dataframe(stats.reset_index(), hide_index=True)
    st.subheader("API model catalog")
    st.caption("Catalog entries require matching outcome data before they can enter the router.")
    st.dataframe(registry.reset_index(), hide_index=True)
