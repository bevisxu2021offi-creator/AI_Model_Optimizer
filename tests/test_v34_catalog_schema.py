"""V3.4 stage 1: the catalog record (spec 2.3), dated price schedules, status from dates, and the robots check."""
from datetime import date, datetime, timezone

import pytest

from src.catalog import fetch, schema


def record(**extra):
    base = {
        "model_id": "m", "provider": "P", "display_name": "M", "aliases": [], "api_model": "m",
        "release_date": None, "deprecation_date": None, "retirement_date": None, "replacement": None,
        "lifecycle": "active", "context_tokens": 1000, "max_input_tokens": None, "max_output_tokens": 100,
        "reasoning": {"supported": True, "can_disable": None}, "modalities": {"input": ["text"], "output": ["text"]},
        "tools": [], "open_weights": None, "regions": None, "consumer_access": [], "benchmarks": [],
        "price_schedule": [{"effective_from": None, "effective_to": None, "currency": "USD", "region": "international",
                            "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 1.0, "output": 2.0,
                                                           "cached_input": 0.1}]}],
        "batch": None, "source_url": "https://example.com/pricing", "sources": {}, "checked_on": "2026-12-08",
        "verification": "verified", "notes": []}
    base.update(extra)
    return base


def test_a_complete_record_validates():
    assert schema.validate(record()) == []


def test_missing_source_or_date_is_an_error():
    problems = schema.validate(record(source_url="", checked_on=None))
    assert any("source_url" in p for p in problems) and any("checked_on" in p for p in problems)


def test_a_promotional_price_needs_an_end_date():
    promo = {"effective_from": None, "effective_to": None, "currency": "USD", "region": "international",
             "kind": "promotional", "tiers": [{"up_to_input_tokens": None, "input": .5, "output": 1}]}
    assert any("promotional" in p for p in schema.validate(record(price_schedule=[promo])))


def test_promotional_price_switches_to_the_standard_price_after_it_ends():
    schedule = [
        {"effective_from": None, "effective_to": "2026-12-31", "currency": "USD", "region": "international",
         "kind": "promotional", "tiers": [{"up_to_input_tokens": None, "input": 0.75, "output": 3.75}]},
        {"effective_from": "2027-01-01", "effective_to": None, "currency": "USD", "region": "international",
         "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 1.5, "output": 7.5}]}]
    model = record(price_schedule=schedule)
    assert schema.price_at(model, date(2026, 12, 31))["input"] == 0.75
    assert schema.price_at(model, date(2027, 1, 1))["input"] == 1.5


def test_input_length_tiers_pick_the_tier_for_the_whole_request():
    tiers = [{"up_to_input_tokens": 100_000, "input": .1, "output": .5},
             {"up_to_input_tokens": None, "input": .5, "output": 2.5}]
    model = record(price_schedule=[{"effective_from": None, "effective_to": None, "currency": "USD",
                                    "region": "international", "kind": "standard", "tiers": tiers}])
    assert schema.price_at(model, date(2026, 12, 8), input_tokens=100_000)["input"] == .1
    assert schema.price_at(model, date(2026, 12, 8), input_tokens=100_001)["input"] == .5


def test_peak_price_is_the_default_and_off_peak_is_used_outside_peak_hours():
    tier = {"up_to_input_tokens": None, "input": .3, "output": 1.2,
            "off_peak": {"input": .15, "output": .6},
            "peak_hours_utc": {"weekdays": [0, 1, 2, 3, 4], "hours": [[1, 4], [6, 10]]}}
    model = record(price_schedule=[{"effective_from": None, "effective_to": None, "currency": "USD",
                                    "region": "international", "kind": "standard", "tiers": [tier]}])
    assert schema.price_at(model, date(2026, 12, 8))["input"] == .3  # no time given: the higher (peak) price
    monday_peak = datetime(2026, 12, 7, 7, 0, tzinfo=timezone.utc)
    saturday = datetime(2026, 12, 12, 7, 0, tzinfo=timezone.utc)
    assert schema.price_at(model, monday_peak)["input"] == .3
    assert schema.price_at(model, saturday)["input"] == .15


def test_other_currencies_are_kept_apart():
    schedule = [
        {"effective_from": None, "effective_to": None, "currency": "USD", "region": "international",
         "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 1, "output": 2}]},
        {"effective_from": None, "effective_to": None, "currency": "CNY", "region": "cn",
         "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 4, "output": 8}]}]
    model = record(price_schedule=schedule)
    assert schema.price_at(model, date(2026, 12, 8))["input"] == 1
    assert schema.price_at(model, date(2026, 12, 8), currency="CNY")["input"] == 4


@pytest.mark.parametrize("lifecycle,retire,on,expected", [
    ("active", None, "2026-12-08", "current"),
    ("legacy", None, "2026-12-08", "legacy"),
    ("deprecated", "2026-12-11", "2026-12-08", "deprecating"),
    ("deprecated", "2026-12-11", "2026-12-11", "retired"),
    ("active", "2027-01-22", "2027-02-01", "retired"),
    ("retired", None, "2026-12-08", "retired"),
])
def test_status_follows_the_dates(lifecycle, retire, on, expected):
    model = record(lifecycle=lifecycle, retirement_date=retire)
    assert schema.status(model, date.fromisoformat(on)) == expected


def test_retired_and_unverified_models_are_not_recommendable():
    on = date(2026, 12, 8)
    assert schema.recommendable(record(), on)
    assert not schema.recommendable(record(lifecycle="retired"), on)
    assert not schema.recommendable(record(verification="needs_review"), on)


def test_robots_disallow_stops_the_fetch():
    rules = "User-agent: *\nDisallow: /private/\n"
    assert fetch.allowed("https://a.example/docs/pricing.md", rules, "bot")
    assert not fetch.allowed("https://a.example/private/x", rules, "bot")


def test_fetch_refuses_a_disallowed_page_without_downloading(monkeypatch):
    calls = []
    monkeypatch.setattr(fetch, "robots_text", lambda url, agent: "User-agent: *\nDisallow: /\n")
    monkeypatch.setattr(fetch, "_http_get", lambda url, agent: calls.append(url) or ("x", "text/plain"))
    with pytest.raises(fetch.Disallowed):
        fetch.get("https://a.example/page", "bot")
    assert calls == []


def test_international_prices_come_first_and_a_region_can_be_asked_for():
    schedule = [
        {"effective_from": None, "effective_to": None, "currency": "USD", "region": "cn",
         "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 1.65, "output": 4.95}]},
        {"effective_from": None, "effective_to": None, "currency": "USD", "region": "international",
         "kind": "standard", "tiers": [{"up_to_input_tokens": None, "input": 2, "output": 6}]}]
    model = record(price_schedule=schedule)
    assert schema.price_at(model, date(2026, 12, 8))["input"] == 2
    assert schema.price_at(model, date(2026, 12, 8), region="cn")["input"] == 1.65
