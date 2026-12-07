import pandas as pd


def category_statistics(training: pd.DataFrame) -> pd.DataFrame:
    stats = training.groupby(["task_category", "model_id"]).agg(
        quality=("quality_score", "mean"),
        spread=("quality_score", "std"),
        samples=("quality_score", "count"),
        cost=("cost", "mean"),
    )
    stats["margin"] = 1.96 * stats["spread"] / stats["samples"].pow(0.5)
    stats["lower"] = (stats["quality"] - stats["margin"]).clip(lower=0).fillna(0)
    return stats.drop(columns=["spread"])


def matrices(categories: pd.Series, stats: pd.DataFrame):
    result = []
    for field in ("quality", "lower", "cost"):
        values = stats[field].unstack("model_id").reindex(categories.to_numpy())
        values.index = categories.index
        result.append(values)
    return tuple(result)

