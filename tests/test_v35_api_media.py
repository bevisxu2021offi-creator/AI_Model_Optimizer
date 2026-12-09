from datetime import date

from src.catalog import store
from src.entry_recommend import recommend_entry
from tests.v35_fixtures import access


def _paid(path, provider, cap=10):
    access(path, allowed=(provider,), allow_api=True, api_monthly=10., api_per_task=cap,
           api_billed=0., api_billed_on=date.today().isoformat())


def _registry():
    return store.registry_frame(store.load("bundled/2026-12-09"), date(2026, 12, 9))


def test_openai_screenshot_prices_each_image_and_obeys_the_cap(tmp_path):
    path = tmp_path / "api.sqlite"
    _paid(path, "OpenAI")
    image = {"kind": "image", "size": 100_000, "width": 1024, "height": 1024}
    args = {"attachments": [image, image], "level": "low", "registry": _registry()}
    result = recommend_entry(path, "What is this Python error?", **args)
    pick = result["recommendation"]
    assert pick and pick["provider"] == "OpenAI"
    assert pick["estimate"]["media_input"]["estimate_tokens"] == 2458
    assert pick["estimate"]["media_input"]["upper_tokens"] == 2460
    assert pick["estimate"]["attachment_cost"][1] > 0
    result = recommend_entry(path, "What is this Python error?", budget=0., choose=pick["entry_id"], **args)
    assert result["recommendation"] is None and result["reason_code"] == "api_budget"


def test_gemini_scan_quantifies_only_documented_page_image_inputs(tmp_path):
    path = tmp_path / "api.sqlite"
    _paid(path, "Google")
    scan = {"kind": "pdf", "size": 1_000_000, "pages": 40, "text_layer": False}
    args = {"attachments": [scan], "registry": _registry()}
    result = recommend_entry(path, "Find the notice period in this scanned PDF.", **args)
    pick = result["recommendation"]
    assert pick and pick["provider"] == "Google"
    assert result["demand"] == "high"
    assert pick["estimate"]["media_input"]["upper_tokens"] == 40 * 1120
    assert pick["estimate"]["media_input"]["pdf_content_layer"] == "page_image"
    assert pick["estimate"]["multi_turn"]["upper"] >= pick["cost_upper"] * 3
    unknown = recommend_entry(path, "Summarize this PDF.", attachments=[{**scan, "text_layer": True}],
                              registry=args["registry"])
    assert unknown["recommendation"] is None


def test_openai_published_patch_example_and_uncertain_dimensions():
    from src.catalog.api_media import media_input

    image = {"kind": "image", "size": 1000, "width": 2048, "height": 2048}
    profile = {"attachments": [image], "attachment_needs": ["image"], "visual_detail": False}
    media, error = media_input("OpenAI", "gpt-6-astra", profile)
    assert error is None and media["estimate_tokens"] == 3000 and media["upper_tokens"] == 3001
    profile["attachments"] = [{**image, "width": None}]
    assert media_input("OpenAI", "gpt-6-astra", profile) == (None, "attachment_unknown")
    profile["attachments"] = [{**image, "width": 6000, "height": 6000}]
    profile["visual_detail"] = True
    assert media_input("OpenAI", "gpt-6-astra", profile) == (None, "attachment_limit")


def test_paid_media_does_not_displace_an_authorized_web_entry(tmp_path):
    path = tmp_path / "api.sqlite"
    access(path, allowed=("OpenAI", "Google"), free=("chatgpt-free",), allow_api=True,
           api_monthly=10., api_billed=0., api_billed_on=date.today().isoformat())
    image = {"kind": "image", "size": 100_000, "width": 1024, "height": 1024}
    result = recommend_entry(path, "What does the screenshot show?", attachments=[image], registry=_registry())
    assert result["recommendation"]["kind"] == "free"
    assert all(row["kind"] != "api" for row in result["alternatives"])


def test_openai_new_model_budgets_for_default_cache_writes_and_prices_conditional_hits(tmp_path):
    path = tmp_path / "api.sqlite"
    _paid(path, "OpenAI")
    registry = _registry().loc[["gpt-6-astra"]]
    image = {"kind": "image", "size": 1000, "width": 1024, "height": 1024}
    result = recommend_entry(path, "Explain the screenshot.", attachments=[image], level="low",
                             registry=registry, floor=0)
    pick = result["recommendation"]
    estimate = pick["estimate"]
    assert estimate["cache_write_multiplier"] == 1.25
    old_unbuffered_cost = (estimate["input_tokens"][1] * 10 + estimate["total_output_cap"] * 50) / 1e6
    assert pick["cost_upper"] > old_unbuffered_cost
    assert estimate["multi_turn"]["cache_hit"]["upper"] < estimate["multi_turn"]["upper"]
    blocked = recommend_entry(path, "Explain the screenshot.", attachments=[image], level="low",
                              registry=registry, floor=0, budget=old_unbuffered_cost)
    assert blocked["reason_code"] == "api_budget" and not blocked["recommendation"]
