"""Lab: every advanced tool, each with one line on what it is for."""
import streamlit as st

from src import frame, web_ratings
from src.i18n import label, t
from src.web_routes import NAMES

shared = frame.enter("Lab")
st.caption(t("lab.intro"))
for key in frame.LAB[1:]:
    st.page_link(frame.FILES[key], label=frame.page_title(key))
    st.caption(t(f"lab.{key}"))
if not shared["demo"]:
    rated = web_ratings.summary(shared["db_path"])
    if rated:   # P7 ②: the person's own scores for web answers
        st.subheader(t("v36.ratings"), anchor=False)
        st.dataframe([{t("v36.ratings.site"): r["host"], t("col.model"): NAMES.get(r["model"], r["model"] or "—"),
                       t("v36.ratings.type"): label("cat", r["category"]), t("v36.ratings.good"): f"{r['good']}/{r['total']}"}
                      for r in rated], hide_index=True)
    st.divider()
    frame.demo_launcher(shared["hosted"])
