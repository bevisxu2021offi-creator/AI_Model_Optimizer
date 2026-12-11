"""Script E fixture: the committed 2026-12-09 snapshot, edited the way a later week's pages might read.

Changes, all on the official pages of the copy (never on the committed snapshot):
    added        DeepSeek's table gains a deepseek-v5-pro column (and the fixture sources.json lists it)
    price_up     deepseek-v4-pro peak input $1.32 → $1.65 (off-peak $0.66 → $0.825)
    deprecating  OpenAI's deprecations table gains a gpt-5 shutdown on Jun 30, 2027
    retired      read on 2027-01-15, after the Dec 11, 2026 shutdown of gpt-5-mini and gpt-5-nano
    conflict     the fixture OpenRouter list prices grok-4.7 input at $2.50 (official $2.00)
    discovered   the fixture OpenRouter list has openai/gpt-6.3-sol, which no official page in the catalog lists
"""
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

from src.catalog import fetch

SNAPSHOT = fetch.CATALOG_DIR / "snapshots" / "2026-12-09"
DAY = "2027-01-15"


NEW_COLUMN = {("1M INPUT TOKENS / (CACHE MISS)", "PEAK"): "$0.9", ("1M INPUT TOKENS / (CACHE MISS)", "OFF-PEAK"): "$0.45",
              ("1M OUTPUT TOKENS", "PEAK"): "$2.7", ("1M OUTPUT TOKENS", "OFF-PEAK"): "$1.35"}


def _add_column(text):
    """Copy the last (deepseek-v4-pro) column of the Model Details table as deepseek-v5-pro, with its own prices."""
    out, inside = [], False
    for line in text.splitlines():
        if line.startswith("| MODEL ") and "deepseek-v4-pro" in line:
            inside = True
            line += " deepseek-v5-pro |"
        elif inside and not line.startswith("|"):
            inside = False
        elif inside and line.startswith("| ---"):
            line += " --- |"
        elif inside:
            cells = [c.strip() for c in line.strip().strip("|").split("|")]
            extra = NEW_COLUMN.get(tuple(cells[1:3]), "DeepSeek-V5-Pro-0110" if cells[0] == "MODEL VERSION" else cells[-1])
            line += f" {extra} |"
        out.append(line)
    return "\n".join(out) + "\n"


def _raise_v4_pro(text):
    """v4-pro is the last column before the new one: change its CACHE MISS prices."""
    out = []
    for line in text.splitlines():
        if "1M INPUT TOKENS / (CACHE MISS)" in line:
            cells = line.split("|")
            # cells: '', label, row, peak/off, flash, v4-pro, v5-pro, ''
            cells[-3] = cells[-3].replace("$1.32", "$1.65").replace("$0.66", "$0.825")
            line = "|".join(cells)
        out.append(line)
    return "\n".join(out) + "\n"


def _deprecate_gpt5(text):
    marker = "| **Dec 11, 2026** | `gpt-5-mini`"
    row = ("| **Jun 30, 2027** | `gpt-5`, `gpt-5-2025-08-07` | Deprecated | `gpt-6-sol` | Jan 10, 2027 |\n")
    index = text.index(marker)
    return text[:index] + row + text[index:]


def build(folder):
    """Write the fixture snapshot, sources.json and aggregator lists under folder; returns their paths."""
    folder = Path(folder)
    snapshot = folder / "snapshot"
    shutil.copytree(SNAPSHOT, snapshot)
    deepseek = snapshot / "deepseek" / "pricing.md"
    deepseek.write_text(_raise_v4_pro(_add_column(deepseek.read_text(encoding="utf-8"))), encoding="utf-8")
    openai = snapshot / "openai" / "deprecations.md"
    openai.write_text(_deprecate_gpt5(openai.read_text(encoding="utf-8")), encoding="utf-8")
    manifest = json.loads((snapshot / "manifest.json").read_text(encoding="utf-8"))
    manifest["fetched_at"] = f"{DAY}T04:00:00+00:00"
    manifest["fixture"] = "tests/catalog_fixture.py: edited copy of snapshots/2026-12-09"
    (snapshot / "manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    sources = fetch.sources()
    sources["vendors"]["deepseek"]["models"].append({"id": "deepseek-v5-pro", "name": "DeepSeek V5 Pro"})
    (folder / "sources.json").write_text(json.dumps(sources, indent=2), encoding="utf-8")
    created = int(datetime(2027, 1, 12, tzinfo=timezone.utc).timestamp())
    lists = {"openrouter": {"data": [
        {"id": "x-ai/grok-4.7", "created": created - 9_000_000, "pricing": {"prompt": "0.0000025", "completion": "0.000006"},
         "architecture": {"output_modalities": ["text"]}},
        {"id": "openai/gpt-6.3-sol", "created": created, "pricing": {"prompt": "0.000002", "completion": "0.00001"},
         "architecture": {"output_modalities": ["text"]}},
        {"id": "anthropic/claude-sonnet-5.5", "created": created - 9_000_000,
         "pricing": {"prompt": "0.000002", "completion": "0.00001"}, "architecture": {"output_modalities": ["text"]}}]},
        "litellm": {"claude-sonnet-5-5": {"litellm_provider": "anthropic", "mode": "chat",
                                          "input_cost_per_token": 2e-06, "output_cost_per_token": 1e-05}}}
    (folder / "aggregators.json").write_text(json.dumps(lists), encoding="utf-8")
    return snapshot, folder / "sources.json", folder / "aggregators.json"
