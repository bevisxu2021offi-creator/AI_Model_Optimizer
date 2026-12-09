"""Quality estimates for today's catalog models, so every recommendation names a model you can use now.

There are no outcome scores for current models until you rate them or enter reviewed public results.
The starting estimate (the prior) is therefore built from one measured regularity and one assumption:

* Measured: in the bundled RouterBench results (11 models from 2023–24, five task types), models with a
  higher price for the same prompts scored higher. For each task type we fit
  quality = a + b · log10(cost per task) and keep the slope b and the residual standard deviation s.
* Assumed, not verified: the same slope holds among today's models. A model's prior is the task type's
  mean quality, shifted by b times how far its price sits from the middle of today's catalog (in log10).
  The absolute level is not comparable with 2023–24; only the ordering and differences are used.

How far off can the prior be? Split conformal (src/ml/conformal.py, the same margin() the cost reserve uses):
leave each reference model out of its task type's fit, predict it the way the app predicts a catalog model, and
keep the absolute error. The ⌈(n+1)(1−α)⌉-th smallest of those 55 errors is the prior's margin: if today's
models are exchangeable with the reference models (assumed, not verified), a model's true mean quality lies
within ± margin of its prior with probability ≥ 1 − α.

Ratings and reviewed public results then update the prior as if the prior were PRIOR_WEIGHT observations,
and the width shrinks to margin · sqrt(PRIOR_WEIGHT / (PRIOR_WEIGHT + n)); that shrinking is a Bayesian
heuristic without a coverage guarantee. The width sets the confidence level; a model known only from the
prior is always "low", whatever its width.
"""
from functools import lru_cache
import math

import numpy as np
import pandas as pd

from src.config import CONFORMAL_ALPHA, TRAINING_STATS_PATH
from src.ml.conformal import margin

PRIOR_WEIGHT = 5
HIGH_WIDTH = 0.10
MEDIUM_WIDTH = 0.20


@lru_cache(maxsize=1)
def price_fit():
    """{category: (mean quality, slope per log10 price, residual sd, correlation, models)} from RouterBench."""
    stats = pd.read_csv(TRAINING_STATS_PATH)
    fits = {}
    for category, rows in stats.groupby("task_category"):
        x, y = np.log10(rows.cost.to_numpy(float)), rows.quality.to_numpy(float)
        slope, intercept = np.polyfit(x, y, 1)
        residual = y - (intercept + slope * x)
        fits[category] = (float(y.mean()), float(slope), float(residual.std(ddof=2)),
                          float(np.corrcoef(x, y)[0, 1]), len(rows))
    return fits


@lru_cache(maxsize=1)
def prior_residuals():
    """|true − prior| for each reference model, predicted from the other models of its task type."""
    stats = pd.read_csv(TRAINING_STATS_PATH)
    errors = []
    for _, rows in stats.groupby("task_category"):
        x, y = np.log10(rows.cost.to_numpy(float)), rows.quality.to_numpy(float)
        for left_out in range(len(rows)):
            keep = np.arange(len(rows)) != left_out
            slope, _ = np.polyfit(x[keep], y[keep], 1)
            prior = y[keep].mean() + slope * (x[left_out] - x[keep].mean())
            errors.append(abs(y[left_out] - prior))
    return pd.Series(errors, dtype=float)


@lru_cache(maxsize=8)
def prior_margin(alpha=CONFORMAL_ALPHA):
    residuals = prior_residuals()
    return float(margin(pd.DataFrame({"r": 0.0 * residuals}), pd.DataFrame({"r": residuals}), alpha)["r"])


def price_prior(category, cost, catalog_costs, alpha=CONFORMAL_ALPHA):
    """(prior quality, conformal margin) for a model costing cost per task, among today's catalog_costs."""
    mean, slope, _, _, _ = price_fit()[category]
    centre = float(np.mean(np.log10(catalog_costs)))
    return float(np.clip(mean + slope * (math.log10(cost) - centre), 0, 1)), prior_margin(alpha)


def confidence(half_width):
    return "high" if half_width <= HIGH_WIDTH else "medium" if half_width <= MEDIUM_WIDTH else "low"


def combine(prior, width, observations=0.0, total=0.0):
    """Posterior mean and interval half-width after observations (weighted count) with weighted sum total."""
    mean = (PRIOR_WEIGHT * prior + total) / (PRIOR_WEIGHT + observations)
    return float(mean), float(width * math.sqrt(PRIOR_WEIGHT / (PRIOR_WEIGHT + observations)))
