"""Split conformal margins: one function for cost upper bounds and quality lower bounds.

For each model column, residuals on a calibration set give the margin
    upper (cost):    residual = actual − predicted,  bound = predicted + margin
    lower (quality): residual = predicted − actual,  bound = predicted − margin
where margin is the ⌈(n+1)(1−α)⌉-th smallest residual (clipped at 0). If calibration and new pairs are
exchangeable, each new (task, model) pair lands inside its bound with probability ≥ 1 − α. With too few
calibration points for that rank the margin is infinite.
"""
import math
from pathlib import Path

import numpy as np
import pandas as pd


def margin(predicted, actual, alpha=0.1, side="upper"):
    if not 0 < alpha < 1:
        raise ValueError("alpha must be between 0 and 1.")
    if side not in {"upper", "lower"}:
        raise ValueError("side must be 'upper' or 'lower'.")
    predicted, actual = pd.DataFrame(predicted), pd.DataFrame(actual)
    residual = actual - predicted if side == "upper" else predicted - actual
    margins = {}
    for column in residual.columns:
        values = np.sort(residual[column].dropna().to_numpy(dtype=float))
        rank = math.ceil((len(values) + 1) * (1 - alpha))
        margins[column] = float(max(0.0, values[rank - 1])) if 1 <= rank <= len(values) else math.inf
    return pd.Series(margins, dtype=float)


def bounds(calibration_predicted, calibration_actual, predicted, alpha=0.1, side="upper"):
    """Cost upper bounds (side='upper') or quality lower bounds (side='lower') for new predictions."""
    margins = margin(calibration_predicted, calibration_actual, alpha, side)
    predicted = pd.DataFrame(predicted)
    shift = margins.reindex(predicted.columns)
    return predicted + shift if side == "upper" else predicted - shift


CALIBRATION = Path(__file__).resolve().parents[2] / "models/trained/conformal_v3_3.npz"
_PREFIX = {"Text ridge": "ridge", "Embedding kNN": "knn"}


def app_margins(predictor="Text ridge", alpha=0.1, path=CALIBRATION):
    """(cost margin, quality margin) per benchmark model from the stored calibration residuals.

    The file holds actual − predicted cost and predicted − actual quality on V3's calibration half, written
    by experiments/v3_3/build_knn_snapshot.py; any α can be applied without re-running the experiment.
    """
    prefix = _PREFIX[predictor]
    with np.load(path, allow_pickle=False) as values:
        models = values["models"].tolist()
        cost = pd.DataFrame(values[f"{prefix}_cost"], columns=models)
        quality = pd.DataFrame(values[f"{prefix}_quality"], columns=models)
    zeros = pd.DataFrame(0.0, index=cost.index, columns=models)
    return margin(zeros, cost, alpha, "upper"), margin(quality, zeros, alpha, "lower").clip(upper=1)
