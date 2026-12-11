"""Artificial Analysis free Data API: GET /api/v2/language/models/free (x-api-key header).

The key is the user's own (free account at artificialanalysis.ai) and lives only in the system keychain
(`keyring`), never in the database, a file or a log. The free tier returns per model the Intelligence Index
(a composite; version in `intelligence_index_version`) and six capability indexes; it has no coding, math or
multilingual sub-index. The site's Terms of Use forbid scraping its pages, so the API is the only way in.

Attribution is required wherever the data is shown: "Artificial Analysis (artificialanalysis.ai)".
Free tier quota: 100 requests per 24 hours; one snapshot needs one request per page (a handful).

No snapshot ships with the project (whether the Data Platform Terms allow redistribution is unverified). A
download made with the user's own key is kept in the user data folder, outside the repository, and used only on
that computer; without one, quality estimates use LMArena alone.
"""
import json
from datetime import datetime, timezone
from pathlib import Path

import keyring
import requests

from src.catalog import fetch
from src.paths import data_dir

URL = "https://artificialanalysis.ai/api/v2/language/models/free"
SERVICE = "ai-optimizer-artificial-analysis"
USER = "api-key"
ATTRIBUTION = "Artificial Analysis (artificialanalysis.ai)"
INDEXES = ("artificial_analysis_intelligence_index", "artificial_analysis_finance_and_accounting_index",
           "artificial_analysis_strategy_and_ops_index", "artificial_analysis_legal_index",
           "artificial_analysis_healthcare_and_medical_index", "artificial_analysis_engineering_index",
           "artificial_analysis_economics_index")


class ApiError(Exception):
    """A readable reason; never contains the key."""


def save_key(key):
    key = (key or "").strip()
    if not key or any(c.isspace() for c in key) or len(key) > 200:
        raise ValueError("That does not look like an API key.")
    keyring.set_password(SERVICE, USER, key)


def has_key():
    return bool(keyring.get_password(SERVICE, USER))


def delete_key():
    try:
        keyring.delete_password(SERVICE, USER)
    except keyring.errors.PasswordDeleteError:
        pass


def _get(page, key, agent):
    response = requests.get(URL, params={"page": page}, headers={"x-api-key": key, "User-Agent": agent}, timeout=30)
    if response.status_code == 401:
        raise ApiError("Artificial Analysis rejected the key (401).")
    if response.status_code == 429:
        raise ApiError(f"Daily quota used up; try again in {response.headers.get('Retry-After', '?')} s.")
    if not response.ok:
        raise ApiError(f"Artificial Analysis answered {response.status_code}.")
    return response.json()


def download(key=None, agent=None, max_pages=20):
    """Every page of the free model list, reduced to the fields the prior uses."""
    key = key or keyring.get_password(SERVICE, USER)
    if not key:
        raise ApiError("No Artificial Analysis key saved.")
    agent = agent or fetch.sources()["user_agent"]
    fetch._check(URL, agent)
    models, version, tier, page = [], None, None, 1
    while page <= max_pages:
        body = _get(page, key, agent)
        version, tier = body.get("intelligence_index_version"), body.get("tier")
        for item in body.get("data", []):
            creator = item.get("model_creator") or {}
            models.append({"id": item.get("id"), "slug": item.get("slug"), "name": item.get("name"),
                           "creator": creator.get("name") if isinstance(creator, dict) else creator,
                           "release_date": item.get("release_date"),
                           "indexes": {k: (item.get("evaluations") or {}).get(k) for k in INDEXES},
                           "pricing": item.get("pricing")})
        if not (body.get("pagination") or {}).get("has_more"):
            break
        page += 1
    return {"source": URL, "attribution": ATTRIBUTION, "tier": tier, "intelligence_index_version": version,
            "fetched_at": datetime.now(timezone.utc).isoformat(timespec="seconds"), "models": models}


def folder():
    """Where this computer keeps its own downloads: the user data folder, never the repository."""
    return data_dir() / "benchmarks/artificial_analysis"


def snapshot(payload, target=None):
    folder_ = Path(target) if target else folder()
    folder_.mkdir(parents=True, exist_ok=True)
    path = folder_ / f"{payload['fetched_at'][:10]}.json"
    path.write_text(json.dumps(payload, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    return path


def latest_snapshot(target=None):
    files = sorted(Path(target or folder()).glob("*.json"))
    return json.loads(files[-1].read_text(encoding="utf-8")) if files else None


if __name__ == "__main__":
    print(snapshot(download()))
