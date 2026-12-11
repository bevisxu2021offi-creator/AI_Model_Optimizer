"""V3.4 stage 1: one parser per vendor, tested on the 2026-12-09 (UTC) snapshot of its official pages.

Expected values were read off those pages by hand. If a vendor changes its page layout, the matching test here
fails (or the record turns needs_review) instead of a wrong price slipping into the catalog.
"""
from datetime import date
from functools import lru_cache
from pathlib import Path

import pytest

from src.catalog import build, schema
from src.catalog.parsers.common import ParseError

SNAPSHOT = Path(__file__).resolve().parents[1] / "data/catalog/snapshots/2026-12-09"
DAY = date(2026, 12, 9)


@lru_cache(maxsize=None)
def parsed(vendor):
    return {r["model_id"]: r for r in build.parse_snapshot(SNAPSHOT, only=[vendor])[0]}


def price(record, when=DAY, **extra):
    return schema.price_at(record, when, **extra)


def test_every_record_from_every_vendor_is_complete():
    records, failures = build.parse_snapshot(SNAPSHOT)
    assert not failures, failures
    for record in records:
        assert schema.validate(record) == [], (record["model_id"], schema.validate(record))
        assert record["checked_on"] == "2026-12-09" and record["source_url"].startswith("https://")


# ---------------------------------------------------------------- OpenAI

def test_openai_flagship_prices_limits_and_long_context_tier():
    astra = parsed("openai")["gpt-6.2-astra"]
    assert astra["verification"] == "verified"
    assert price(astra)["input"] == 8.0 and price(astra)["output"] == 40.0 and price(astra)["cached_input"] == 0.4
    assert price(astra, input_tokens=272_001)["input"] == 16.0 and price(astra, input_tokens=272_001)["output"] == 60.0
    assert (astra["context_tokens"], astra["max_input_tokens"], astra["max_output_tokens"]) == (1_050_000, 922_000, 128_000)
    assert astra["batch"] == {"input": 4.0, "output": 20.0}
    assert astra["reasoning"] == {"supported": True, "can_disable": False}
    assert astra["modalities"] == {"input": ["text", "image"], "output": ["text"]}
    assert "web_search" in astra["tools"]


def test_openai_gpt5_family_shuts_down_on_december_11():
    models = parsed("openai")
    for model_id, replacement in (("gpt-5", "gpt-6.2-sol"), ("gpt-5-mini", "gpt-6.1-terra"), ("gpt-5-nano", "gpt-6-luna")):
        record = models[model_id]
        assert record["retirement_date"] == "2026-12-11" and record["replacement"] == replacement
        assert schema.status(record, DAY) == "deprecating"
        assert schema.status(record, date(2026, 12, 11)) == "retired"
        assert not schema.recommendable(record, date(2026, 12, 11))


def test_openai_simple_table_model():
    mini = parsed("openai")["gpt-5.4-mini"]
    assert (price(mini)["input"], price(mini)["output"], price(mini)["cached_input"]) == (0.75, 4.5, 0.075)
    assert "gpt-5.4-mini-2026-03-17" in mini["aliases"]
    assert schema.status(mini, DAY) == "current"


def test_openai_changed_table_header_is_an_error_not_a_guess():
    pages, manifest = build.load(SNAPSHOT)
    pages["openai"]["pricing"] = pages["openai"]["pricing"].replace("Short context input", "Input (short)")
    with pytest.raises(ParseError):
        build.parse_vendor("openai", pages["openai"], manifest)


# ---------------------------------------------------------------- Anthropic

def test_anthropic_current_lineup():
    models = parsed("anthropic")
    opus = models["claude-opus-5-5"]
    assert (price(opus)["input"], price(opus)["output"], price(opus)["cached_input"]) == (4.0, 20.0, 0.2)
    assert opus["batch"] == {"input": 2.0, "output": 10.0}
    assert (opus["context_tokens"], opus["max_output_tokens"]) == (1_000_000, 128_000)
    assert opus["reasoning"]["can_disable"] is False  # "Adaptive (always on)"
    assert models["claude-fable-5-2"]["verification"] == "verified"
    assert price(models["claude-sonnet-5-5"])["input"] == 2.0


def test_anthropic_haiku_55_is_priced_by_prompt_length():
    haiku = parsed("anthropic")["claude-haiku-5-5"]
    assert (price(haiku, input_tokens=100_000)["input"], price(haiku, input_tokens=100_000)["output"]) == (0.10, 0.50)
    assert (price(haiku, input_tokens=100_001)["input"], price(haiku, input_tokens=100_001)["output"]) == (0.50, 2.50)


def test_anthropic_lifecycles():
    models = parsed("anthropic")
    old = models["claude-haiku-4-5-20251001"]
    assert schema.status(old, DAY) == "legacy" and old["release_date"] == "2025-10-15"
    assert (old["context_tokens"], old["max_output_tokens"]) == (200_000, 64_000)
    opus45 = models["claude-opus-4-5-20251101"]
    assert (opus45["deprecation_date"], opus45["retirement_date"]) == ("2026-11-23", "2027-01-22")
    assert schema.status(opus45, DAY) == "deprecating"
    assert schema.status(models["claude-opus-5-5"], DAY) == "current"


# ---------------------------------------------------------------- Google

def test_gemini_promotional_price_ends_on_december_31():
    flash = parsed("google")["gemini-3.8-flash"]
    assert price(flash, date(2026, 12, 31))["input"] == 0.75 and price(flash, date(2026, 12, 31))["kind"] == "promotional"
    after = price(flash, date(2027, 1, 1))
    assert (after["input"], after["output"], after["cached_input"], after["kind"]) == (1.5, 7.5, 0.15, "standard")


def test_gemini_4_argon_routes_to_carbon_from_december_15():
    models = parsed("google")
    argon = models["gemini-4-argon"]
    assert (argon["retirement_date"], argon["replacement"], argon["release_date"]) == ("2026-12-15", "gemini-4-carbon", "2026-10-13")
    assert schema.status(argon, DAY) == "deprecating" and schema.status(argon, date(2026, 12, 15)) == "retired"
    carbon = models["gemini-4-carbon"]
    assert (price(carbon)["input"], price(carbon)["output"]) == (4.0, 20.0)
    assert (carbon["context_tokens"], carbon["max_output_tokens"]) == (1_048_576, 65_536)
    assert carbon["batch"] == {"input": 2.0, "output": 10.0}


def test_gemini_pro_preview_is_priced_by_prompt_length():
    pro = parsed("google")["gemini-3.1-pro-preview"]
    assert (price(pro, input_tokens=200_000)["input"], price(pro, input_tokens=200_001)["output"]) == (2.0, 18.0)


def test_gemini_flash_lite_keeps_the_text_price():
    lite = parsed("google")["gemini-3.1-flash-lite"]
    assert lite["verification"] == "verified"
    assert (price(lite)["input"], price(lite)["output"], price(lite)["cached_input"]) == (0.25, 1.5, 0.025)
    assert any("audio" in note for note in lite["notes"])


# ---------------------------------------------------------------- DeepSeek

def test_deepseek_peak_and_off_peak():
    from datetime import datetime, timezone
    pro = parsed("deepseek")["deepseek-v4-pro"]
    assert (price(pro)["input"], price(pro)["output"], price(pro)["cached_input"]) == (1.32, 3.96, 0.044)
    saturday = datetime(2026, 12, 12, 7, tzinfo=timezone.utc)
    monday_peak = datetime(2026, 12, 7, 7, tzinfo=timezone.utc)
    monday_night = datetime(2026, 12, 7, 12, tzinfo=timezone.utc)
    assert (price(pro, saturday)["input"], price(pro, saturday)["output"]) == (0.66, 1.98)
    assert price(pro, monday_peak)["input"] == 1.32 and price(pro, monday_night)["input"] == 0.66
    assert (pro["context_tokens"], pro["max_output_tokens"]) == (1_000_000, 384_000)
    assert pro["modalities"]["input"] == ["text"] and pro["reasoning"]["can_disable"] is True


def test_deepseek_flash_keeps_its_retired_names_as_aliases():
    flash = parsed("deepseek")["deepseek-flash"]
    assert (price(flash)["input"], price(flash)["output"]) == (0.3, 1.2)
    assert "deepseek-v4-flash" in flash["aliases"] and "image" in flash["modalities"]["input"]


# ---------------------------------------------------------------- Alibaba

def test_qwen_international_price_and_mainland_availability():
    models = parsed("alibaba")
    max38 = models["qwen3.8-max"]
    assert (price(max38)["input"], price(max38)["output"]) == (2.0, 6.0)
    assert price(max38, region="cn")["input"] == 1.65
    assert max38["regions"] == {"international": True, "cn_mainland": True}
    assert (price(models["qwen4-max"])["input"], price(models["qwen4-max"])["output"]) == (1.5, 4.5)


def test_qwen_plus_discount_without_end_date_is_not_used():
    plus = parsed("alibaba")["qwen3.7-plus"]
    assert (price(plus)["input"], price(plus)["output"]) == (0.4, 1.6)
    assert plus["max_input_tokens"] == 256_000 and plus["context_tokens"] is None
    assert any("no end date" in note for note in plus["notes"])


# ---------------------------------------------------------------- Moonshot, Z.AI, MiniMax, xAI, Mistral

def test_kimi_prices_from_the_rendered_page():
    models = parsed("moonshot")
    pro = models["kimi-k3.1-pro"]
    assert (price(pro)["input"], price(pro)["output"], price(pro)["cached_input"]) == (2.0, 10.0, 0.2)
    assert pro["context_tokens"] == 1_048_576 and pro["batch"] == {"input": 1.2, "output": 6.0}
    assert models["kimi-k3"]["open_weights"] is True and pro["open_weights"] is None


def test_glm_prices_and_limits_from_cards_or_sentence():
    models = parsed("zhipu")
    assert (price(models["glm-5.2"])["input"], price(models["glm-5.2"])["output"]) == (1.4, 4.4)
    for model_id in ("glm-5.4", "glm-5.3", "glm-5.2"):
        record = models[model_id]
        assert record["verification"] == "verified"
        assert (record["context_tokens"], record["max_output_tokens"]) == (1_000_000, 128_000)
    assert models["glm-5.3"]["reasoning"]["can_disable"] is False


def test_minimax_keeps_usd_and_cny_apart():
    m4 = parsed("minimax")["MiniMax-M4"]
    assert (price(m4)["input"], price(m4)["output"]) == (0.8, 3.1)
    assert (price(m4, currency="CNY")["input"], price(m4, currency="CNY")["output"]) == (5.0, 20.0)
    assert m4["open_weights"] is True and m4["regions"]["cn_mainland"] is True


def test_grok_long_prompt_tier_starts_at_200k():
    grok = parsed("xai")["grok-4.7"]
    assert price(grok, input_tokens=199_999)["input"] == 2.0
    assert price(grok, input_tokens=200_000)["input"] == 4.0
    assert grok["context_tokens"] == 500_000 and grok["batch"] == {"input": 1.6, "output": 4.8}
    assert "grok-4.7-latest" in grok["aliases"]


def test_grok_pages_that_disagree_go_to_review():
    pages, manifest = build.load(SNAPSHOT)
    pages["xai"]["model-grok-4.7"] = pages["xai"]["model-grok-4.7"].replace("| Input | $2.00 |", "| Input | $2.50 |")
    records = {r["model_id"]: r for r in build.parse_vendor("xai", pages["xai"], manifest)}
    assert records["grok-4.7"]["verification"] == "needs_review"
    assert "disagree" in records["grok-4.7"]["notes"][-1]


def test_mistral_conflicting_official_prices_are_not_used():
    models = parsed("mistral")
    large = models["mistral-large-4"]
    assert large["verification"] == "needs_review" and not large["price_schedule"]
    assert "disagree" in " ".join(large["notes"])
    assert models["mistral-medium-3.5"]["verification"] == "needs_review"
    small = models["mistral-small-4"]
    assert (price(small)["input"], price(small)["output"]) == (0.15, 0.6) and small["api_model"] is None


def test_review_list_names_exactly_the_unverifiable_models():
    records, _ = build.parse_snapshot(SNAPSHOT)
    assert {item["model_id"] for item in build.review_list(records)} == {"mistral-large-4", "mistral-medium-3.5"}


def test_committed_catalog_version_matches_its_snapshot():
    import json
    folder = SNAPSHOT.parents[1] / "versions" / SNAPSHOT.name
    saved = json.loads((folder / "catalog.json").read_text(encoding="utf-8"))
    records, _ = build.parse_snapshot(SNAPSHOT)
    assert saved["models"] == json.loads(json.dumps(records)), "re-run: python -m src.catalog.build build " + str(SNAPSHOT)
    assert all(schema.validate(r) == [] for r in saved["models"])
