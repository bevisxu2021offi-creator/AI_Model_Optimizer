"""Settings (spec 4.4), including Models and prices (the V3.2 Models page)."""
import streamlit as st

from src import frame
from src.i18n import t
from src.pages import settings

ctx = frame.context("Settings")
if ctx.demo:
    st.info(t("set.demo"))
    st.markdown(f"#### {t('set.g.models')}")
    settings.models_and_prices(ctx)
else:
    settings.render(ctx, frame.learning_preferences)
