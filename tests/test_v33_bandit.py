"""Spec 6.4: Beta posteriors, Thompson sampling with an exploration cap, and the card saying so."""
import numpy as np


def score(q):
    return q


def test_no_exploration_when_the_cap_is_used_up():
    from src.bandit import EXPLORE_EVERY, thompson_pick
    rng = np.random.default_rng(0)
    estimate, strength, cost = np.array([0.6, 0.55]), np.array([5.0, 5.0]), np.array([1.0, 1.0])
    for _ in range(50):
        assert thompson_pick(estimate, strength, cost, 0, EXPLORE_EVERY - 2, rng, score) == (0, False)


def test_explores_sometimes_when_allowed_and_never_too_expensive():
    from src.bandit import EXPLORE_COST, EXPLORE_EVERY, thompson_pick
    rng = np.random.default_rng(1)
    estimate, strength = np.array([0.6, 0.55, 0.58]), np.array([5.0, 5.0, 5.0])
    cost = np.array([1.0, 2.0, EXPLORE_COST * 1.5])
    picks = [thompson_pick(estimate, strength, cost, 0, EXPLORE_EVERY, rng, score) for _ in range(300)]
    assert any(explored for _, explored in picks)
    assert all(pick != 2 for pick, _ in picks), "model 2 costs more than the cap allows"
    assert all(explored == (pick != 0) for pick, explored in picks)


def test_well_known_models_are_rarely_explored():
    from src.bandit import EXPLORE_EVERY, thompson_pick
    rng = np.random.default_rng(2)
    estimate, cost = np.array([0.8, 0.5]), np.array([1.0, 1.0])
    picks = [thompson_pick(estimate, np.array([500.0, 500.0]), cost, 0, EXPLORE_EVERY, rng, score)[1] for _ in range(200)]
    assert sum(picks) == 0


def test_recommendation_marks_an_exploration_and_respects_the_cap(tmp_path, monkeypatch):
    from src import bandit, quick_recommend
    task = "Write an email to my professor asking for an extension"
    db = tmp_path / "explore.sqlite"
    greedy = quick_recommend.recommendation(tmp_path / "plain.sqlite", task, floor=0.0)["recommendation"]
    # Force the sampler to prefer a different, affordable model.
    def forced(estimate, strength, cost, greedy_index, since, rng, score_fn):
        others = [i for i in range(len(cost)) if i != greedy_index and cost[i] <= bandit.EXPLORE_COST * cost[greedy_index]]
        if since >= bandit.EXPLORE_EVERY - 1 and others:
            return others[0], True
        return greedy_index, False
    monkeypatch.setattr(bandit, "thompson_pick", forced)
    assert quick_recommend.recommendation(db, task, floor=0.0)["exploring"] is False, "off by default"
    from src.plan import save_plan
    save_plan(db, explore=True)
    opening = [quick_recommend.recommendation(db, task, floor=0.0)["exploring"] for _ in range(bandit.EXPLORE_EVERY - 1)]
    assert opening == [False] * (bandit.EXPLORE_EVERY - 1), "never on the first recommendations"
    first = quick_recommend.recommendation(db, task, floor=0.0)
    assert first["exploring"] is True and first["recommendation"]["model"] != greedy["model"]
    assert first["recommendation"]["cost"] <= bandit.EXPLORE_COST * greedy["cost"] + 1e-12
    following = [quick_recommend.recommendation(db, task, floor=0.0)["exploring"] for _ in range(bandit.EXPLORE_EVERY - 1)]
    assert following == [False] * (bandit.EXPLORE_EVERY - 1)
    assert quick_recommend.recommendation(db, task, floor=0.0)["exploring"] is True


def test_explicit_choices_and_priorities_never_explore(tmp_path, monkeypatch):
    from src import bandit, quick_recommend
    monkeypatch.setattr(bandit, "thompson_pick", lambda *a: (1 - a[3] if len(a[2]) > 1 else a[3], True))
    task = "Write an email to my professor asking for an extension"
    from src.plan import save_plan
    for path in ("p.sqlite", "c.sqlite"):
        save_plan(tmp_path / path, explore=True)
    for priority in ("Best Quality", "Lowest Cost"):
        assert quick_recommend.recommendation(tmp_path / "p.sqlite", task, priority=priority)["exploring"] is False
    result = quick_recommend.recommendation(tmp_path / "c.sqlite", task, floor=0.0)
    chosen = result["alternatives"][0]["model"]
    again = quick_recommend.recommendation(tmp_path / "c.sqlite", task, floor=0.0, choose=chosen)
    assert again["exploring"] is False and again["recommendation"]["model"] == chosen


def test_card_says_this_time_it_is_trying_a_new_model():
    from src.i18n import STRINGS
    assert "这次在尝试新模型" in STRINGS["result.exploring"]["zh"]
