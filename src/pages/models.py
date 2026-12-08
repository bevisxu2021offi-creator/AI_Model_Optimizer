"""Models: historical training estimates and the API catalog."""
import streamlit as st

from src.i18n import t


def render(ctx):
    registry = ctx.state.registry
    stats = ctx.state.stats
    st.subheader(t("models.training"))
    st.dataframe(stats.reset_index(), hide_index=True)
    st.subheader(t("models.catalog"))
    st.caption(t("models.catalog.help"))
    st.dataframe(registry.reset_index(), hide_index=True)
