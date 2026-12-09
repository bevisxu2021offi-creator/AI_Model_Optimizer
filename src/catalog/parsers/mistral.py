"""Mistral: the docs pricing page and the mistral.ai pricing page, both rendered in a browser (their tables are
filled by JavaScript). The docs table (Standard, USD) is the price list; where the mistral.ai page quotes a price
for the same model, the two must agree, or the model goes to the review list."""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, section
from src.catalog.schema import entry, new_record, tier


def _generalist(text):
    block = section(text, "Generalist models", "OCR Models")
    if not re.search(r"USD \(\$\)", block) or "\nStandard\n" not in block:
        raise ParseError("generalist table no longer shows Standard USD prices first")
    rows = {}
    for line in block.splitlines():
        cells = line.split("\t")
        if len(cells) == 4 and cells[1].startswith("$"):
            rows[cells[0]] = (money(cells[1]), money(cells[3]), money(cells[2]))
    if not rows:
        raise ParseError("no rows in the generalist price table")
    return rows


def _site_quotes(text):
    """{'Mistral Large': (0.5, 1.5)} from sentences like 'Mistral Large costs $0.5 /M tokens in and $1.5 /M tokens out'."""
    return {name: (float(a), float(b)) for name, a, b in
            re.findall(r"(Mistral \w+) costs \$([\d.]+) /M tokens in and \$([\d.]+) /M tokens out", text)}


def parse(pages, config, checked_on, urls):
    rows = _generalist(pages["pricing"])
    quotes = _site_quotes(pages.get("pricing_site", ""))
    records = []
    for model in config["models"]:
        label = model.get("label", model["name"])
        record = new_record(model["id"], config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "price_check": urls.get("pricing_site")})
        record["api_model"] = None
        record["notes"].append("API model name not stated on the pricing page; the catalog key is ours")
        records.append(record)
        if label not in rows:
            needs_review(record, f"{label} has no price in the docs pricing table")
            continue
        inp, out, cached = rows[label]
        site = quotes.get(model.get("site_name"))
        if site and site != (inp, out):
            needs_review(record, f"docs pricing says ${inp:g} / ${out:g}, mistral.ai/pricing says "
                                 f"{model['site_name']} costs ${site[0]:g} / ${site[1]:g}: official pages disagree")
            continue
        record["price_schedule"] = [entry([tier(inp, out, cached)])]
        record["notes"].append("price read from the page as rendered in a browser (the table is filled by JavaScript)")
        record["notes"].append("context window not stated on the pricing page (left empty)")
    return records
