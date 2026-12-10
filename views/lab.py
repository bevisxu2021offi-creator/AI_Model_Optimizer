"""Lab: every advanced tool, each with one line on what it is for."""
import streamlit as st

from src import frame
from src.i18n import t

shared = frame.enter("Lab")
st.caption(t("lab.intro"))
for key in frame.LAB[1:]:
    st.page_link(frame.FILES[key], label=frame.page_title(key))
    st.caption(t(f"lab.{key}"))
if not shared["demo"]:
    st.divider()
    frame.demo_launcher(shared["hosted"])
