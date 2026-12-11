"""Rules-only web entry routing: which consumer sites and plans can take a task, in what order, and how the pick
relates to the model already open. The extension runs the same rules in extensions/chrome/entry_routes.js;
shared/route_cases.json holds the cases both must agree on."""
from collections import Counter
from datetime import date
import json
import math
from pathlib import Path
import re

from src.access import plans

WEB = json.loads((Path(__file__).resolve().parents[1] / "shared/web_entries.json").read_text(encoding="utf-8"))
# U18: models are shown by their catalog name (GPT-6 Luna), never by the internal ID (gpt-6-luna).
_CATALOG = sorted((Path(__file__).resolve().parents[1] / "data/catalog/versions").glob("*/catalog.json"))[-1]
NAMES = {m["model_id"]: m["display_name"] for m in json.loads(_CATALOG.read_text(encoding="utf-8"))["models"]}
TIERS_FILE = Path(__file__).resolve().parents[1] / "shared/plan_tiers.json"
_TIERS = {}


def tiers():
    """shared/plan_tiers.json, read again after a catalog apply or rollback rewrote it."""
    stamp = TIERS_FILE.stat().st_mtime_ns
    if _TIERS.get("stamp") != stamp:
        _TIERS.update(stamp=stamp, data=json.loads(TIERS_FILE.read_text(encoding="utf-8")))
    return _TIERS["data"]


def catalog_stale():
    return (date.today() - date.fromisoformat(WEB["checked_on"])).days > WEB["review_after_days"]


def free_name(plan, language):
    if plan in plans():
        return plans()[plan]["name"][language]
    return next(site["name"][language] for site in WEB["sites"].values() if site["free"] == plan)


def _web_issue(site, plan, profile):
    files = profile["attachments"]
    limit = site.get("max_files_free") if plan == site["free"] else None
    if len(files) > (limit or site.get("max_files", 1)):
        return "attachment_limit"
    for kind, item in zip(profile["attachment_needs"], files, strict=True):
        if kind == "unknown":
            return "attachment_unknown"
        rule = site["formats"].get(kind)
        if rule is None:
            return "attachment_unsupported"
        required = {"size": rule["max_bytes"]}
        if "max_pages" in rule:
            required["pages"] = rule["max_pages"]
        if "max_dimension" in rule:
            required.update(width=rule["max_dimension"], height=rule["max_dimension"])
        if any(item.get(key) is None for key in required):
            return "attachment_unknown"
        if any(item[key] > cap for key, cap in required.items()):
            return "attachment_limit"
    return None


def plan_models(hostname, plan):
    """Verified model mappings for one web plan. Empty when the exact model is not established."""
    site = WEB["sites"][hostname]
    # The official ChatGPT Free FAQ and the pricing snapshot disagree on the exact default model.
    if plan == site["free"] and hostname == "chatgpt.com":
        return []
    return plans().get(plan, {"models": []})["models"]


def scores(plan, category, personal=None):
    """Each of a plan's models in this category: the public-benchmark prior (research data), moved toward the
    person's own ratings (web_ratings.evidence) as if the prior were prior_weight ratings; the range narrows as
    ratings add up. "ratings" is how many of the person's ratings of that model went in. Same rule as entry_routes.js scores."""
    data = tiers()["plans"].get(plan, {}).get(category)
    if not data:
        return None
    weight = tiers()["prior_weight"]
    mine = (personal or {}).get(category, {})
    out = {}
    for model, row in data.items():
        own = mine.get(model, {"good": 0, "total": 0, "count": 0})
        out[model] = {**row, "prior": (weight * row["prior"] + own["good"]) / (weight + own["total"]),
                      "half_width": row["half_width"] * math.sqrt(weight / (weight + own["total"])),
                      "ratings": own["count"]}
    return out


def tier_order(plan, profile, models, spare=False, personal=None):
    """Order one plan's models (shared/plan_tiers.json, same rule as entry_routes.js). Hard tasks: strongest prior
    first. Otherwise the lightest model (lowest API list price) whose prior clears the demand floor, to save the
    plan's allowance. With spare (U19, the default setting), a hard task takes the second strongest when its range
    overlaps the strongest's: the evidence cannot tell them apart and the strongest's allowance runs out fastest.
    None when any model lacks a public-benchmark prior for this category."""
    data = scores(plan, profile["category"], personal)
    if not data or not models or any(model not in data for model in models):
        return None
    if profile["demand"] == "high":
        best = sorted(range(len(models)), key=lambda i: (-data[models[i]]["prior"], i))
        if spare and len(best) > 1 and _close(data, models[best[0]], models[best[1]]):
            return [best[1], best[0], *best[2:]]
        return best
    floor = tiers()["floors"][profile["demand"]]
    return sorted(range(len(models)), key=lambda i: ((0, data[models[i]]["price"]) if data[models[i]]["prior"] >= floor
                                                     else (1, -data[models[i]]["prior"]), i))


def _tier(plan, profile, models, order, model, personal=None):
    """The note on a plan's first usable row: None when that row is the plan's strongest model (also when a used-up
    model was skipped to reach it); "spared" (U19) or "lighter" when a lighter one leads."""
    data = scores(plan, profile["category"], personal)
    if not order or model is None or data[model]["prior"] >= max(data[item]["prior"] for item in models):
        return None
    return "spared" if profile["demand"] == "high" else "lighter"


def _permitted(settings, host):
    """The plans to look at: the answers, or every free version when there are none (U1, U2)."""
    config = settings["access_config"]
    frees = {site["free"] for site in WEB["sites"].values()}
    permitted = set(config["free_entries"]) | (set(settings["subscriptions"]) - frees)
    if not config["configured"] and host in WEB["sites"]:
        return {WEB["sites"][host]["free"]}
    return permitted if permitted or config["allow_api"] else frees


def _row(hostname, site, plan, mapping, profile, extra, personal=None):
    """One web route. mapping is None when the plan's exact model is not established (U17: the site decides)."""
    model = mapping["model"] if mapping else None
    data = scores(plan, profile["category"], personal) or {}
    evidence = data.get(model) or {}
    family = re.search(r"\b(Opus|Sonnet|Haiku|Fable)\b", mapping["quote"]) if mapping else None
    key = family[0] if family else model or site["site"]
    return dict(entry_id=f"{hostname}:{plan}:{key}", model=model if not family else None,
                family=family[0] if family else None,
                label=family[0] if family else NAMES.get(model, model) or site["site"],   # U18: catalog name
                plan=plan, host=hostname, provider=site["provider"], site=site["site"], destination=site["url"],
                kind="free" if plan == site["free"] else "subscription", environment=f"{site['site']} web",
                confidence="low", cost=0., cost_upper=0., quota="unknown", model_on_page=mapping is None,
                prior=evidence.get("prior"), prior_width=evidence.get("half_width"),
                ratings=sum(item["ratings"] for item in data.values()) if evidence else 0, **extra)


def web_routes(settings, profile, host=None, blocked=()):
    personal = settings.get("personal")
    permitted = _permitted(settings, host)
    # U4: a region missing from a site's verified list is labelled, never excluded. No answer yet means the US.
    region = settings["access_config"]["region"] or (None if settings["access_config"]["configured"] else "US")
    excluded = Counter()
    rows = []
    exhausted = []
    for hostname, site in WEB["sites"].items():
        for plan in (plan for plan in site["plans"] if plan in permitted):
            issue = _web_issue(site, plan, profile)
            if issue:
                excluded[issue] += 1
                continue
            options = plan_models(hostname, plan)
            models = [mapping["model"] for mapping in options]
            order = tier_order(plan, profile, models, settings["strongest"] == "spare", personal)
            options = [options[i] for i in order] if order else options
            extra = dict(source=plans().get(plan, {"source": site["free_source"]})["source"],
                         region_verified=region in site["regions"],
                         # U12: a tool no official page confirms for this plan is unknown: kept, with a note
                         tools_unverified=[tool for tool in profile["tools"]
                                           if plan not in site["tools"].get(tool, {}).get("plans", ())])
            usable = [mapping for mapping in options or [None] if not mapping or mapping["model"] not in blocked]
            if options and len(usable) < len(options):
                excluded["quota_exhausted"] += len(options) - len(usable)
            lead = usable[0]["model"] if usable and usable[0] else None
            rows += [_row(hostname, site, plan, mapping, profile, {
                **extra, "tier": _tier(plan, profile, models, order, lead, personal) if i == 0 else None}, personal)
                for i, mapping in enumerate(usable)]
            if options and not usable:
                exhausted.append(plan)
    # Evidence for API variants does not establish that the consumer site runs the same configuration.
    rows.sort(key=lambda row: (row["host"] != host, bool(row["tools_unverified"]), row["kind"] != "subscription"))
    excluded["exhausted_plans"] = exhausted
    return rows, excluded


def _beats(row, pick):
    """Clearly better: the two public-benchmark ranges do not overlap (P7: the web version is represented by its API
    model, so the evidence stays low-confidence)."""
    if row["prior"] is None or pick["prior"] is None:
        return False
    return row["prior"] - row["prior_width"] > pick["prior"] + pick["prior_width"]


def arrange(rows, host):
    """U16, same rule as entry_routes.js. On a site: its own rows, then another site only when it is clearly better
    for this kind of task or can search the web where this site is not confirmed to ("elsewhere" says which).
    Off any site: the first row of each plan leads, so every plan the user has gets a turn among the options."""
    home = [row for row in rows if row["host"] == host]
    if not home:
        lead = [row for i, row in enumerate(rows) if all(other["plan"] != row["plan"] for other in rows[:i])]
        return lead + [row for row in rows if row not in lead]
    away = []
    for row in rows:
        if row["host"] == host:
            continue
        why = "better" if _beats(row, home[0]) else (
            "web" if home[0]["tools_unverified"] and not row["tools_unverified"] else None)
        if why:
            away.append({**row, "elsewhere": why})
    return home + away


def _close(data, a, b):
    """True when two models' ranges overlap in this category: the evidence cannot order them."""
    return abs(data[a]["prior"] - data[b]["prior"]) <= data[a]["half_width"] + data[b]["half_width"]


def vs_current(pick, rows, profile, host, current_model):
    """How the pick relates to the model open on this site (U10). The ranking never looks at the current model:
    "same" and "fits" keep the tag quiet ("fits": a hard task, and the open model's benchmark range overlaps the
    pick's), "switch" means a different model of this site's plans fits better, "unknown" when the current model
    is not read or not one of the plan's models."""
    def match(row):
        return current_model.lower() in {str(row["model"]).lower(), str(row["family"]).lower()}
    if not pick or not current_model or pick["host"] != host:
        return "unknown"
    if match(pick):
        return "same"
    current = next((row for row in rows if row["host"] == host and match(row)), None)
    if current is None:
        return "unknown"
    # The rows carry their own priors: Claude rows name a family, not a model ID.
    fits = profile["demand"] == "high" and current["plan"] == pick["plan"] and None not in (
        pick["prior"], current["prior"]) and abs(pick["prior"] - current["prior"]) <= pick["prior_width"] + current["prior_width"]
    return "fits" if fits else "switch"
