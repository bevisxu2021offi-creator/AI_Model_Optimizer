"""AI Optimizer: navigation and shared initialisation. Each page lives in src/pages/."""
import streamlit as st

from src.browser_pairing import pairing
from src.config import BENCHMARK_PRIOR_WEIGHT, DEMO_PORT, FEEDBACK_HALF_LIFE_DAYS
from src.demo import DEMO_PATH, demo_enabled, reset_demo, sample_usage
from src.hosting import demo_launch_supported, hosted, session_database
from src.pages import Context, activity, history, insights, models, research, routing, settings
from src.paths import history_path, pop_migration_notice
from src.product_ui import BRIDGE_BUSY, cached_bridge, launch_demo, onboarding, onboarding_done, recommend_page, usage_page
from src.state import load_state, load_training_stats, personalize

DEMO = demo_enabled()
HOSTED = hosted() and not DEMO


@st.cache_data
def training_stats():
    return load_training_stats(DEMO)


st.set_page_config(page_title="AI Optimizer", layout="wide")
# Hosted: every visitor gets a throwaway database whose random id lives only in their session.
DB_PATH = DEMO_PATH if DEMO else session_database(st.session_state) if HOSTED else history_path()
st.title("AI Optimizer")
if HOSTED:
    st.warning("Trial version: your data is kept only for this browser session. Do not enter sensitive information.")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DEMO:
    if DEMO_PATH.is_symlink():
        st.error("Use a regular, isolated demo database.")
        st.stop()
    if not DEMO_PATH.exists():
        sample_usage(DEMO_PATH)
    st.info("Classroom demo · Synthetic usage and feedback. Public benchmark predictions run locally.")
    if st.sidebar.button("Reset Demo"):
        reset_demo()
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()

state = load_state(DB_PATH, training_stats(), DEMO)
if not DEMO:
    legacy = None if HOSTED else pop_migration_notice(DB_PATH)
    if legacy:
        st.sidebar.info(f"Your history was copied from {legacy} to {DB_PATH}. The old file was kept.")
    config = None if HOSTED else pairing(DB_PATH)  # hosted: never open the local bridge port
    if config:
        try:
            cached_bridge(DB_PATH).start(config)
        except OSError:
            st.sidebar.warning(BRIDGE_BUSY)
    section = st.sidebar.radio("Navigation", ["Recommend", "My Usage", "Models", "Settings", "More"])
    if section == "More":
        page = st.sidebar.radio("More tools", ["Advanced routing", "Batch Optimization", "History", "Insights", "Research"])
        can_launch, why_not = demo_launch_supported(HOSTED)
        if can_launch and st.sidebar.button("Launch offline Demo"):
            launch_demo()
            st.sidebar.link_button("Open Demo", f"http://127.0.0.1:{DEMO_PORT}/")
        elif not can_launch:
            st.sidebar.caption(why_not)
        if page == "Advanced routing":
            page = "New Task"
    else:
        page = section
else:
    guided_steps = [
        ("View synthetic usage and run sample collectors.", "AI Usage"),
        ("Load the coding preset and request a recommendation.", "Recommend"),
        ("Review the model, evidence and estimated cost.", "Recommend"),
        ("Load the batch preset and compare the result under a smaller budget.", "Batch Optimization"),
        ("Open Record result and save a simulated model rating.", "Recommend"),
        ("Review the held-out research results.", "Research"),
    ]

    def set_demo_step(index):
        st.session_state.guided_step = index
        st.session_state.demo_page = guided_steps[index][1]

    page = st.sidebar.radio(
        "Navigation", ["AI Usage", "Recommend", "New Task", "Batch Optimization", "History", "Research"],
        key="demo_page",
    )
    with st.sidebar.expander("Guided demo", expanded=True):
        step = st.session_state.get("guided_step")
        if step is None:
            st.button("Start Guided Demo", on_click=set_demo_step, args=(0,))
        else:
            st.caption(f"Step {step + 1} of {len(guided_steps)}")
            st.write(guided_steps[step][0])
            previous, next_step = st.columns(2)
            previous.button("Previous", on_click=set_demo_step, args=(step - 1,), disabled=step == 0)
            next_step.button("Next", on_click=set_demo_step, args=(step + 1,),
                             disabled=step == len(guided_steps) - 1)
            st.button("Restart guide", on_click=set_demo_step, args=(0,))
st.header(page if page != "New Task" or DEMO else "Advanced routing", anchor=False)
with st.sidebar.expander("Learning preferences"):
    half_life = st.number_input("Feedback half-life (days)", min_value=1, value=FEEDBACK_HALF_LIFE_DAYS)
    prior = st.number_input("Benchmark prior weight", min_value=1, value=BENCHMARK_PRIOR_WEIGHT)

if page == "Recommend":
    if not DEMO and not onboarding_done(DB_PATH):
        onboarding(DB_PATH, HOSTED)
    else:
        recommend_page(DB_PATH, DEMO)
if page == "My Usage":
    usage_page(state.usage)

ctx = Context(DB_PATH, DEMO, page, state, personalize(state, half_life, prior), half_life, prior, HOSTED)
PAGES = {"New Task": routing, "Batch Optimization": routing, "History": history, "Models": models,
         "Research": research, "AI Usage": activity, "Insights": insights}
if page in PAGES:
    PAGES[page].render(ctx)
if page == "Settings" and DEMO:
    st.info("Live log sources are disabled in Demo Mode.")
if page == "Settings" and not DEMO:
    settings.render(ctx)
