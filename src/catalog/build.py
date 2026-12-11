"""Snapshot → catalog. Each vendor's parser reads only its own pages; a parser that no longer understands its
page raises ParseError, and that vendor's models are written as needs_review instead of being guessed.

    python -m src.catalog.build snapshot          # fetch today's pages into data/catalog/snapshots/<today>/
    python -m src.catalog.build build <folder>    # parse a snapshot into data/catalog/versions/<date>/
"""
import importlib
import json
import sys
from datetime import datetime, timezone
from pathlib import Path

from src.catalog import fetch, schema
from src.catalog.parsers.common import ParseError, needs_review

VENDORS = ("openai", "anthropic", "google", "deepseek", "alibaba", "moonshot", "zhipu", "minimax", "xai", "mistral")
VERSIONS = fetch.CATALOG_DIR / "versions"


def load(folder):
    return fetch.load_snapshot(folder)


def _urls(key, manifest):
    prefix = f"{key}/"
    return {name[len(prefix):]: info["url"] for name, info in manifest["pages"].items() if name.startswith(prefix)}


def parse_vendor(key, pages, manifest, config=None):
    config = config or fetch.sources()["vendors"][key]
    checked_on = manifest["fetched_at"][:10]
    module = importlib.import_module(f"src.catalog.parsers.{key}")
    return module.parse(pages, config, checked_on, _urls(key, manifest))


def parse_snapshot(folder, only=None, config=None):
    """(records, failures): every configured model once; failures maps vendor → why it could not be parsed.
    config: a sources.json dict (default: data/catalog/sources.json)."""
    pages, manifest = load(folder)
    vendors = (config or fetch.sources())["vendors"]
    records, failures = [], {}
    for key in VENDORS:
        if only and key not in only:
            continue
        config = vendors[key]
        try:
            found = parse_vendor(key, pages.get(key, {}), manifest, config)
        except (ParseError, KeyError) as error:
            failures[key] = f"{type(error).__name__}: {error}"
            urls = _urls(key, manifest)
            found = [needs_review(schema.new_record(m["id"], config["provider"], m["name"],
                                                    urls.get("pricing", next(iter(urls.values()), "https://unknown")),
                                                    manifest["fetched_at"][:10]),
                                  f"the {key} parser could not read its pages: {error}") for m in config["models"]]
        records += found
    return records, failures


def review_list(records):
    """Models that stay out of the current catalog, with the reason, for the report and for a person to check."""
    return [{"model_id": r["model_id"], "provider": r["provider"], "display_name": r["display_name"],
             "reasons": r["notes"], "source_url": r["source_url"]}
            for r in records if r["verification"] != "verified"]


def write_version(folder, version=None):
    """Parse a snapshot and write data/catalog/versions/<version>/{catalog.json, review.json}."""
    folder = Path(folder)
    records, failures = parse_snapshot(folder)
    problems = {r["model_id"]: schema.validate(r) for r in records if schema.validate(r)}
    if problems:
        raise ValueError(f"invalid records: {problems}")
    version = version or folder.name
    target = VERSIONS / version
    target.mkdir(parents=True, exist_ok=True)
    payload = {"version": version, "snapshot": str(folder.relative_to(fetch.ROOT)) if folder.is_relative_to(fetch.ROOT)
               else str(folder), "fetched_at": load(folder)[1]["fetched_at"], "schema": list(schema.FIELDS),
               "models": records}
    (target / "catalog.json").write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    (target / "review.json").write_text(json.dumps({"version": version, "parser_failures": failures,
                                                    "needs_review": review_list(records)},
                                                   indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return target


def main(argv):
    if argv[:1] == ["snapshot"]:
        folder = fetch.CATALOG_DIR / "snapshots" / datetime.now(timezone.utc).date().isoformat()  # UTC, like checked_on
        manifest = fetch.snapshot(folder)
        print(f"{len(manifest['pages'])} pages → {folder}; failed: {list(manifest['failed'])}")
    elif argv[:1] == ["build"] and len(argv) == 2:
        print(write_version(argv[1]))
    else:
        print(__doc__)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
