"""OpenAI: pricing.md (Standard and Batch tables), one model page per model, deprecations.md."""
import re

from src.catalog.parsers.common import (ParseError, day, maybe, money, needs_review, pipe_tables, rows_by, section,
                                        table_with)
from src.catalog.schema import entry, new_record, tier

LONG = ["Short context input", "Short context output", "Short context cached input", "Long context input",
        "Long context output", "Long context cached input"]
SIMPLE = ["Input", "Output", "Cached input"]


def _prices(block):
    """{model id: row} from the two tables of one pricing block (long/short context, and simple)."""
    long_table = table_with(block, "Model", *LONG)
    simple_table = table_with(block, "Model", *SIMPLE)
    rows = {}
    for name, row in {**rows_by(long_table), **rows_by(simple_table)}.items():
        model = re.sub(r"\s*\(<\d+K context length\)$", "", name)
        if model in rows:
            raise ParseError(f"{model} appears twice in one pricing block")
        rows[model] = row
    return rows


def _threshold(page, name_hint):
    found = maybe(r"(?:more than|>)\s*(\d+)K input tokens", page)
    if found:
        return int(found) * 1000
    return int(name_hint) * 1000 if name_hint else None


def _details(page, model_id):
    if f"Model ID: `{model_id}`" not in page:
        raise ParseError(f"the model page no longer names {model_id}")
    details = section(page, "## Model details", "\n## ")
    number = lambda pattern: int(maybe(pattern, details).replace(",", "")) if maybe(pattern, details) else None  # noqa: E731
    tools = section(page, "## Supported tools", "\n## ") if "## Supported tools" in page else ""
    return {
        "context_tokens": number(r"^- ([\d,]+) context window$"),
        "max_input_tokens": number(r"^- Maximum input tokens: ([\d,]+)$"),
        "max_output_tokens": number(r"^- ([\d,]+) max output tokens$"),
        "modalities": {"input": [m.strip() for m in (maybe(r"^- Input modalities: (.+)$", details) or "").split(",") if m.strip()],
                       "output": [m.strip() for m in (maybe(r"^- Output modalities: (.+)$", details) or "").split(",") if m.strip()]},
        "reasoning": {"supported": "Reasoning token support" in details,
                      "can_disable": False if "rejects requests that set reasoning effort to `none`" in page else None},
        "tools": re.findall(r"^- (\w+)$", tools, re.M),
        "snapshot": maybe(r"^- Default snapshot: `([^`]+)`", details),
        "deprecated": bool(re.search(r"^Status: Deprecated", page, re.M)),
    }


def _deprecations(text):
    """{model id or snapshot: (shutdown date, replacement, notice date)} from the upcoming-shutdowns tables."""
    found = {}
    for table in pipe_tables(text):
        if table[0][:2] != ["Shutdown date", "Affected model"]:
            continue
        header = table[0]
        for row in table[1:]:
            values = dict(zip(header, row))
            try:
                when = day(values["Shutdown date"])
            except ParseError:
                continue
            notice = values.get("Notice date")
            for name in re.findall(r"`([^`]+)`", values["Affected model"]):
                found[name] = (when, (re.findall(r"`([^`]+)`", values.get("Recommended replacement", "")) or [None])[0],
                               day(notice) if notice and re.search(r"\d{4}", notice) else None)
    return found


def parse(pages, config, checked_on, urls):
    standard = _prices(section(pages["pricing"], "### Standard pricing data", "### Batch pricing data"))
    batch = _prices(section(pages["pricing"], "### Batch pricing data", "### Flex pricing data"))
    shutdowns = _deprecations(pages["deprecations"])
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "details": urls[f"model-{model_id}"],
                                     "lifecycle": urls["deprecations"]})
        records.append(record)
        page = pages.get(f"model-{model_id}")
        if page is None:
            needs_review(record, "model page missing from the snapshot")
            continue
        try:
            details = _details(page, model_id)
        except ParseError as error:
            needs_review(record, f"model page: {error}")
            continue
        snapshot = details.pop("snapshot")
        if snapshot and snapshot not in record["aliases"]:
            record["aliases"].append(snapshot)
        deprecated = details.pop("deprecated")
        record.update(details)
        row = standard.get(model_id)
        if row is None:
            needs_review(record, "not in the Standard pricing table")
            continue
        try:
            if "Short context input" in row:
                hint = maybe(r"\(<(\d+)K context length\)", row["Model"])
                threshold = _threshold(page, hint)
                if threshold is None:
                    raise ParseError("long-context prices without a stated threshold")
                tiers = [tier(money(row["Short context input"]), money(row["Short context output"]),
                              money(row["Short context cached input"]), up_to=threshold),
                         tier(money(row["Long context input"]), money(row["Long context output"]),
                              money(row["Long context cached input"]))]
                if tiers[1]["input"] is None:
                    tiers = tiers[:1]
                    tiers[0]["up_to_input_tokens"] = None
                    record["notes"].append(f"no long-context price listed; requests over {threshold:,} input tokens are unpriced")
            else:
                tiers = [tier(money(row["Input"]), money(row["Output"]), money(row["Cached input"]))]
            record["price_schedule"] = [entry(tiers)]
            low = batch.get(model_id)
            if low:
                first = "Short context input" if "Short context input" in low else "Input"
                out = "Short context output" if first.startswith("Short") else "Output"
                record["batch"] = {"input": money(low[first]), "output": money(low[out])}
        except ParseError as error:
            needs_review(record, f"pricing: {error}")
            continue
        names = [model_id, *record["aliases"]]
        shutdown = next((shutdowns[name] for name in names if name in shutdowns), None)
        if shutdown:
            record["retirement_date"], record["replacement"], record["deprecation_date"] = shutdown
            record["lifecycle"] = "deprecated"
        elif deprecated:
            record["lifecycle"] = "deprecated"
            record["notes"].append("marked Deprecated on its model page; no shutdown date listed")
    return records
