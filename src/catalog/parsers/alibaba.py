"""Alibaba Cloud Model Studio: model-pricing.md (HTML tables inside region tabs).

The Singapore tab's "International" rows are the international price list; the China (Beijing) tab says whether
a model is offered in mainland China (that tab, on the English page, is also priced in USD). The page states that
it shows original prices only; "limited-time discount" notes have no end date, so the original price is kept.
"""
import re

from src.catalog.parsers.common import ParseError, money, needs_review, section
from src.catalog.schema import entry, new_record, tier

FAMILIES = {"qwen4-max": "### Qwen Max", "qwen3.8-max": "### Qwen Max", "qwen3.7-plus": "### Qwen Plus"}
NEXT = {"### Qwen Max": "### Qwen Plus", "### Qwen Plus": "### Qwen Flash"}


def _tabs(text):
    parts = re.split(r'<Tab title="([^"]+)">', text)
    return {parts[i]: parts[i + 1].split("</Tab>")[0] for i in range(1, len(parts), 2)}


def _rows(html):
    rows = []
    for row in re.findall(r"<tr>(.*?)</tr>", html, re.S):
        cells = [re.sub(r"\s+", " ", re.sub(r"<[^>]+>", "", cell)).strip()
                 for cell in re.findall(r"<t[dh][^>]*>(.*?)</t[dh]>", row, re.S)]
        rows.append(cells)
    if not rows:
        raise ParseError("no table rows in tab")
    return rows


def _column(header, *words):
    found = [i for i, name in enumerate(header) if all(w.lower() in name.lower() for w in words)]
    if len(found) != 1:
        raise ParseError(f"column {words} not found once in {header[:6]}")
    return found[0]


def _range(text):
    """'0\\<Token≤256K' → (0, 256000); '256K\\<Token≤1M' → (256000, 1000000)."""
    match = re.fullmatch(r"(\d+[KM]?)\\?<Token≤(\d+[KM]?)", text.replace(" ", ""))
    if not match:
        raise ParseError(f"token range not understood: {text!r}")
    size = lambda v: int(v[:-1]) * {"K": 1000, "M": 1_000_000}[v[-1]] if v[-1] in "KM" else int(v)  # noqa: E731
    return size(match[1]), size(match[2])


def _price(cell):
    """('\\$1.5') → (1.5, None); ('Original \\$0.4(limited-time 20% discount)') → (0.4, 'limited-time 20% discount')."""
    match = re.fullmatch(r"(?:Original )?(\\?\$[\d.]+)(?:\((limited-time [^)]+)\))?", cell)
    if not match:
        raise ParseError(f"price not understood: {cell!r}")
    return money(match[1]), match[2]


def _tiers(rows, model_id, scope):
    header, body = rows[0], rows[1:]
    model_rows = [r for r in body if r and r[0].split(" ")[0] == model_id]
    if "Service Deployment Scope" in header:
        model_rows = [r for r in model_rows if r[header.index("Service Deployment Scope")] == scope]
    if not model_rows:
        return None, []
    tokens_at = _column(header, "input token")
    input_at, output_at = _column(header, "Input unit price"), _column(header, "Output unit price")
    tiers, notes = [], []
    for row in model_rows:
        if len(row) not in (len(header), len(header) + 1):
            raise ParseError("row and header lengths differ by more than one")
        if len(row) == len(header) + 1 and row[output_at] != row[output_at + 1]:
            raise ParseError("an extra output column with a different price")
        low, high = _range(row[tokens_at])
        (inp, note_in), (out, note_out) = _price(row[input_at]), _price(row[output_at])
        notes += [n for n in (note_in, note_out) if n]
        tiers.append(tier(inp, out, up_to=high, from_input_tokens=low))
    tiers.sort(key=lambda t: t["from_input_tokens"])
    if [t["from_input_tokens"] for t in tiers[1:]] != [t["up_to_input_tokens"] for t in tiers[:-1]]:
        raise ParseError("token ranges have gaps")
    top = tiers[-1]["up_to_input_tokens"]
    tiers[-1]["up_to_input_tokens"] = None  # the last range runs to the model's input limit
    for t in tiers:
        t.pop("from_input_tokens")
    return (top, tiers), sorted(set(notes))


def parse(pages, config, checked_on, urls):
    text = pages["pricing"]
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])), sources={"price": urls["pricing"]})
        records.append(record)
        try:
            family = FAMILIES[model_id]
            tabs = _tabs(section(text, family, NEXT[family]))
            international, notes = _tiers(_rows(tabs["Singapore"]), model_id, "International")
            mainland, _ = _tiers(_rows(tabs["China (Beijing)"]), model_id, None)
        except (KeyError, ParseError) as error:
            needs_review(record, f"{type(error).__name__}: {error}")
            continue
        if international is None:
            needs_review(record, "no International row in the Singapore tab")
            continue
        top, tiers = international
        record["price_schedule"] = [entry(tiers)]
        record["max_input_tokens"] = top
        if mainland:
            record["price_schedule"].append(entry(mainland[1], region="cn"))
        record["regions"] = {"international": True, "cn_mainland": mainland is not None}
        record["notes"] += [f"page also shows a {n} with no end date; the original price is kept" for n in notes]
        record["notes"].append("context window not stated on the pricing or models page (left empty)")
        cells = [r for r in _rows(tabs["Singapore"])[1:] if r and r[0].split(" ")[0] == model_id]
        if any("thinking modes" in c for r in cells for c in r):
            record["reasoning"] = {"supported": True, "can_disable": True}
    return records
