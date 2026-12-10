"""V3.4 stage 0 quick fixes: P4 per-task cap, P5 default-floor wording, P8 per-system sync text, P9 footer row."""
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src import hosting
from src.i18n import STRINGS
from src.plan import save_plan
from src import quick_recommend
from src.quick_recommend import recommendation

ROOT = Path(__file__).resolve().parents[1]
APP = str(ROOT / "app.py")
HARD = "Design a distributed consensus protocol and prove its safety under network partitions."


def run(at):
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


@pytest.fixture
def home(tmp_path, monkeypatch):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_LANG", "zh")
    monkeypatch.delenv("ROUTER_DEMO", raising=False)
    at = run(AppTest.from_file(APP, default_timeout=120))
    at.db_path = tmp_path / "history.sqlite"
    return at


def recommend(at, task):
    at.text_area(key="quick_task").set_value(task)
    run(at)
    next(b for b in at.button if b.label == "推荐模型").click()
    return run(at)


def why_text(at):
    return "\n".join(m.value for m in at.markdown)


def captions(at):
    return "\n".join(c.value for c in at.caption)


# ---------------------------------------------------------------- P4: no hard per-task cap unless the user set one

def test_without_a_plan_budget_there_is_no_per_task_cap(tmp_path, monkeypatch):
    # Someone whose answers run long: the measured output reserve (4,000 tokens) puts the top model above $0.01,
    # which the old default cap turned into "no model fits $0.01 per task".
    monkeypatch.setattr(quick_recommend, "output_reserve", lambda db: {"records": 20, "alpha": .1, "output_tokens": 4000})
    db = tmp_path / "history.sqlite"
    result = recommendation(db, HARD, priority="Best Quality")
    assert result["relaxed"] is None, "a new user is not told that nothing fits a cap they never set"
    assert result["why"]["budget"] is None and result["why"]["budget_source"] == "none"
    assert result["recommendation"]["cost_upper"] > 0.01, "the best model is no longer filtered out by $0.01"


def test_monthly_budget_sets_the_per_task_cap(tmp_path):
    db = tmp_path / "history.sqlite"
    save_plan(db, plan="api", monthly_budget=3.0)
    result = recommendation(db, HARD, priority="Best Quality")
    assert result["why"]["budget_source"] == "monthly"
    assert result["why"]["budget"] == pytest.approx(result["pacing"]["per_task"])
    assert result["recommendation"]["cost_upper"] <= result["why"]["budget"] or result["relaxed"]


def test_a_cap_typed_by_the_user_wins(tmp_path):
    db = tmp_path / "history.sqlite"
    save_plan(db, plan="api", monthly_budget=3.0)
    result = recommendation(db, HARD, budget=0.0)
    assert result["why"]["budget_source"] == "manual" and result["why"]["budget"] == 0.0
    assert result["relaxed"] in {"budget", "budget_and_quality"}


def test_budget_field_starts_empty_and_web_cost_uses_the_plan(home):
    from tests.v35_fixtures import access
    access(home.db_path, free=("chatgpt-free",))
    assert home.number_input(key="quick_budget").value is None
    recommend(home, HARD)
    assert "免费，剩余额度未知" in why_text(home)
    assert home.session_state["quick_result"][1]["recommendation"]["cost"] == 0


def test_monthly_budget_is_shown_as_the_source_of_the_cap(home):
    from tests.v35_fixtures import api_access
    api_access(home.db_path, monthly=3.)
    recommend(home, HARD)
    assert "API 月硬上限为 $3" in why_text(home)


# ---------------------------------------------------------------- P5: the default floor is not "yours"

SUMS = "Write a Python function that sums sales by month."


def test_default_floor_is_not_shown_on_alternative_cards(home):
    from tests.v35_fixtures import access
    access(home.db_path, subs=("claude-pro",))
    recommend(home, SUMS)
    text = captions(home)
    assert "你设的效果下限" not in text
    assert "低于默认效果要求" not in text, "alternative cards stay quiet while the floor is the default"


def test_a_floor_the_user_moved_limits_paid_entries(home):
    from tests.v35_fixtures import api_access
    api_access(home.db_path)
    home.slider(key="quick_floor").set_value(1.)
    recommend(home, "Translate this paragraph into French.")
    result = home.session_state["quick_result"][1]
    assert result["recommendation"] is None
    assert result["excluded"]["quality_floor"] >= 1
    assert "效果门槛" in captions(home)


def test_default_floor_wording_in_the_main_card_points_to_more_options():
    assert STRINGS["floor.default"]["zh"] == "默认效果要求（可在「更多选项」里改）"
    assert "default" in STRINGS["floor.default"]["en"].lower()
    for key in ("result.relaxed.quality", "result.relaxed.quality.nocap", "result.relaxed.budget_and_quality"):
        for language in ("zh", "en"):
            assert "{floor}" in STRINGS[key][language], key


# ---------------------------------------------------------------- P8: sync instructions for this system

@pytest.mark.parametrize("platform,word,other", [("darwin", "macOS", "Windows"), ("win32", "Windows", "macOS"),
                                                 ("linux", "Linux", "macOS")])
def test_sync_text_names_only_the_current_system(monkeypatch, platform, word, other):
    monkeypatch.setattr(hosting.sys, "platform", platform)
    for lang in ("zh", "en"):
        text = hosting.sync_instructions(lang)
        assert word in text and other not in text
        assert "run.py sync enable" in text


def test_windows_command_uses_the_windows_python_path(monkeypatch):
    monkeypatch.setattr(hosting.sys, "platform", "win32")
    assert "py -3 run.py sync enable" in hosting.sync_instructions("zh")


def test_unsupported_system_does_not_claim_macos_only(monkeypatch):
    monkeypatch.setattr(hosting.sys, "platform", "freebsd")
    text = hosting.sync_instructions("zh")
    assert "macOS" not in text and "同步已启用的来源" in text


# ---------------------------------------------------------------- P9: footer row and tip buttons

def test_footer_is_one_centred_row_with_the_current_version(home):
    from src.config import APP_VERSION
    assert f"版本 {APP_VERSION}" in captions(home)
    source = (ROOT / "src/frame.py").read_text(encoding="utf-8")
    assert 'vertical_alignment="center"' in source.split("def footer")[1].split("\ndef ")[0]


def test_connect_tip_buttons_sit_side_by_side():
    source = (ROOT / "src/ui/recommend.py").read_text(encoding="utf-8")
    tip = source.split('key="connect-tip"')[1].split("\ndef ")[0]
    assert "horizontal=True" in tip and "st.columns" not in tip
