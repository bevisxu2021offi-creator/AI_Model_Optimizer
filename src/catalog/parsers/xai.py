"""xAI: the models overview (Text API pricing table) and one model page per model. The two official pages must
agree on every price; if they do not, the model goes to the review list."""
import re

from src.catalog.parsers.common import ParseError, maybe, money, needs_review, pipe_tables, table_with
from src.catalog.schema import entry, new_record, tier

KEYS = {"Input": "input", "Cached input": "cached_input", "Output": "output"}


def _overview(text):
    """{model: {limit: (input, cached, output)}} where limit is the token threshold for the ≥ row (or None)."""
    table = table_with(text, "Model", "Context", "Input / 1M tokens", "Cached input / 1M tokens", "Output / 1M tokens")
    found = {}
    for row in table[1:]:
        match = re.fullmatch(r"(\S+)(?: \((<|≥) (\d+)k prompt tokens\))?", row[0])
        if not match:
            raise ParseError(f"model cell not understood: {row[0]!r}")
        found.setdefault(match[1], {})[(match[2], int(match[3]) * 1000 if match[3] else None)] = \
            (money(row[2]), money(row[3]), money(row[4]))
    return found


def _page(page, model_id):
    if maybe(r"^- \*\*Model name:\*\* `([^`]+)`", page) != model_id:
        raise ParseError("model page names another model")
    table = next((t for t in pipe_tables(section_text(page)) if t[0][0] == "Type"), None)
    if table is None:
        raise ParseError("model page pricing table missing")
    header = table[0][1:]
    rows = {row[0]: [money(v) for v in row[1:]] for row in table[1:]}
    if set(rows) != set(KEYS):
        raise ParseError(f"pricing rows changed: {sorted(rows)}")
    limits = [re.match(r"(<|≥) (\d+)k prompt tokens", h) for h in header]
    return header, limits, rows


def section_text(page):
    start = page.find("## Pricing")
    if start < 0:
        raise ParseError("no Pricing section")
    rest = page[start:]
    stop = rest.find("\n## ", 3)
    return rest if stop < 0 else rest[:stop]


def parse(pages, config, checked_on, urls):
    overview = _overview(pages["pricing"])
    records = []
    for model in config["models"]:
        model_id = model["id"]
        page_url = urls.get(f"model-{model_id}")
        record = new_record(model_id, config["provider"], model["name"], page_url or urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": page_url, "price_check": urls["pricing"], "details": page_url})
        records.append(record)
        page = pages.get(f"model-{model_id}")
        try:
            if page is None:
                raise ParseError("model page missing")
            header, limits, rows = _page(page, model_id)
            listed = overview.get(model_id)
            if listed is None:
                raise ParseError("not in the overview pricing table")
            if len(header) == 2 and all(limits):
                limit = int(limits[0][2]) * 1000
                if limits[0][1] != "<" or limits[1][1] != "≥" or int(limits[1][2]) * 1000 != limit:
                    raise ParseError("tier columns not understood")
                tiers = [tier(rows["Input"][0], rows["Output"][0], rows["Cached input"][0], up_to=limit - 1),
                         tier(rows["Input"][1], rows["Output"][1], rows["Cached input"][1])]
                expected = {("<", limit): (tiers[0]["input"], tiers[0]["cached_input"], tiers[0]["output"]),
                            ("≥", limit): (tiers[1]["input"], tiers[1]["cached_input"], tiers[1]["output"])}
            elif len(header) == 1:
                tiers = [tier(rows["Input"][0], rows["Output"][0], rows["Cached input"][0])]
                expected = {(None, None): (tiers[0]["input"], tiers[0]["cached_input"], tiers[0]["output"])}
            else:
                raise ParseError("pricing columns not understood")
            if listed != expected:
                raise ParseError(f"model page and overview disagree: {expected} vs {listed}")
        except ParseError as error:
            needs_review(record, str(error))
            continue
        record["price_schedule"] = [entry(tiers)]
        context = maybe(r"^- \*\*Context window:\*\* ([\d,]+) tokens", page)
        record["context_tokens"] = int(context.replace(",", "")) if context else None
        modalities = maybe(r"^- \*\*Modalities:\*\* (.+)$", page)
        if modalities and "→" in modalities:
            ins, outs = modalities.split("→")
            record["modalities"] = {"input": [m.strip() for m in ins.split(",")], "output": [m.strip() for m in outs.split(",")]}
        efforts = maybe(r"^- \*\*Reasoning efforts \(supported\):\*\* (.+)$", page) or ""
        if maybe(r"^- \*\*Reasoning:\*\* (\w+)", page) == "Yes":
            record["reasoning"] = {"supported": True, "can_disable": True if "`none`" in efforts else None}
        aliases = maybe(r"^- \*\*Aliases:\*\* (.+)$", page)
        for alias in re.findall(r"`([^`]+)`", aliases or ""):
            if alias not in record["aliases"]:
                record["aliases"].append(alias)
        discount = maybe(r"requests are billed at a (\d+)% discount to standard rates", page)
        if discount and "**Batch API:** Supported" in page:
            share = 1 - int(discount) / 100
            record["batch"] = {"input": round(tiers[0]["input"] * share, 6), "output": round(tiers[0]["output"] * share, 6)}
        if "Function calling:** Yes" in page:
            record["tools"] = ["function_calling"]
    return records
