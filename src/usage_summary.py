"""Usage page numbers (spec 4.3). Billed cost and estimates stay apart; nothing is priced by guesswork."""
import calendar

import pandas as pd

from src.usage_cost import estimated_text_cost

MANUAL_SOURCES = {"Metadata import"}


def trust(row):
    """measured (logs or API), estimated (browser or export), or manual (entered or imported by hand)."""
    if row.get("source") in MANUAL_SOURCES:
        return "manual"
    return "measured" if row.get("token_measurement") == "measured" else "estimated"


def row_estimate(row, registry):
    """An estimated price only when the exact model ID is in today's catalog and the tokens were measured."""
    if pd.notna(row.get("estimated_cost")):
        return float(row["estimated_cost"])
    model = row.get("model_id")
    if not isinstance(model, str) or model not in registry.index:
        return None
    rate = registry.loc[model]
    rate = {"input_usd_per_million": rate.input_usd_per_million, "output_usd_per_million": rate.output_usd_per_million,
            "cached_input_usd_per_million": rate.cached_input_usd_per_million
            if pd.notna(rate.cached_input_usd_per_million) else rate.input_usd_per_million}
    values = {key: (None if pd.isna(row.get(key)) else row.get(key))
              for key in ("input_tokens", "output_tokens", "cached_input_tokens", "cache_creation_tokens")}
    if values["cached_input_tokens"] is None:
        values["cached_input_tokens"] = 0
    return estimated_text_cost({**values, "token_measurement": row.get("token_measurement")}, rate)


def cost_text(row, registry):
    """The bill when there is one, else "≈ estimate" when it can be priced, else a dash."""
    if pd.notna(row.get("actual_cost")):
        return f"${float(row['actual_cost']):.4f}"
    value = row_estimate(row, registry)
    return "—" if value is None else f"≈ ${value:.4f}"


def spend(data, registry):
    actual = estimated = 0.0
    unpriced = 0
    for row in data.to_dict("records"):
        if pd.notna(row.get("actual_cost")):
            actual += float(row["actual_cost"])
            continue
        value = row_estimate(row, registry)
        if value is None:
            unpriced += 1
        else:
            estimated += value
    return {"actual": actual, "estimated": estimated, "total": actual + estimated, "unpriced": unpriced}


def month_pace(spent, now):
    """Spend so far, continued at the same daily rate to the end of the month."""
    days = calendar.monthrange(now.year, now.month)[1]
    elapsed = (now.day - 1) + (now.hour * 3600 + now.minute * 60 + now.second) / 86400
    return spent / max(elapsed, 1 / 24) * days
