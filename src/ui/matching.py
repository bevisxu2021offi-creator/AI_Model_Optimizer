"""The multilingual matching model on the result card (P6): why a non-English task could not be matched, and what
to do. U6: one plain sentence and two actions; the raw error text only under "technical details"."""
import streamlit as st

from src.frame import go
from src.i18n import t


def _retry(source=None):
    from src.ml import embedding, embedding_install
    if source:
        embedding_install.set_source(source)
    embedding.warm(source, retry=True)


def matching(result):
    state = result.get("matching")
    if not state or state == "ready":
        return
    if state != "failed":
        st.caption(t(f"why.matching.{state}"))
        if state == "missing":
            st.button(t("why.matching.fix"), key="matching-fix", on_click=_retry)
        return
    from src.ml.embedding_install import last_attempt
    st.caption(t("why.matching.failed"))
    first, second = st.columns(2)
    first.button(t("why.matching.other_source"), key="matching-other", on_click=_retry, args=("modelscope",))
    second.button(t("why.matching.offline"), key="matching-offline", on_click=go, args=("Settings",))
    errors = (last_attempt() or {}).get("errors") or {}
    if errors:
        with st.expander(t("why.matching.details")):
            st.code("\n".join(f"{name}: {text}" for name, text in errors.items()), language=None)
