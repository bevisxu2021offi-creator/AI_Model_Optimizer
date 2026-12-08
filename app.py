"""AI Optimizer: navigation and shared initialisation. Each page lives in src/pages/."""
import streamlit as st

from src import navigation
from src.browser_pairing import pairing
from src.config import BENCHMARK_PRIOR_WEIGHT, DEMO_PORT, FEEDBACK_HALF_LIFE_DAYS
from src.demo import DEMO_PATH, demo_enabled, reset_demo, sample_usage
from src.hosting import demo_launch_supported, hosted, session_database
from src.i18n import LANGUAGES, STATE_KEY, default_language, label, t
from src.pages import Context, activity, history, insights, models, research, routing, settings
from src.paths import history_path, pop_migration_notice
from src.product_ui import bridge_busy, cached_bridge, launch_demo, onboarding_done, recommend_page, usage_page
from src.state import load_state, load_training_stats, personalize

DEMO = demo_enabled()
HOSTED = hosted() and not DEMO


@st.cache_data
def training_stats():
    return load_training_stats(DEMO)


def learning_preferences():
    """Feedback half-life and benchmark prior. Kept in session state so every page uses the same values."""
    st.session_state.setdefault("pref_half_life", FEEDBACK_HALF_LIFE_DAYS)
    st.session_state.setdefault("pref_prior", BENCHMARK_PRIOR_WEIGHT)

    def store(name):
        st.session_state[f"pref_{name}"] = st.session_state[f"input_{name}"]

    st.number_input(t("prefs.half_life"), min_value=1, value=st.session_state.pref_half_life, key="input_half_life",
                    help=t("prefs.half_life.help"), on_change=store, args=("half_life",))
    st.number_input(t("prefs.prior"), min_value=1, value=st.session_state.pref_prior, key="input_prior",
                    help=t("prefs.prior.help"), on_change=store, args=("prior",))


st.set_page_config(page_title="AI Optimizer", layout="wide")
st.session_state.setdefault(STATE_KEY, default_language())
st.sidebar.selectbox(t("lang.label"), list(LANGUAGES), key=STATE_KEY, format_func=LANGUAGES.get)
# Hosted: every visitor gets a throwaway database whose random id lives only in their session.
DB_PATH = DEMO_PATH if DEMO else session_database(st.session_state) if HOSTED else history_path()
st.title(t("app.title"))
if HOSTED:
    st.warning(t("hosted.banner"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DEMO:
    if DEMO_PATH.is_symlink():
        st.error(t("demo.symlink"))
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
navigation.init(DEMO)
if not DEMO:
    legacy = None if HOSTED else pop_migration_notice(DB_PATH)
    if legacy:
        st.sidebar.info(t("migrated", legacy=legacy, target=DB_PATH))
    config = None if HOSTED else pairing(DB_PATH)  # hosted: never open the local bridge port
    if config:
        try:
            cached_bridge(DB_PATH).start(config)
        except OSError:
            st.sidebar.warning(bridge_busy())
    st.sidebar.radio(t("nav.label"), navigation.MAIN, key="nav_main", format_func=lambda p: label("page", p),
                     on_change=navigation.picked, args=("nav_main",))
    with st.sidebar.expander(t("nav.more"), expanded=st.session_state.nav_more is not None):
        st.radio(t("nav.more"), navigation.MORE, key="nav_more", format_func=lambda p: label("page", p),
                 on_change=navigation.picked, args=("nav_more",), label_visibility="collapsed")
        can_launch, why_not = demo_launch_supported(HOSTED)
        if can_launch and st.button(t("demo.launch")):
            launch_demo()
            st.link_button(t("demo.open"), f"http://127.0.0.1:{DEMO_PORT}/")
        elif not can_launch:
            st.caption(t("demo.unsupported_hosted") if HOSTED else t("demo.unsupported_missing"))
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

    st.sidebar.radio(t("nav.label"), navigation.DEMO, key="demo_page", format_func=lambda p: label("page", p))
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
    # The demo has no Settings page, so its learning preferences stay in the sidebar.
    with st.sidebar.expander(t("prefs.title")):
        learning_preferences()
page = navigation.current(DEMO)
if page != "Recommend":
    st.subheader(label("page", page), anchor=False)
half_life = st.session_state.get("pref_half_life", FEEDBACK_HALF_LIFE_DAYS)
prior = st.session_state.get("pref_prior", BENCHMARK_PRIOR_WEIGHT)

if page == "Recommend":
    recommend_page(DB_PATH, DEMO, HOSTED, show_onboarding=not DEMO and not onboarding_done(DB_PATH))
if page == "My Usage":
    usage_page(state.usage, hosted=HOSTED)

ctx = Context(DB_PATH, DEMO, page, state, personalize(state, half_life, prior), half_life, prior, HOSTED)
PAGES = {"New Task": routing, "Batch Optimization": routing, "History": history, "Models": models,
         "Research": research, "AI Usage": activity, "Insights": insights}
if page in PAGES:
    PAGES[page].render(ctx)
if page == "Settings" and DEMO:
    st.info(t("set.demo"))
if page == "Settings" and not DEMO:
    settings.render(ctx, learning_preferences)
