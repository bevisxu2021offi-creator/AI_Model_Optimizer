"""The global frame: top navigation (st.navigation, position="top"), the lab, the footer and page context.

Each page is a small file under views/ so Streamlit (and its test runner) can switch to it. app.py does the
shared set-up, stores it per browser session with keep(), builds the navigation and runs the chosen page.
"""
import streamlit as st

from src.i18n import t

FILES = {
    "Recommend": "views/recommend.py",
    "My Usage": "views/usage.py",
    "Settings": "views/settings.py",
    "Lab": "views/lab.py",
    "New Task": "views/new_task.py",
    "Batch Optimization": "views/batch.py",
    "History": "views/history.py",
    "Insights": "views/insights.py",
    "Research": "views/research.py",
    "AI Usage": "views/activity.py",
    "Privacy": "views/privacy.py",
}
URLS = {key: path.removeprefix("views/").removesuffix(".py").replace("_", "-") for key, path in FILES.items()}
MAIN = ["Recommend", "My Usage", "Settings"]
LAB = ["Lab", "New Task", "Batch Optimization", "History", "Insights", "Research"]
DEMO_MAIN = ["AI Usage", "Recommend"]
DEMO_LAB = ["New Task", "Batch Optimization", "History", "Research"]

# Where each V3.2 page went, and how many clicks from any page it takes now (docs/UX_V3_3.md §8).
FEATURE_MAP = {
    "Recommend": ("Recommend", 1),
    "My Usage": ("My Usage", 1),
    "Settings": ("Settings", 1),
    "Models": ("Settings", 1),           # Settings › Models and prices
    "New Task": ("New Task", 2),         # Lab menu › Advanced routing
    "Batch Optimization": ("Batch Optimization", 2),
    "History": ("History", 2),
    "Insights": ("Insights", 2),
    "Research": ("Research", 2),
    "Demo": ("footer", 1),               # footer link
}


def page_title(key):
    return t(f"page.{key}")


def pages(demo):
    """{section: [st.Page]} for st.navigation. The empty section is the three main entries."""
    def page(key, default=False, hidden=False):
        return st.Page(FILES[key], title=page_title(key), url_path=URLS[key], default=default,
                       visibility="hidden" if hidden else "visible")
    if demo:
        return {"": [page("AI Usage", default=True), page("Recommend")],
                t("nav.lab"): [page(key) for key in DEMO_LAB]}
    return {"": [page("Recommend", default=True), page("My Usage"), page("Settings")],
            t("nav.lab"): [page(key) for key in LAB],
            "_hidden": [page("Privacy", hidden=True)]}


def navigation(demo):
    sections = pages(demo)
    hidden = sections.pop("_hidden", [])
    if hidden:
        sections[""] = sections[""] + hidden
    chosen = st.navigation(sections, position="top")
    target = st.session_state.pop("_goto", None)
    if target in FILES:
        st.switch_page(FILES[target])
    return chosen


def go(key):
    """on_click target for 'next step' buttons: switch pages on the next run (callbacks cannot switch)."""
    st.session_state["_goto"] = key


def next_steps(*steps):
    """Buttons for an empty page: steps are (label, page key) pairs."""
    for column, (text, key) in zip(st.columns(len(steps)), steps):
        column.button(text, on_click=go, args=(key,), key=f"next-{key}-{text}")


def keep(**shared):
    """Store this run's shared objects (database path, state, preferences…) for the page file."""
    st.session_state["_frame"] = shared


def shared():
    return st.session_state["_frame"]


def enter(key, heading=True):
    """Called first by every page file: remembers which page is open and shows its heading."""
    st.session_state["current_page"] = key
    if heading:
        st.header(page_title(key), anchor=False)
    return shared()


def context(key):
    """The Context object the older page modules (src/pages/*) take."""
    from src.pages import Context
    value = enter(key)
    return Context(value["db_path"], value["demo"], key, value["state"], value["prefs"], value["half_life"],
                   value["prior"], value["hosted"])


def learning_preferences():
    """Feedback half-life and benchmark prior, kept in session state so every page uses the same values."""
    from src.config import BENCHMARK_PRIOR_WEIGHT, FEEDBACK_HALF_LIFE_DAYS
    st.session_state.setdefault("pref_half_life", FEEDBACK_HALF_LIFE_DAYS)
    st.session_state.setdefault("pref_prior", BENCHMARK_PRIOR_WEIGHT)

    def store(name):
        st.session_state[f"pref_{name}"] = st.session_state[f"input_{name}"]

    st.number_input(t("prefs.half_life"), min_value=1, value=st.session_state.pref_half_life, key="input_half_life",
                    help=t("prefs.half_life.help"), on_change=store, args=("half_life",))
    st.number_input(t("prefs.prior"), min_value=1, value=st.session_state.pref_prior, key="input_prior",
                    help=t("prefs.prior.help"), on_change=store, args=("prior",))


def footer(hosted, demo):
    """Lab, demo, privacy and version: plain links, no separators."""
    from src.hosting import demo_launch_supported
    from src.config import DEMO_PORT
    st.divider()
    # One row, vertically centred: a tertiary button is taller than a page link, so top alignment left the
    # demo link a few pixels low (V3.4 P9).
    columns = st.columns([1, 1, 1, 1.2], vertical_alignment="center")
    if not demo:
        columns[0].page_link(FILES["Lab"], label=page_title("Lab"))
        columns[1].page_link(FILES["Privacy"], label=page_title("Privacy"))
        can_launch, why_not = demo_launch_supported(hosted)
        if can_launch:
            if columns[2].button(t("demo.launch"), type="tertiary", key="footer-demo"):
                from src.product_ui import launch_demo
                launch_demo()
                st.link_button(t("demo.open"), f"http://127.0.0.1:{DEMO_PORT}/")
        else:
            columns[2].caption(t("demo.unsupported_hosted") if hosted else t("demo.unsupported_missing"))
    columns[3].caption(t("footer.version", version="v3.4"))
    # Required by both sources' terms wherever their data is shown (LMArena CC-BY-4.0; Artificial Analysis free API,
    # credited only when this computer has downloaded its data).
    from src.benchmarks.prior import sources
    st.caption(t("footer.benchmarks.aa" if sources()["artificial_analysis"] else "footer.benchmarks"))
