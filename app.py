"""AI Optimizer: shared set-up, top navigation and footer. Each page is a file under views/."""
import streamlit as st

from src.i18n import LANGUAGES, STATE_KEY, browser_locale, default_language, t
from src.ui import tokens

# Brand first, before the heavier imports, so the first screen has content within a second.
st.set_page_config(page_title="AI Optimizer", layout="centered")
tokens.apply()
st.session_state.setdefault(STATE_KEY, default_language(browser_locale()))
brand, language = st.columns([5, 1], vertical_alignment="center")
brand.markdown("**AI Optimizer**")
language.selectbox(t("lang.label"), list(LANGUAGES), key=STATE_KEY, format_func=LANGUAGES.get,
                   label_visibility="collapsed")

from src import frame  # noqa: E402
from src.config import BENCHMARK_PRIOR_WEIGHT, FEEDBACK_HALF_LIFE_DAYS  # noqa: E402
from src.demo import DEMO_PATH, demo_enabled, reset_demo, sample_usage  # noqa: E402
from src.hosting import hosted, session_database  # noqa: E402
from src.paths import history_path, pop_migration_notice  # noqa: E402
from src.product_ui import bridge_busy, cached_bridge  # noqa: E402
from src.state import load_state, load_training_stats, personalize  # noqa: E402
from src.ui import pairing as pairing_ui  # noqa: E402
from src import problems  # noqa: E402

DEMO = demo_enabled()
HOSTED = hosted() and not DEMO


@st.cache_data
def training_stats():
    return load_training_stats(DEMO)


# Hosted: every visitor gets a throwaway database whose random id lives only in their session.
DB_PATH = DEMO_PATH if DEMO else session_database(st.session_state) if HOSTED else history_path()
if HOSTED:
    st.warning(t("hosted.banner"))
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DEMO:
    if DEMO_PATH.is_symlink():
        st.error(t("demo.symlink"))
        st.stop()
    if not DEMO_PATH.exists():
        sample_usage(DEMO_PATH)
    st.info(t("demo.banner"))
    if st.sidebar.button(t("demo.reset")):
        reset_demo()
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()

state = load_state(DB_PATH, training_stats(), DEMO)
if not DEMO:
    legacy = None if HOSTED else pop_migration_notice(DB_PATH)
    if legacy:
        st.info(t("migrated", legacy=legacy, target=DB_PATH))
    if not HOSTED:  # hosted: never open the local bridge port
        from src.ml import embedding
        embedding.warm()  # multilingual matching loads in the background; recommendations never wait for it
        # The bridge runs paired or not, so the extension can ask to connect (one-click pairing).
        try:
            started = cached_bridge(DB_PATH).start(app_port=st.get_option("server.port"))
            if started and started.get("replaced"):
                st.toast(t("bridge.replaced", folder=started["replaced"]))
        except OSError:
            st.warning(bridge_busy())
        pairing_ui.ask(DB_PATH)
        pairing_ui.version_gap(DB_PATH)
else:
    # (instruction key, page). The instruction text lives in src/i18n.py as demo.step.0 … demo.step.5.
    guided_steps = [
        ("demo.step.0", "AI Usage"),
        ("demo.step.1", "Recommend"),
        ("demo.step.2", "Recommend"),
        ("demo.step.3", "Batch Optimization"),
        ("demo.step.4", "Recommend"),
        ("demo.step.5", "Research"),
    ]

    def set_demo_step(index):
        st.session_state.guided_step = index
        frame.go(guided_steps[index][1])

    with st.sidebar.expander(t("demo.guide"), expanded=True):
        step = st.session_state.get("guided_step")
        if step is None:
            st.button(t("demo.start"), on_click=set_demo_step, args=(0,))
        else:
            st.caption(t("demo.step", n=step + 1, total=len(guided_steps)))
            st.write(t(guided_steps[step][0]))
            previous, next_step = st.columns(2)
            previous.button(t("demo.previous"), on_click=set_demo_step, args=(step - 1,), disabled=step == 0)
            next_step.button(t("demo.next"), on_click=set_demo_step, args=(step + 1,),
                             disabled=step == len(guided_steps) - 1)
            st.button(t("demo.restart"), on_click=set_demo_step, args=(0,))
    # The demo has no Settings page, so its learning preferences stay in the sidebar.
    with st.sidebar.expander(t("prefs.title")):
        frame.learning_preferences()

half_life = st.session_state.get("pref_half_life", FEEDBACK_HALF_LIFE_DAYS)
prior = st.session_state.get("pref_prior", BENCHMARK_PRIOR_WEIGHT)
frame.keep(db_path=DB_PATH, demo=DEMO, hosted=HOSTED, state=state, prefs=personalize(state, half_life, prior),
           half_life=half_life, prior=prior)
try:
    frame.navigation(DEMO).run()
except Exception as problem:  # O9: kept locally (type and code location only), then shown as before
    problems.record(f"page:{st.session_state.get('current_page', '?')}", problem)
    raise
frame.footer(HOSTED, DEMO)
if not DEMO and not HOSTED:
    pairing_ui.watch(DB_PATH)
