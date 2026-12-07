import pandas as pd

from src.browser_pairing import clear_pairing, pairing
from src.quick_recommend import recommendation
from src.usage_report import html_report, metrics, window


def test_quick_optimizer_obeys_positive_and_zero_budget(tmp_path):
    db = tmp_path / "fresh.sqlite"
    good = recommendation(db, "Explain conditional probability with an example.")
    assert good["recommendation"]["historical"]
    assert good["recommendation"]["destination"] is None
    strict = recommendation(db, "Explain conditional probability with an example.", budget=0, floor=1)
    assert strict["recommendation"] is None
    private = recommendation(db,"Help me solve a probability problem.",source="Current models")
    assert private["recommendation"] is None


def test_report_separates_unknown_and_inferred_values():
    rows = pd.DataFrame([dict(timestamp="2026-12-07T23:00Z", model_id="<hidden>", total_tokens=5,
                              token_measurement="estimated", actual_cost=None, estimated_cost=.01)])
    today = window(rows, "Today", now="2026-12-07T20:00:00-08:00")
    assert len(today) == 1 and metrics(today)["Estimated tokens"] == 5
    html = html_report(today, "Today")
    assert "&lt;hidden&gt;" in html and "Unavailable" in html
    assert window(rows.iloc[0:0], "Today").empty


def test_pairing_reuses_token_and_rotates_when_changed(tmp_path):
    db = tmp_path / "private.sqlite"
    assert pairing(db) is None
    previous = pairing(db, "a"*32)
    assert pairing(db, "a"*32) == previous
    assert pairing(db, "b"*32)[1] != previous[1]
    clear_pairing(db)
    assert pairing(db) is None
