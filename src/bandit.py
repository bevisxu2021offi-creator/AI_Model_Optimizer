"""Spec 6.4: learn from ratings with Beta posteriors and Thompson sampling, under an exploration cap.

For each (task type, model) the estimate from src/catalog_estimates.py (price prior updated by ratings with a
30-day half-life, worth PRIOR_WEIGHT + weighted ratings observations) is read as a Beta posterior with mean
q and strength n: Beta(q·n, (1−q)·n). Thompson sampling draws one quality per model and ranks the draws with
the usual score. The draw is only used when
  * no exploration happened in the last EXPLORE_EVERY − 1 recommendations (at most 1 in EXPLORE_EVERY), and
  * the explored model costs at most EXPLORE_COST times the greedy choice.
Otherwise the greedy choice stands. The card says "this time it is trying a new model".
The simulation in experiments/v3_3/simulate.py compares this with no learning and the half-life average.
"""
import numpy as np

EXPLORE_EVERY = 5
EXPLORE_COST = 3.0


def thompson_pick(estimate, strength, cost, greedy, since_explore, rng, score, every=EXPLORE_EVERY):
    """(index, explored). since_explore: recommendations since the last exploration; every=1 means no cap."""
    if since_explore < every - 1:
        return greedy, False
    estimate = np.clip(np.asarray(estimate, dtype=float), 1e-3, 1 - 1e-3)
    strength = np.asarray(strength, dtype=float)
    draw = rng.beta(estimate * strength, (1 - estimate) * strength)
    ranked = np.argsort(-score(draw))
    cost = np.asarray(cost, dtype=float)
    candidate = int(ranked[0])
    if candidate == greedy or cost[candidate] > EXPLORE_COST * cost[greedy]:
        return greedy, False
    return candidate, True
