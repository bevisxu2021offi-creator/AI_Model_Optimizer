"""MiniMax: the international pricing page (USD), the mainland China pricing page (CNY, kept as its own price list)
and the models introduction page (context window, open weights)."""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, pipe_tables, tokens
from src.catalog.schema import entry, new_record, tier


def _table(text, *words):
    """{model: [input, output, cache read]} from the one LLM table whose header has all words."""
    found = [t for t in pipe_tables(text) if all(any(w in cell for cell in t[0]) for w in words)]
    if len(found) != 1:
        raise ParseError(f"expected one LLM price table with {words}, found {len(found)}")
    return {row[0].strip("*"): row[1:4] for row in found[0][1:]}


def parse(pages, config, checked_on, urls):
    usd = _table(pages["pricing"], "**Input** \\$ / M tokens", "**Output**", "**Prompt caching Read**")
    cny = _table(pages["pricing_cn"], "**输入价格**  元/百万 tokens", "**输出价格**", "**缓存读取**")
    intro = pages["models"]
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "price_cny": urls["pricing_cn"], "details": urls["models"]})
        records.append(record)
        if model_id not in usd:
            needs_review(record, "not in the international LLM price table")
            continue
        line = next((l for l in intro.splitlines() if l.startswith(f"| [{model_id}]")), None)
        if line is None:
            needs_review(record, "not in the current models list")
            continue
        try:
            inp, out, cache = (money(v) for v in usd[model_id])
            record["price_schedule"] = [entry([tier(inp, out, cache)])]
            if model_id in cny:
                values = [float(v) for v in cny[model_id]]
                record["price_schedule"].append(entry([tier(*values)], currency="CNY", region="cn"))
            size = re.search(r"(\d+[KM]) (?:token )?context window", line)
            record["context_tokens"] = tokens(size[1]) if size else None
        except (ParseError, ValueError) as error:
            needs_review(record, f"{type(error).__name__}: {error}")
            continue
        record["open_weights"] = True if "open-weight" in line else None
        if "thinking" in line:
            record["reasoning"] = {"supported": True, "can_disable": None}
        record["regions"] = {"international": True, "cn_mainland": model_id in cny}
    return records
