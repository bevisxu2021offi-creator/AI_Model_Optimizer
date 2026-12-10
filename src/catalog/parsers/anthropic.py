"""Anthropic: pricing.md (model, Haiku 5.5 prompt-length tiers, batch), models overview (limits, thinking),
model-deprecations.md (state and retirement dates), and the Haiku 4.5 page (its Legacy label)."""
import re

from src.catalog.parsers.common import ParseError, day, money, needs_review, pipe_tables, table_with, tokens
from src.catalog.schema import entry, new_record, tier


def _name(cell):
    """'[Claude Opus 5.5](https://...)' or 'Claude Opus 4.1 ([retired, ...](...))' → 'Claude Opus 5.5'."""
    text = re.sub(r"\[([^\]]+)\]\([^)]+\)", r"\1", cell)
    return re.sub(r"\s*\(.*\)$", "", text).strip()


def _pricing(text):
    table = table_with(text, "Model", "Base input tokens", "Cache hits and refreshes", "Output tokens")
    plain, tiered = {}, {}
    for row in table[1:]:
        values = dict(zip(table[0], row))
        cell = re.sub(r"<sup>.*?</sup>", "", values["Model"])
        limit = re.search(r"\(for prompts (up to|over) ([\d,]+) tokens\)", cell)
        prices = (money(values["Base input tokens"]), money(values["Output tokens"]),
                  money(re.sub(r"<sup>.*?</sup>", "", values["Cache hits and refreshes"])),
                  money(values["5m cache writes"]))
        name = _name(cell)
        if limit:
            tiered.setdefault(name, {})[limit[1]] = (int(limit[2].replace(",", "")), prices)
        else:
            plain[name] = prices
    batch = {}
    for row in table_with(text, "Model", "Batch input", "Batch output")[1:]:
        batch[_name(row[0])] = {"input": money(row[1]), "output": money(row[2])}
    return plain, tiered, batch


def _limits(text):
    table = table_with(text, "Model", "Capabilities: Context window", "Capabilities: Max output")
    return {_name(row[0]): (tokens(row[1]), tokens(row[2])) for row in table[1:]}


def _thinking(text):
    """{api id: thinking cell} from the Latest models table (feature rows, one column per model)."""
    table = next((t for t in pipe_tables(text) if t[0][0] == "Feature"), None)
    if table is None:
        raise ParseError("the Latest models table is missing")
    rows = {row[0]: row[1:] for row in table[1:]}
    ids = [re.sub(r"`", "", cell) for cell in rows.get("Claude API ID", [])]
    thinking = next((cells for name, cells in rows.items() if name.startswith("[Thinking]")), None)
    if not ids or thinking is None:
        raise ParseError("Latest models table lost its Claude API ID or Thinking row")
    return dict(zip(ids, thinking))


def _lifecycle(text):
    table = table_with(text, "API model name", "Current state", "Deprecated", "Tentative retirement date")
    return {row[0]: dict(zip(table[0], row)) for row in table[1:]}


def _legacy_labels(records, pages, config, urls):
    """A model whose own page labels it Legacy (still active, no longer updated): sources.json names that page."""
    labelled = {model["id"]: model["legacy_label_page"] for model in config["models"] if "legacy_label_page" in model}
    for record in records:
        page_key = labelled.get(record["model_id"])
        if page_key:
            page = pages.get(page_key, "")
            if "**Legacy.**" not in page:
                raise ParseError(f"the {page_key} page no longer carries its Legacy label")
            released = re.search(r"Released ([A-Z][a-z]+ \d+, \d{4})", page)
            record["release_date"] = day(released[1]) if released else None
            if record["lifecycle"] == "active":
                record["lifecycle"] = "legacy"
            record["sources"]["lifecycle_label"] = urls[page_key]


def parse(pages, config, checked_on, urls):
    plain, tiered, batch = _pricing(pages["pricing"])
    limits = _limits(pages["models"])
    thinking = _thinking(pages["models"])
    states = _lifecycle(pages["deprecations"])
    records = []
    for model in config["models"]:
        model_id, name = model["id"], model["name"]
        record = new_record(model_id, config["provider"], name, urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "details": urls["models"], "lifecycle": urls["deprecations"]})
        records.append(record)
        if name in tiered:
            parts = tiered[name]
            if set(parts) != {"up to", "over"} or parts["up to"][0] != parts["over"][0]:
                needs_review(record, "prompt-length tiers are not a matching 'up to' / 'over' pair")
                continue
            limit = parts["up to"][0]
            low, high = parts["up to"][1], parts["over"][1]
            record["price_schedule"] = [entry([tier(low[0], low[1], low[2], up_to=limit, cache_write=low[3]),
                                               tier(high[0], high[1], high[2], cache_write=high[3])])]
        elif name in plain:
            values = plain[name]
            record["price_schedule"] = [entry([tier(values[0], values[1], values[2], cache_write=values[3])])]
        else:
            needs_review(record, "not in the model pricing table")
            continue
        record["batch"] = batch.get(name)
        if name not in limits:
            needs_review(record, "not in the All models table (context window, max output)")
            continue
        record["context_tokens"], record["max_output_tokens"] = limits[name]
        cell = thinking.get(model_id)
        if cell is not None:  # "All current models support text and image input, text output" (Latest models only)
            record["modalities"] = {"input": ["text", "image"], "output": ["text"]}
        record["reasoning"] = {"supported": True, "can_disable": False if cell and "always on" in cell else None}
        state = states.get(model_id)
        if state is None:
            needs_review(record, "not in the deprecations table")
            continue
        current = state["Current state"]
        if current == "Retired":
            record["lifecycle"] = "retired"
        elif current == "Deprecated":
            record["lifecycle"] = "deprecated"
            record["deprecation_date"] = day(state["Deprecated"])
            when = state["Tentative retirement date"]
            record["retirement_date"] = day(when) if re.match(r"^[A-Z][a-z]+ \d", when) else None
        elif current == "Active":
            when = state["Tentative retirement date"]
            if when.startswith("Not sooner than"):
                record["notes"].append(f"retirement {when[0].lower()}{when[1:]}")
        else:
            raise ParseError(f"unknown state {current!r} for {model_id}")
    _legacy_labels(records, pages, config, urls)
    return records
