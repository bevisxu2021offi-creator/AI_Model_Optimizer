"""Product promises (D10). Each test is one sentence we tell users; if it fails, the product broke that promise.

Promises that a later V3.6 stage delivers are marked xfail(strict=True): they must fail today, and the marker has to
be removed in the commit that makes them true.
"""
from datetime import date

import pytest

from src.entry_recommend import recommend_entry
from tests.v35_fixtures import access

TODAY = date.today().isoformat()


@pytest.fixture(autouse=True)
def newest_catalog(tmp_path, monkeypatch):
    """Promises hold for what a new user gets: the newest bundled catalog, not the 8-model list older tests pin."""
    (tmp_path / "catalog").mkdir()
    monkeypatch.setenv("ROUTER_CATALOG_DIR", str(tmp_path / "catalog"))


def api_user(path, vendors, monthly=20.):
    return access(path, allowed=vendors, allow_api=True, api_monthly=monthly, api_billed=0.,
                  api_billed_on=TODAY, api_per_task=None)


def test_a_simple_task_on_the_current_site_suggests_a_lighter_model(tmp_path):
    """U10: on chatgpt.com with the strongest model open, a one-line translation points to a lighter model."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("chatgpt-plus",))
    result = recommend_entry(path, "把“你好”翻译成英文", host="chatgpt.com", current_model="gpt-6.2-sol", api=False)
    assert result["vs_current"] == "switch" and result["recommendation"]["model"] != "gpt-6.2-sol"


def test_a_hard_task_keeps_the_tag_quiet_when_the_current_model_fits(tmp_path):
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    result = recommend_entry(path, "帮我调试一个 Python 多线程死锁问题", host="claude.ai", current_model="Opus",
                             api=False)
    assert result["vs_current"] in {"same", "fits"}   # U19: Sonnet is suggested, and Opus open is fine too


def test_a_hard_task_on_chatgpt_stays_quiet_when_the_evidence_cannot_tell_the_models_apart(tmp_path):
    """U10 (script H): with GPT-6.2 Sol open, a deadlock question does not push a model whose benchmark range overlaps."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("chatgpt-plus",))
    result = recommend_entry(path, "帮我调试一个 Python 多线程死锁问题", host="chatgpt.com",
                             current_model="gpt-6.2-sol", api=False)
    assert result["vs_current"] in {"same", "fits"}


def test_asking_for_todays_news_needs_the_web(tmp_path):
    """U11: "今天有什么重要新闻？" is only answered by an entry that can search."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("chatgpt-plus",))
    result = recommend_entry(path, "今天有什么重要新闻？", host="chatgpt.com", api=False)
    assert result["tools"] == ["web"]


def test_translating_a_sentence_about_today_does_not_need_the_web(tmp_path):
    """U11: Claude and Gemini stay available for "translate: 今天天气很好"."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",), free=("google-ai-free",))
    result = recommend_entry(path, "把这句话翻译成英文：今天天气很好", api=False)
    assert result["tools"] == [] and result["recommendation"]["host"] == "claude.ai"


def test_an_api_only_user_with_anthropic_or_deepseek_gets_a_text_recommendation(tmp_path):
    """U13: plain text is priced from the catalog; it does not need verified attachment billing."""
    path = tmp_path / "d.sqlite"
    api_user(path, ("Anthropic", "DeepSeek"))
    for task in ("帮我写一封请假邮件", "Explain recursion with a short Python example", "证明根号 2 是无理数"):
        pick = recommend_entry(path, task)["recommendation"]
        assert pick and pick["kind"] == "api" and pick["provider"] in {"Anthropic", "DeepSeek"}, task


def test_an_attachment_without_verified_api_billing_is_excluded_with_a_reason(tmp_path):
    path = tmp_path / "d.sqlite"
    api_user(path, ("Anthropic",))
    image = [dict(kind="image", size=120_000, width=800, height=600)]
    result = recommend_entry(path, "这个报错是什么意思？", attachments=image)
    assert result["recommendation"] is None and result["reason_code"] == "api_attachment_rules_unknown"


def test_a_web_task_keeps_api_models_that_can_search_and_prices_the_search(tmp_path):
    """U14: models whose catalog entry lists web search stay; the search fee is inside the cost range."""
    path = tmp_path / "d.sqlite"
    api_user(path, ("OpenAI",))
    result = recommend_entry(path, "今天旧金山天气怎么样")
    pick = result["recommendation"]
    assert pick and pick["kind"] == "api"
    search = pick["estimate"]["web_search"]
    assert max(search["usd_per_call"]) > 0 and search["source"].startswith("https://")
    assert pick["cost_upper"] >= search["fees"][1] > 0


def test_a_short_textbook_proof_does_not_use_the_strongest_model(tmp_path):
    """U15."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",))
    assert recommend_entry(path, "证明根号 2 是无理数", api=False)["recommendation"]["family"] != "Opus"


def test_a_new_user_gets_a_recommendation_without_settings(tmp_path):
    result = recommend_entry(tmp_path / "d.sqlite", "帮我写一封请假邮件", api=False)
    assert result["recommendation"] is not None


@pytest.mark.parametrize("region", ["other", "CN"])
def test_every_region_gets_a_recommendation(tmp_path, region):
    path = tmp_path / "d.sqlite"
    access(path, free=("chatgpt-free", "google-ai-free"), region=region)
    assert recommend_entry(path, "帮我写一封请假邮件", api=False)["recommendation"] is not None


@pytest.mark.parametrize("plan", __import__("src.ui.access_form", fromlist=["USABLE"]).USABLE)
def test_every_subscription_the_form_offers_is_used(tmp_path, plan):
    """U5: a plan that can be chosen is used; the others (Kimi, Qwen) are named as not supported, not offered."""
    path = tmp_path / "d.sqlite"
    access(path, subs=(plan,))
    assert recommend_entry(path, "帮我写一封请假邮件", api=False)["recommendation"]["plan"] == plan


def test_the_settings_sentence_about_choosing_nothing_is_true(tmp_path):
    """U2: Settings says "with nothing chosen, only free versions are suggested"."""
    from src.i18n import STRINGS
    assert "免费版" in STRINGS["set.plan.mine.none"]["zh"]
    path = tmp_path / "d.sqlite"
    access(path)
    result = recommend_entry(path, "帮我写一封请假邮件", api=False)
    assert result["recommendation"]["kind"] == "free"


def test_models_are_named_as_the_catalog_names_them(tmp_path):
    """U18: "GPT-6 Luna", not the internal ID "gpt-6-luna"; the stored entry ID does not change."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("chatgpt-plus",))
    pick = recommend_entry(path, "把“你好”翻译成英文", host="chatgpt.com", api=False)["recommendation"]
    assert pick["label"] == "GPT-6 Luna" and pick["entry_id"] == "chatgpt.com:chatgpt-plus:gpt-6-luna"


def test_chatgpt_free_is_named_without_guessing_the_model(tmp_path, monkeypatch):
    """U17: the free ChatGPT plan is "ChatGPT 免费版（具体型号以页面为准）", never a guessed model."""
    from src import i18n
    from src.ui import entry_result
    monkeypatch.setattr(i18n, "lang", lambda: "zh")
    monkeypatch.setattr(entry_result, "lang", lambda: "zh")
    shown = entry_result.shown
    path = tmp_path / "d.sqlite"
    access(path, free=("chatgpt-free",))
    pick = recommend_entry(path, "把“你好”翻译成英文", host="chatgpt.com", api=False)["recommendation"]
    assert pick["model"] is None and pick["model_on_page"]
    assert shown(pick) == "ChatGPT 免费版（具体型号以页面为准）"


def test_unconfirmed_web_search_is_noted_not_excluded(tmp_path):
    """U12: Gemini and Claude Pro are not dropped for a weather question; the card says web search is unconfirmed."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",), free=("google-ai-free",))
    result = recommend_entry(path, "今天旧金山天气怎么样", host="claude.ai", api=False)
    pick = result["recommendation"]
    assert pick["host"] == "claude.ai" and pick["tools_unverified"] == ["web"]
    anywhere = recommend_entry(path, "今天旧金山天气怎么样", api=False)
    assert {row["host"] for row in [anywhere["recommendation"], *anywhere["alternatives"]]} >= {"claude.ai", "gemini.google.com"}


def test_confirmed_web_search_has_no_note(tmp_path):
    """U12: ChatGPT's help page confirms web search on every plan, so there is nothing to warn about."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("chatgpt-plus",))
    pick = recommend_entry(path, "今天旧金山天气怎么样", host="chatgpt.com", api=False)["recommendation"]
    assert pick["tools_unverified"] == []


def _hosts(result):
    return [row["host"] for row in [result["recommendation"], *result["alternatives"]]]


def test_every_site_gets_a_turn_when_no_site_is_open(tmp_path):
    """U16: with Claude Pro, ChatGPT Free and Gemini Free, Gemini is among the options, not crowded out by Claude."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",), free=("chatgpt-free", "google-ai-free"))
    assert {"claude.ai", "chatgpt.com", "gemini.google.com"} <= set(_hosts(recommend_entry(path, "写一封感谢信", api=False)))


def test_another_site_is_offered_only_with_a_reason(tmp_path):
    """U16: on a site, another site appears only when clearly better or able to do what this site cannot."""
    path = tmp_path / "d.sqlite"
    access(path, subs=("claude-pro",), free=("chatgpt-free", "google-ai-free"))
    # Overlapping benchmark ranges: stay on Claude.
    assert set(_hosts(recommend_entry(path, "写一封感谢信", host="claude.ai", api=False))) == {"claude.ai"}
    # Gemini is not confirmed to search the web; ChatGPT is.
    result = recommend_entry(path, "今天旧金山天气怎么样", host="gemini.google.com", api=False)
    assert result["recommendation"]["host"] == "gemini.google.com"
    away = [row for row in result["alternatives"] if row["host"] != "gemini.google.com"]
    assert away and all(row["elsewhere"] == "web" for row in away) and "chatgpt.com" in {row["host"] for row in away}


def test_the_extension_adds_nothing_to_chat_pages():
    """Suggestions live in the side panel: every script the extension runs on a chat page only reads it."""
    import json
    import re
    from pathlib import Path
    folder = Path(__file__).resolve().parents[1] / "extensions/chrome"
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    sources = (folder / "background.js").read_text(encoding="utf-8") + (folder / "page_watch.js").read_text(encoding="utf-8")
    lists = re.findall(r"(?:js|files)\s*:\s*\[([^\]]*)\]", sources)
    on_page = {name for found in lists for name in re.findall(r'"([\w.]+\.js)"', found)}
    assert {"page_read.js", "content.js"} <= on_page and "content_scripts" not in manifest
    adds = re.compile(r"createElement|attachShadow|appendChild|append\(|prepend\(|insertAdjacent|innerHTML|outerHTML"
                      r"|insertBefore|replaceWith|document\.write|insertCSS")
    assert not [name for name in sorted(on_page) if adds.search((folder / name).read_text(encoding="utf-8"))]
    assert "insertCSS" not in sources
