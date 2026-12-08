"""What the app stores, where, and what never leaves this computer."""
import streamlit as st

from src import frame
from src.i18n import t

value = frame.enter("Privacy")
for key in ("privacy.stored", "privacy.not_stored", "privacy.where", "privacy.extension", "privacy.delete"):
    st.markdown(t(key, path=value["db_path"]))
