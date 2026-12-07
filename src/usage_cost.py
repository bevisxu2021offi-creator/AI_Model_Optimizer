"""Indicative text-token costs for explicitly imported API usage."""

import math


def estimated_text_cost(row, rate):
    """OpenAI-compatible counts include cache reads in input and reasoning in output."""
    if row.get("token_measurement") != "measured":
        return None
    values = [row.get(key) for key in ("input_tokens", "output_tokens", "cached_input_tokens")]
    if any(value is None or not math.isfinite(value) or value < 0 for value in values):
        return None
    inputs, outputs, cached = values
    if cached > inputs or row.get("cache_creation_tokens") not in (None, 0):
        return None
    return ((inputs - cached) * rate["input_usd_per_million"]
            + cached * rate["cached_input_usd_per_million"]
            + outputs * rate["output_usd_per_million"]) / 1_000_000
