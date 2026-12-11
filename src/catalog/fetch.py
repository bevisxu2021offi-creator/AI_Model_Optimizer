"""Download the official pages listed in data/catalog/sources.json into a dated snapshot folder.

Every fetch checks the site's robots.txt for our user agent first and refuses a disallowed page without
downloading it (spec 2.1: no scraping of sites that forbid automated access). Pages marked render=true only
fill their price tables with JavaScript; they are opened in a headless browser (Playwright, a development
dependency) and saved as visible text. Each snapshot folder has a manifest with the address, time, method and
SHA-256 of every page, so a parse can always be traced back to the bytes it read.
"""
import hashlib
import json
from datetime import datetime, timezone
from functools import lru_cache
from pathlib import Path
from urllib.parse import urlsplit
from urllib.robotparser import RobotFileParser

import requests

ROOT = Path(__file__).resolve().parents[2]
CATALOG_DIR = ROOT / "data/catalog"
SOURCES = CATALOG_DIR / "sources.json"
LIMIT = 4_000_000  # bytes per page


class Disallowed(Exception):
    """robots.txt does not allow this page for our user agent."""


def sources():
    return json.loads(SOURCES.read_text(encoding="utf-8"))


def allowed(url, rules, agent):
    parser = RobotFileParser()
    parser.parse(rules.splitlines())
    return parser.can_fetch(agent, url)


@lru_cache(maxsize=64)
def robots_text(url, agent):
    """The robots.txt that governs url (after redirects of robots.txt itself); empty when there is none."""
    parts = urlsplit(url)
    response = requests.get(f"{parts.scheme}://{parts.netloc}/robots.txt", headers={"User-Agent": agent}, timeout=20)
    if response.status_code in (401, 403):
        return "User-agent: *\nDisallow: /\n"  # treat an access-controlled robots.txt as "keep out"
    return response.text if response.ok else ""


def _check(url, agent):
    if not allowed(url, robots_text(url, agent), agent):
        raise Disallowed(url)


def _http_get(url, agent, limit=LIMIT):
    with requests.get(url, headers={"User-Agent": agent, "Accept": "text/markdown, text/plain;q=0.9, text/html;q=0.5"},
                      timeout=30, stream=True) as response:
        response.raise_for_status()
        final = response.url
        if urlsplit(final).netloc != urlsplit(url).netloc:
            _check(final, agent)  # a redirect to another site is checked against that site's rules too
        body = response.raw.read(limit + 1, decode_content=True)
        if len(body) > limit:
            raise ValueError(f"{url} is larger than {limit} bytes")
        return body.decode(response.encoding or "utf-8", errors="replace"), response.headers.get("Content-Type", "")


def get(url, agent, limit=LIMIT):
    _check(url, agent)
    return _http_get(url, agent, limit)


def render(urls, agent):
    """{url: visible text} for pages whose tables need JavaScript."""
    from playwright.sync_api import sync_playwright
    for url in urls:
        _check(url, agent)
    texts = {}
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch(channel="chromium")
        page = browser.new_page(user_agent=agent)
        for url in urls:
            page.goto(url, wait_until="load", timeout=60000)
            try:  # some pages keep a connection open forever; their tables are there once loading settles
                page.wait_for_load_state("networkidle", timeout=20000)
            except Exception:  # noqa: BLE001 - playwright's TimeoutError
                pass
            page.wait_for_timeout(2500)
            texts[url] = page.locator("body").inner_text()
        browser.close()
    return texts


def pages_for(vendor):
    """[(name, url, render)] for one vendor: its fixed pages and, when it has a model_page template, one per model."""
    pages = [(name, page["url"], bool(page.get("render"))) for name, page in vendor["pages"].items()]
    template = vendor.get("model_page")
    if template:
        for model in vendor["models"]:
            slug = model.get("page", model["id"])
            pages.append((f"model-{model['id']}", template.format(id=model["id"], page=slug), False))
    return pages


def snapshot(folder, only=None, agent=None):
    """Fetch every page into folder/<vendor>/<name>.(md|txt); returns the manifest (also written to folder)."""
    config = sources()
    agent = agent or config["user_agent"]
    folder = Path(folder)
    manifest = {"fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "user_agent": agent,
                "pages": {}, "failed": {}}
    for key, vendor in config["vendors"].items():
        if only and key not in only:
            continue
        (folder / key).mkdir(parents=True, exist_ok=True)
        plain = [(n, u) for n, u, r in pages_for(vendor) if not r]
        rendered = [(n, u) for n, u, r in pages_for(vendor) if r]
        results = []
        for name, url in plain:
            try:
                text, kind = get(url, agent)
                results.append((name, url, text, "http", kind))
            except (requests.RequestException, ValueError, Disallowed) as error:
                manifest["failed"][f"{key}/{name}"] = {"url": url, "error": f"{type(error).__name__}: {error}"}
        if rendered:
            try:
                texts = render([u for _, u in rendered], agent)
                results += [(name, url, texts[url], "rendered", "text/plain") for name, url in rendered]
            except Exception as error:  # noqa: BLE001 - a missing browser or a timeout: record it and go on
                for name, url in rendered:
                    manifest["failed"][f"{key}/{name}"] = {"url": url, "error": f"{type(error).__name__}: {error}"}
        for name, url, text, method, kind in results:
            suffix = ".md" if "markdown" in kind or url.endswith(".md") else ".txt"
            path = folder / key / f"{name}{suffix}"
            path.write_text(text, encoding="utf-8")
            manifest["pages"][f"{key}/{name}"] = {
                "url": url, "file": str(path.relative_to(folder)), "method": method,
                "sha256": hashlib.sha256(text.encode()).hexdigest(), "bytes": len(text.encode())}
    (folder / "manifest.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return manifest


def load_snapshot(folder):
    """{vendor: {page name: text}} and the manifest, from a snapshot folder."""
    folder = Path(folder)
    manifest = json.loads((folder / "manifest.json").read_text(encoding="utf-8"))
    pages = {}
    for key, info in manifest["pages"].items():
        vendor, name = key.split("/", 1)
        pages.setdefault(vendor, {})[name] = (folder / info["file"]).read_text(encoding="utf-8")
    return pages, manifest
