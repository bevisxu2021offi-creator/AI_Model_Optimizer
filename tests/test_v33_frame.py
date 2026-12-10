"""V3.3 stage 2: design tokens in the theme, top navigation, lab, footer, language that follows the browser."""
import re
import tomllib
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


@pytest.fixture
def app(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    return AppTest.from_file(APP, default_timeout=120)


def test_theme_keys_exist_in_the_installed_streamlit_and_use_the_tokens():
    from streamlit import config as streamlit_config
    from src.ui.tokens import TOKENS
    settings = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))
    known = streamlit_config._config_options_template
    for section, values in settings.items():
        for key in values:
            assert f"{section}.{key}" in known, f"{section}.{key} is not a Streamlit 1.68 option"
    theme = settings["theme"]
    assert theme["primaryColor"] == TOKENS["brand"]
    assert theme["backgroundColor"] == TOKENS["canvas"]
    assert theme["secondaryBackgroundColor"] == TOKENS["surface"]
    assert theme["textColor"] == TOKENS["ink"]
    assert theme["borderColor"] == TOKENS["control-border"]
    assert theme["linkColor"] == TOKENS["brand"]
    assert theme["font"].startswith("IBM Plex Sans")
    assert settings["server"]["enableStaticServing"] is True
    face = theme["fontFaces"][0]
    assert face["family"] == "IBM Plex Sans"
    assert (ROOT / face["url"].removeprefix("app/")).exists()
    assert (ROOT / "static/fonts/OFL.txt").exists(), "the font licence ships with the font"


def test_theme_css_refers_to_tokens_only():
    from src.ui.tokens import TOKENS, css_variables
    css = (ROOT / "src/ui/theme.css").read_text(encoding="utf-8")
    assert not re.findall(r"#[0-9A-Fa-f]{3,8}\b", css), "colours belong in src/ui/tokens.py"
    used = set(re.findall(r"var\(--([a-z-]+)\)", css))
    assert used and used <= {*TOKENS, *[f"space-{n}" for n in (4, 8, 12, 16, 24, 32, 48)],
                             "radius-control", "radius-card", "radius-dialog", "radius-pill", "font-body"}
    assert f"--brand: {TOKENS['brand']}" in css_variables()


def test_navigation_has_three_main_pages_and_a_lab():
    from src import frame
    assert frame.LAB == ["Lab", "New Task", "Batch Optimization", "History", "Insights", "Research"]
    for key in ("Recommend", "My Usage", "Settings", *frame.LAB, "Privacy", "AI Usage"):
        assert (ROOT / frame.FILES[key]).exists(), key


def test_every_old_feature_is_within_two_clicks():
    from src import frame
    old_pages = ["Recommend", "My Usage", "Models", "Settings", "New Task", "Batch Optimization", "History",
                 "Insights", "Research", "Demo"]
    assert sorted(frame.FEATURE_MAP) == sorted(old_pages)
    for old, (new, clicks) in frame.FEATURE_MAP.items():
        assert clicks <= 2, old
        assert new in frame.FILES or new == "footer", (old, new)
    doc = (ROOT / "docs/UX_V3_3.md").read_text(encoding="utf-8")
    assert "新旧功能位置对照" in doc


def test_no_sidebar_navigation_and_language_selector_in_the_page(app):
    at = run(app)
    assert not at.sidebar.radio, "the sidebar radios are replaced by the top navigation"
    from src.i18n import STATE_KEY
    assert any(s.key == STATE_KEY for s in at.main.selectbox)
    assert at.session_state["current_page"] == "Recommend"


@pytest.mark.parametrize("key", ["Recommend", "My Usage", "Settings", "Lab", "New Task", "Batch Optimization",
                                 "History", "Insights", "Research", "Privacy"])
def test_each_page_opens(app, key):
    from src import frame
    at = run(app)
    at.switch_page(frame.FILES[key])
    run(at)
    assert at.session_state["current_page"] == key


def test_lab_lists_every_tool_with_a_purpose(app):
    from src import frame
    at = run(app)
    at.switch_page(frame.FILES["Lab"])
    run(at)
    links = [element.proto.label for element in at.get("page_link")]
    for key in frame.LAB[1:]:
        assert frame.page_title(key) in links
    captions = [c.value for c in at.caption]
    assert all(c.strip() for c in captions) and len(captions) >= len(frame.LAB) - 1


def test_models_and_prices_live_in_settings(app):
    from src import frame
    at = run(app)
    at.switch_page(frame.FILES["Settings"])
    run(at)
    headings = [m.value for m in at.markdown]
    assert "#### Models and prices" in headings
    assert any(len(d.value) >= 8 for d in at.dataframe), "the catalog table is shown"


def test_footer_links_privacy_and_version(app):
    from src.config import APP_VERSION
    at = run(app)
    footer = " ".join(m.value for m in at.markdown) + " ".join(c.value for c in at.caption)
    assert APP_VERSION in footer
    links = [element.proto.label for element in at.get("page_link")]
    assert "Privacy" in links and "Lab" not in links, "the lab is in the top navigation only"


@pytest.mark.parametrize("locale,expected", [("zh-CN", "zh"), ("zh-TW", "zh"), ("en-US", "en"), ("fr-FR", "en"),
                                             (None, "zh")])
def test_language_follows_the_browser(monkeypatch, locale, expected):
    from src.i18n import default_language
    monkeypatch.delenv("ROUTER_LANG", raising=False)
    assert default_language(locale) == expected
    monkeypatch.setenv("ROUTER_LANG", "en")
    assert default_language("zh-CN") == "en", "an explicit setting wins"


def test_demo_guide_uses_the_top_navigation(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_DEMO", "1")
    at = run(AppTest.from_file(APP, default_timeout=120))
    next(b for b in at.sidebar.button if b.label == "Start Guided Demo").click()
    run(at)
    seen = [at.session_state["current_page"]]
    for _ in range(5):
        next(b for b in at.sidebar.button if b.label == "Next").click()
        run(at)
        seen.append(at.session_state["current_page"])
    assert seen == ["AI Usage", "Recommend", "Recommend", "Batch Optimization", "Recommend", "Research"]
