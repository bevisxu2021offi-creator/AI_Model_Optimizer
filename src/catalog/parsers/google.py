"""Google Gemini API: pricing.md (one section per model, Markdoc tables with dated or prompt-length prices),
one model page per model (limits, modalities, thinking), deprecations.md (release and shutdown dates)."""
import re

from src.catalog.parsers.common import ParseError, day, needs_review
from src.catalog.schema import entry, new_record, tier

ROWS = {"input": "Input price", "output": "Output price", "cached_input": "Context caching price"}


def markdoc_tables(text):
    """Every {% table %} … {% /table %} as rows of cells; a cell keeps its continuation lines joined by \\n."""
    tables = []
    for body in re.findall(r"\{% table[^%]*%\}(.*?)\{% /table %\}", text, re.S):
        rows = []
        for block in re.split(r"^\s*---\s*$", body, flags=re.M):
            cells = []
            for line in block.splitlines():
                match = re.match(r"^\s*\* ?(.*)$", line)
                if match and not line.strip().startswith("**"):
                    cells.append(match[1].strip())
                elif cells and line.strip():
                    cells[-1] += "\n" + line.strip()
            if cells:
                rows.append(cells)
        tables.append(rows)
    return tables


def _model_section(text, model_id):
    match = re.search(rf'^## [^\n]*\{{% id="{re.escape(model_id)}" %\}}\s*$', text, re.M)
    if not match:
        raise ParseError(f"no pricing section for {model_id}")
    rest = text[match.end():]
    stop = re.search(r"^## ", rest, re.M)
    return rest[:stop.start()] if stop else rest


def _standard_tab(section_text):
    match = re.search(r'\{% tab title="Standard" %\}(.*?)\{% /tab %\}', section_text, re.S)
    if not match:
        raise ParseError("no Standard tab")
    tables = markdoc_tables(match[1])
    if len(tables) != 1 or tables[0][0][:3] != ["Feature", "Free Tier", "Paid Tier, per 1M tokens in USD"]:
        raise ParseError("the Standard tab table changed")
    return {_label(row[0]): row[2] for row in tables[0][1:] if len(row) >= 3}


def _label(text):
    """'Output price (including thinking tokens)' → 'Output price'; footnote markup is dropped."""
    return re.sub(r"\s*\(.*?\)|\{%.*?%\}", "", text).strip()


def _cell(text):
    """'$0.75 through December 31, 2026.\\n$1.50 starting January 1, 2027.' →
    [(0.75, {'to': '2026-12-31'}), (1.5, {'from': '2027-01-01'})]; storage-price lines are left out."""
    items = []
    for line in text.splitlines():
        line = line.strip()
        if not line or "storage" in line or not line.startswith("$"):
            continue
        value = float(re.match(r"^\$([\d.]+)", line)[1])
        rest = line[len(re.match(r"^\$[\d.]+", line)[0]):]
        kinds = re.match(r"^\s*\(([a-z /]+)\)", rest)
        if kinds:  # a price per input modality: keep the one that covers text prompts
            if "text" not in kinds[1].split(" / "):
                continue
            rest = rest[kinds.end():]
        condition = {}
        if m := re.search(r"through ([A-Z][a-z]+ \d+, \d{4})", rest):
            condition["to"] = day(m[1])
        if m := re.search(r"starting ([A-Z][a-z]+ \d+, \d{4})", rest):
            condition["from"] = day(m[1])
        if m := re.search(r"prompts <= (\d+)k", rest):
            condition["up_to"] = int(m[1]) * 1000
        if m := re.search(r"prompts > (\d+)k", rest):
            condition["over"] = int(m[1]) * 1000
        leftover = re.sub(r"through [A-Z][a-z]+ \d+, \d{4}|starting [A-Z][a-z]+ \d+, \d{4}|,?\s*prompts [<>]=? \d+k( tokens)?",
                          "", rest).strip(" .")
        if leftover and not leftover.startswith("Implicit caching only"):
            raise ParseError(f"price condition not understood: {line!r}")
        items.append((value, condition))
    return items


def _schedule(cells):
    """price_schedule from the parsed input / output / cache cells."""
    parsed = {key: _cell(cells[label]) for key, label in ROWS.items() if label in cells}
    if "input" not in parsed or "output" not in parsed or not parsed["input"] or not parsed["output"]:
        raise ParseError("input or output price missing")
    shape = {tuple(sorted(c)) for items in parsed.values() for _, c in items}
    if shape <= {()}:
        return [entry([tier(parsed["input"][0][0], parsed["output"][0][0],
                            parsed.get("cached_input", [(None, {})])[0][0])])]
    if shape <= {("to",), ("from",)}:
        pick = lambda items, kind: next((v for v, c in items if kind in c), None)  # noqa: E731
        ends = {c["to"] for items in parsed.values() for _, c in items if "to" in c}
        starts = {c["from"] for items in parsed.values() for _, c in items if "from" in c}
        if len(ends) != 1 or len(starts) != 1:
            raise ParseError("promotional prices end on different dates")
        cache = parsed.get("cached_input", [])
        return [entry([tier(pick(parsed["input"], "to"), pick(parsed["output"], "to"), pick(cache, "to"))],
                      kind="promotional", effective_to=ends.pop()),
                entry([tier(pick(parsed["input"], "from"), pick(parsed["output"], "from"), pick(cache, "from"))],
                      effective_from=starts.pop())]
    if shape <= {("up_to",), ("over",)}:
        limits = {c.get("up_to") or c.get("over") for items in parsed.values() for _, c in items}
        if len(limits) != 1:
            raise ParseError("prompt-length tiers use different limits")
        limit = limits.pop()
        pick = lambda items, kind: next((v for v, c in items if kind in c), None)  # noqa: E731
        cache = parsed.get("cached_input", [])
        return [entry([tier(pick(parsed["input"], "up_to"), pick(parsed["output"], "up_to"), pick(cache, "up_to"), up_to=limit),
                       tier(pick(parsed["input"], "over"), pick(parsed["output"], "over"), pick(cache, "over"))])]
    raise ParseError(f"price shape not understood: {shape}")


def _details(page, model_id):
    if f"`{model_id}`" not in page:
        raise ParseError(f"model page does not name {model_id}")
    number = lambda pattern: int(re.search(pattern, page)[1].replace(",", "")) if re.search(pattern, page) else None  # noqa: E731
    context = number(r"\*\*Context window \(unified input and output token limit\)\*\* ([\d,]+)")
    max_input = number(r"\*\*Input token limit\*\* ([\d,]+)")
    output = number(r"\*\*Max output\*\* ([\d,]+)") or number(r"\*\*Output token limit\*\* ([\d,]+)")
    if (context or max_input) is None or output is None:
        raise ParseError("token limits missing")
    inputs = re.search(r"\*\*Inputs\*\* ([^\n]+)", page)
    outputs = re.search(r"\*\*Output\*\* ([^\n]+)", page)
    split = lambda text: [w.lower() for w in re.findall(r"Text|Image|Video|Audio|PDF|Documents", text)]  # noqa: E731
    thinking = re.search(r'\[\*\*Thinking\*\*\]\(/docs/thinking\)\s*\{% badge[^%]*type="([a-z-]+)"', page)
    return {"context_tokens": context or max_input, "max_input_tokens": max_input, "max_output_tokens": output,
            "modalities": {"input": split(inputs[1]) if inputs else [], "output": split(outputs[1]) if outputs else []},
            "reasoning": {"supported": thinking[1] == "supported" if thinking else None, "can_disable": None}}


def _lifecycle(text):
    """{model id: (release cell, shutdown cell, replacement cell)} from the deprecations page tables (raw text)."""
    found = {}
    for table in markdoc_tables(text):
        if table[0][:3] != ["Model", "Release date", "Shutdown date"]:
            continue
        for row in table[1:]:
            names = re.findall(r"`([^`]+)`", row[0])
            if names and len(row) >= 3:
                found[names[0]] = (row[1], row[2], row[3] if len(row) > 3 else "")
    return found


def _dates(cells):
    release, shutdown, replacement = cells
    return (day(release) if release else None,
            None if "No shutdown" in shutdown else day(shutdown),
            (re.findall(r"`([^`]+)`", replacement) or [None])[0])


def parse(pages, config, checked_on, urls):
    lifecycle = _lifecycle(pages["deprecations"])
    records = []
    for model in config["models"]:
        model_id = model["id"]
        record = new_record(model_id, config["provider"], model["name"], urls["pricing"], checked_on,
                            aliases=list(model.get("aliases", [])),
                            sources={"price": urls["pricing"], "details": urls[f"model-{model_id}"],
                                     "lifecycle": urls["deprecations"]})
        records.append(record)
        try:
            section_text = _model_section(pages["pricing"], model_id)
            record["price_schedule"] = _schedule(_standard_tab(section_text))
            batch = re.search(r'\{% tab title="Batch" %\}(.*?)\{% /tab %\}', section_text, re.S)
            if batch:
                rows = {_label(row[0]): row[2] for row in markdoc_tables(batch[1])[0][1:] if len(row) >= 3}
                low_in, low_out = _cell(rows.get("Input price", "")), _cell(rows.get("Output price", ""))
                if len(low_in) == 1 and len(low_out) == 1 and not low_in[0][1] and not low_out[0][1]:
                    record["batch"] = {"input": low_in[0][0], "output": low_out[0][0]}
            record.update(_details(pages[f"model-{model_id}"], model_id))
            if "(audio)" in _standard_tab(section_text).get("Input price", ""):
                record["notes"].append("audio input has its own, higher price; the catalog keeps the text price")
        except (ParseError, KeyError) as error:
            needs_review(record, f"{type(error).__name__}: {error}")
            continue
        if model_id not in lifecycle:
            needs_review(record, "not in the deprecations page tables (release / shutdown dates)")
            continue
        try:
            record["release_date"], shutdown, replacement = _dates(lifecycle[model_id])
        except ParseError as error:
            needs_review(record, f"deprecations page: {error}")
            continue
        if shutdown:
            record.update(lifecycle="deprecated", retirement_date=shutdown, replacement=replacement)
        if "preview" in model_id:
            record["notes"].append("preview model: Google may change or withdraw it at short notice")
    return records
