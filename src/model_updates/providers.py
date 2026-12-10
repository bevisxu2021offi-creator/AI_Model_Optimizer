"""Strict adapters for three additional official markdown layouts. Each takes the page and its feed from
data/catalog/legacy_checks.json; a page that no longer shows the expected model ID raises instead of guessing."""
import re

RATES = ("input_usd_per_million", "output_usd_per_million", "cached_input_usd_per_million")


def one(pattern, text):
    matches = re.findall(pattern, text, re.MULTILINE)
    if len(matches) != 1:
        raise ValueError("Official source changed or returned ambiguous fields.")
    return matches[0]


def count(value):
    value = value.replace(",", "").upper()
    return int(float(value[:-1]) * {"K": 1_000, "M": 1_000_000}[value[-1]]) if value[-1] in "KM" else int(value)


def claude(document, feed):
    if one(r"^Model ID: `([^`]+)`", document) != feed["expect"]:
        raise ValueError("Claude model ID changed.")
    title = document.split("## Overview", 1)[0]
    incoming = one(r"Input pricing: \$(\d+(?:\.\d+)?) / MTok", title)
    output = one(r"Output pricing: \$(\d+(?:\.\d+)?) / MTok", title)
    cache = one(r"^\| \[Cache read\]\([^)]+\) \| \$([\d.]+) / MTok \|", document)
    return dict(zip(RATES, map(float, (incoming, output, cache))),
                context_tokens=count(one(r"Context window: ([\d.KM]+) tokens", title)),
                max_output_tokens=count(one(r"Max output: ([\d.KM]+) tokens", title)))


def gemini(document, feed):
    if f"`Stable: {feed['expect']}`" not in document:
        raise ValueError("Gemini stable model ID changed.")
    standard = document.split('{% tab title="Standard" %}', 1)[1].split("{% /tab %}", 1)[0]
    prices = [one(rf"^\s*\* {label}[^\n]*\n\s*\* [^\n]*\n\s*\* \$([\d.]+)", standard)
              for label in ("Input price", "Output price", "Context caching price")]
    return dict(zip(RATES, map(float, prices)),
                context_tokens=count(one(r"\*\*Input token limit\*\* ([\d,]+)", document)),
                max_output_tokens=count(one(r"\*\*Output token limit\*\* ([\d,]+)", document)))


def deepseek(document, feed):
    rows = [[item.strip() for item in line.strip("|").split("|")]
            for line in document.splitlines() if line.startswith("|")]
    versions = [row[3] for row in rows if len(row) > 3 and row[0] == "MODEL VERSION"]
    if versions != [feed["expect"]] or f"Use `{feed['model']}` as the model name." not in document:
        raise ValueError("DeepSeek alias changed its underlying snapshot.")
    rates = []
    for label in ("1M INPUT TOKENS / (CACHE MISS)", "1M OUTPUT TOKENS", "1M INPUT TOKENS / (CACHE HIT)"):
        matches = [row[3] for row in rows if len(row) > 3 and row[1:3] == [label, "PEAK"]]
        if len(matches) != 1:
            raise ValueError("DeepSeek peak-rate row missing.")
        rates.append(float(matches[0].removeprefix("$")))
    limits = {row[0]: row[3] for row in rows if len(row) > 3 and row[0] in {"CONTEXT LENGTH", "MAX OUTPUT"}}
    return dict(zip(RATES, rates), context_tokens=count(limits["CONTEXT LENGTH"]),
                max_output_tokens=count(limits["MAX OUTPUT"].removeprefix("MAXIMUM: ")))
