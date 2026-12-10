"""P7 ② / O12: web answers rated good / not good keep only the day, site, model, task type and score."""
from datetime import date, timedelta

import pytest

from src import web_ratings


def rating(**change):
    return {"day": date.today().isoformat(), "host": "claude.ai", "model": "claude-sonnet-5-5",
            "category": "code", "good": True, **change}


def test_ratings_add_up_per_site_model_and_task_type(tmp_path):
    path = tmp_path / "d.sqlite"
    web_ratings.save(path, [rating(), rating(good=False), rating(model=None, host="chatgpt.com")])
    rows = web_ratings.summary(path)
    assert rows[0] == {"host": "claude.ai", "model": "claude-sonnet-5-5", "category": "code", "good": 1, "total": 2}
    assert {"host": "chatgpt.com", "model": None, "category": "code", "good": 1, "total": 1} in rows


@pytest.mark.parametrize("bad", [
    rating(text="the question"),                      # nothing beyond the five fields
    rating(host="example.com"), rating(category="poetry"), rating(good=1),
    rating(day=(date.today() + timedelta(days=1)).isoformat()), rating(model="x" * 101)])
def test_anything_else_is_refused_and_nothing_is_saved(tmp_path, bad):
    path = tmp_path / "d.sqlite"
    with pytest.raises(ValueError):
        web_ratings.save(path, [rating(), bad])
    assert web_ratings.summary(path) == []
