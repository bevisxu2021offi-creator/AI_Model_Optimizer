"""Z.AI (Zhipu GLM): pricing.md (USD pipe tables) and one model page per model (cards for limits and modalities)."""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, pipe_tables, tokens
from src.catalog.schema import entry, new_record, tier

HEADER = ["Model", "Input", "Cached Input", "Cached Input Storage", "Output"]


def _prices(text):
    rows = {}
    for table in pipe_tables(text):
        if table[0] == HEADER:
            for row in table[1:]:
                rows[row[0]] = dict(zip(HEADER, row))
    if not rows:
        raise ParseError("no model price table with the expected columns")
    return rows


def _card(page, title):
    """The value under '> [card] <title…>'; titles are matched by prefix (one page spells 'Output Modalitie')."""
    match = re.search(rf"^> \[card\] {re.escape(title)}\w*\n>\n> (.+)$", page, re.M)
    if not match:
        raise ParseError(f"card {title!r} missing")
    return match[1].strip()


SENTENCE = re.compile(r"supports (text-only) inputs, with a (\d+[KM])-token context window and a maximum output "
                      r"length of (\d+[KM]) tokens")


def _limits(page):
    """(context, max output, input modalities, output modalities) from the cards, or from the one sentence
    pages without cards use."""
    if "[card]" in page:
        return (tokens(_card(page, "Context Length")), tokens(_card(page, "Maximum Output Tokens")),
                [m.strip().lower() for m in _card(page, "Input Modalit").split("/")],
                [m.strip().lower() for m in _card(page, "Output Modalit").split("/")])
    match = SENTENCE.search(page)
    if not match:
        raise ParseError("neither limit cards nor the limits sentence found")
    return tokens(match[2]), tokens(match[3]), ["text"], ["text"]


def parse(pages, config, checked_on, urls):
    prices = _prices(pages["pricing"])
    records = []
    for model in config["models"]:
        model_id, label = model["id"], model.get("label", model["name"])
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "details": urls[f"model-{model_id}"]})
        records.append(record)
        row = prices.get(label)
        if row is None:
            needs_review(record, f"{label} is not in the price tables")
            continue
        try:
            record["price_schedule"] = [entry([tier(money(row["Input"]), money(row["Output"]), money(row["Cached Input"]))])]
            page = pages[f"model-{model_id}"]
            if f"# {label}" not in page:
                raise ParseError("model page title changed")
            context, output, inputs, outputs = _limits(page)
            record.update(context_tokens=context, max_output_tokens=output,
                          modalities={"input": inputs, "output": outputs})
        except (KeyError, ParseError) as error:
            needs_review(record, f"{type(error).__name__}: {error}")
            continue
        if "Thinking Mode" in page or "operates with reasoning enabled" in page:
            only = "`thinking.type` only supports `enabled`" in page or "Disabling reasoning is no longer supported" in page
            record["reasoning"] = {"supported": True, "can_disable": False if only else None}
        if "Limited-time Free" in row["Cached Input Storage"]:
            record["notes"].append("cached-input storage is free for a limited time (no end date given)")
    return records
