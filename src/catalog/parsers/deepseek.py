"""DeepSeek: quick_start/pricing.md, one table with a column per model and peak / off-peak price rows."""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, one, pipe_tables, tokens
from src.catalog.schema import entry, new_record, tier

PRICES = {"input": "1M INPUT TOKENS / (CACHE MISS)", "output": "1M OUTPUT TOKENS",
          "cached_input": "1M INPUT TOKENS / (CACHE HIT)"}
DAYS = {"Monday": 0, "Tuesday": 1, "Wednesday": 2, "Thursday": 3, "Friday": 4, "Saturday": 5, "Sunday": 6}


def _table(text):
    tables = [t for t in pipe_tables(text) if t[0][:3] == ["MODEL", "MODEL", "MODEL"]]
    if len(tables) != 1:
        raise ParseError("the Model Details table changed")
    table = tables[0]
    columns = [re.sub(r"\(\d\)$", "", name) for name in table[0][3:]]
    return columns, table[1:]


def _peak_hours(text):
    note = one(r"^\(2\) (.+)$", text)
    spans = re.findall(r"(\d\d):00 - (\d\d):00", note)
    days = re.search(r"UTC, (\w+) through (\w+)", note)
    if not spans or not days or "Off-peak rates are half of the peak rates" not in note:
        raise ParseError("peak-hours note changed")
    return ({"weekdays": list(range(DAYS[days[1]], DAYS[days[2]] + 1)), "hours": [[int(a), int(b)] for a, b in spans]},
            "excluding Chinese public holidays" in note)


def parse(pages, config, checked_on, urls):
    text = pages["pricing"]
    columns, rows = _table(text)
    hours, holidays = _peak_hours(text)
    legacy = re.search(r"^\(1\) Use `([^`]+)` as the model name\. The legacy names (.+?) are still accepted", text, re.M)
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])), sources={"price": urls["pricing"]})
        records.append(record)
        if model_id not in columns:
            needs_review(record, "not a column of the Model Details table")
            continue
        index = 3 + columns.index(model_id)
        cell = lambda *labels: next(row[index] for row in rows if row[1:3] == list(labels) or row[0] == labels[0])  # noqa: E731
        try:
            peak = {key: money(next(r[index] for r in rows if r[1] == label and r[2] == "PEAK")) for key, label in PRICES.items()}
            off = {key: money(next(r[index] for r in rows if r[1] == label and r[2] == "OFF-PEAK")) for key, label in PRICES.items()}
            record["price_schedule"] = [entry([tier(peak["input"], peak["output"], peak["cached_input"],
                                                    off_peak=off, peak_hours_utc=hours)])]
            record["context_tokens"] = tokens(cell("CONTEXT LENGTH"))
            record["max_output_tokens"] = tokens(cell("MAX OUTPUT").removeprefix("MAXIMUM: "))
            thinking = cell("THINKING MODE")
            vision = next(r[index] for r in rows if r[0] == "FEATURES" and r[1].startswith("[Vision]"))
            version = cell("MODEL VERSION")
        except (StopIteration, ParseError) as error:
            needs_review(record, f"Model Details table: {error or 'row missing'}")
            continue
        record["reasoning"] = {"supported": "thinking" in thinking,
                               "can_disable": True if "non-thinking and thinking" in thinking else None}
        record["modalities"] = {"input": ["text"] + (["image"] if vision == "✓" else []), "output": ["text"]}
        record["tools"] = ["function_calling"] if any(r[1].startswith("[Tool Calls]") and r[index] == "✓" for r in rows) else []
        record["notes"].append(f"serves snapshot {version}")
        if holidays:
            record["notes"].append("off-peak also all day on Chinese public holidays (not modelled: peak price is used)")
        if legacy and legacy[1] == model_id:
            for name in re.findall(r"`([^`]+)`", legacy[2]):
                if name not in record["aliases"]:
                    record["aliases"].append(name)
    return records
