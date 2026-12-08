"""Settings, including Models and prices (the V3.2 Models page)."""
import streamlit as st

from src import frame
from src.i18n import t
from src.pages import models, settings

ctx = frame.context("Settings")
if ctx.demo:
    st.info(t("set.demo"))
else:
    settings.render(ctx, frame.learning_preferences)
st.subheader(t("set.models"), anchor=False)
models.render(ctx)
