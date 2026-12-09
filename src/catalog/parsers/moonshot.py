"""Moonshot AI (Kimi): the rendered pricing page (its table is filled by JavaScript) and models.md."""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, one, section
from src.catalog.schema import entry, new_record, tier

HEADER = "Name\tInput\tOutput\tCached Input\t5m writes\t1h writes"


def _k3(text):
    block = section(text, "K3 Series Models", "K2 Series Models")
    if HEADER not in block:
        raise ParseError("the K3 price table header changed")
    context = int(one(r"All K3 series models support a ([\d,]+)-token context window", block).replace(",", ""))
    rows = {}
    for line in block.split(HEADER, 1)[1].splitlines():
        cells = line.split("\t")
        if len(cells) == 6 and cells[0].startswith("kimi-"):
            rows[cells[0]] = [money(c.replace(" / MTok", "")) for c in cells[1:]]
    batch = re.search(r"Batch API Inference: (.+?) support batch inference .*? billed at (\d+)% of the standard price", block)
    return context, rows, batch


def parse(pages, config, checked_on, urls):
    context, rows, batch = _k3(pages["pricing"])
    listed = pages["models"]
    batch_models = re.findall(r"kimi-[\w.-]+", batch[1]) if batch else []
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "details": urls["models"]})
        records.append(record)
        if model_id not in rows:
            needs_review(record, "not in the rendered K3 price table")
            continue
        line = next((l for l in listed.splitlines() if l.startswith(f"| `{model_id}` |")), None)
        if line is None:
            needs_review(record, "not in the current models list")
            continue
        inp, out, cached, write5, _ = rows[model_id]
        record["price_schedule"] = [entry([tier(inp, out, cached, cache_write=write5)])]
        record["context_tokens"] = context
        if model_id in batch_models:
            share = int(batch[2]) / 100
            record["batch"] = {"input": round(inp * share, 6), "output": round(out * share, 6)}
        record["modalities"] = {"input": ["text", "image"] if "native visual understanding" in line else ["text"],
                                "output": ["text"]}
        if "open-source" in line or "open-weight" in line:
            record["open_weights"] = True
        record["notes"].append("price read from the page as rendered in a browser (the table is filled by JavaScript)")
    return records
