"""Sidebar navigation state, shared by app.py and the "next step" buttons on empty pages."""
import streamlit as st

MAIN = ["Recommend", "My Usage", "Models", "Settings"]
MORE = ["New Task", "Batch Optimization", "History", "Insights", "Research"]
DEMO = ["AI Usage", "Recommend", "New Task", "Batch Optimization", "History", "Research"]


def init(demo):
    if demo:
        st.session_state.setdefault("demo_page", DEMO[0])
    else:
        st.session_state.setdefault("nav_main", MAIN[0])
        st.session_state.setdefault("nav_more", None)


def picked(group):
    """on_change for the two radios: choosing in one clears the other, so exactly one page is active."""
    other = "nav_more" if group == "nav_main" else "nav_main"
    if st.session_state.get(group) is not None:
        st.session_state[other] = None


def go(page):
    """on_click target: open a page from a button."""
    if "demo_page" in st.session_state and page in DEMO:
        st.session_state.demo_page = page
    elif page in MAIN:
        st.session_state.nav_main, st.session_state.nav_more = page, None
    else:
        st.session_state.nav_main, st.session_state.nav_more = None, page


def current(demo):
    if demo:
        return st.session_state.demo_page
    return st.session_state.get("nav_more") or st.session_state.get("nav_main") or MAIN[0]


def next_steps(*steps):
    """Buttons for an empty page: steps are (label, page) pairs."""
    for column, (text, page) in zip(st.columns(len(steps)), steps):
        column.button(text, on_click=go, args=(page,), key=f"next-{page}-{text}")
