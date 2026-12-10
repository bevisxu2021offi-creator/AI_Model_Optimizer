"""Read-only source reachability and evidence freshness checks for web entries."""
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from html import unescape
import json
import re
from pathlib import Path

import requests

from src.catalog import fetch

from src.access import subscriptions

ROOT = Path(__file__).resolve().parents[2]


def _text(body):
    body = re.sub(r"<(?:script|style)\b[^>]*>.*?</(?:script|style)>", " ", body, flags=re.I | re.S)
    return " ".join(unescape(re.sub(r"<[^>]+>", " ", body)).casefold().split())


def _page(check):
    url, claims = check
    try:
        body, _ = fetch.get(url, "AI Optimizer catalog audit")
        if not body.strip():
            return {"url": url, "error": "empty response"}
        text = _text(body)
        if any(not any(_text(term) in text for term in alternatives) for alternatives in claims):
            return {"url": url, "error": "catalog claim needs review"}
    except fetch.Disallowed:
        return {"url": url, "error": "automated access restricted by robots.txt"}
    except requests.HTTPError as error:
        return {"url": url, "error": f"HTTP {error.response.status_code}"}
    except (requests.RequestException, ValueError) as error:
        return {"url": url, "error": type(error).__name__}
    return {}


def check_web_entries(from_snapshot=None, on=None):
    day = on or date.today()
    catalog = json.loads((ROOT / "shared/web_entries.json").read_text(encoding="utf-8"))
    facts = subscriptions()
    pages = {plan["source"] for plan in facts["plans"].values()}
    for site in catalog["sites"].values():
        pages.update(site[key] for key in ("region_source", "free_source", "upload_source") if key in site)
        pages.update(tool["source"] for tool in site["tools"].values())
    pages.update(catalog["source_checks"])
    issues = {url: {"url": url, "error": "entry evidence review date passed"}
              for url in pages if (day - date.fromisoformat(catalog["checked_on"])).days > catalog["review_after_days"]}
    if from_snapshot:
        source_folder = ROOT / "data/catalog/snapshots" / f"subscriptions-{facts['checked_on']}"
        for plan in facts["plans"].values():
            if not (source_folder / plan["snapshot"]).is_file():
                issues[plan["source"]] = {"url": plan["source"], "error": "subscription source snapshot missing"}
        return issues
    checks = catalog["source_checks"]
    items = [(url, checks.get(url, ())) for url in sorted(pages)]
    with ThreadPoolExecutor(max_workers=6) as pool:
        for (url, _), failure in zip(items, pool.map(_page, items), strict=True):
            if failure:
                issues[url] = failure
    return issues
