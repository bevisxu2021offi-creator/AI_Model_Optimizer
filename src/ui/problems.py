"""O9: Settings → "Report a problem": the local error record as text to paste into a GitHub issue."""
import streamlit as st

from src import browser_pairing, problems
from src.catalog import store
from src.config import APP_VERSION
from src.i18n import t


def export(db_path):
    with st.expander(t("v36.problems")):
        st.caption(t("v36.problems.caption"))
        text = problems.report({"app": APP_VERSION, "extension shipped": browser_pairing.shipped_extension(),
                                "extension paired": browser_pairing.seen_extension(db_path) or "not paired",
                                "catalog": store.active_ref()})
        st.code(text, language=None)  # the code block has a copy button
        st.download_button(t("v36.problems.download"), text, "ai-optimizer-problem-report.txt", "text/plain",
                           key="problems-download")
