"""Fit an output-token model only from chronologically split measured local records."""
import math

import numpy as np
import pandas as pd
from sklearn.linear_model import Ridge


def learn_output(history, query_length):
    rows = history.dropna(subset=["task_id", "prompt_length", "output_tokens", "timestamp"]).copy()
    rows["time"] = pd.to_datetime(rows.timestamp, format="mixed", errors="coerce", utc=True)
    rows = (rows.dropna(subset=["time"]).sort_values("time").drop_duplicates("task_id")
            .loc[lambda frame: (frame.prompt_length >= 0) & (frame.output_tokens >= 0)])
    if len(rows) < 30:
        return None
    split = len(rows) * 4 // 5
    training, validation = rows.iloc[:split], rows.iloc[split:]
    boundary = validation.time.iloc[0]
    training = training[training.time < boundary]
    if len(training) < 20:
        return None
    train_x = np.log1p(training.prompt_length.to_numpy()).reshape(-1, 1)
    val_x = np.log1p(validation.prompt_length.to_numpy()).reshape(-1, 1)
    reg = Ridge(alpha=1).fit(train_x, np.log1p(training.output_tokens))
    predicted = np.maximum(0, np.expm1(reg.predict(val_x)))
    mae = float(np.abs(predicted - validation.output_tokens).mean())
    baseline = float(np.abs(training.output_tokens.median() - validation.output_tokens).mean())
    if mae >= baseline:
        return None
    point = float(np.expm1(reg.predict([[math.log1p(query_length)]])[0]))
    return max(1, round(point)), len(training), len(validation), mae, baseline
