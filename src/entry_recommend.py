"""Product routing by verified entry, with rules-only web routing and optional local evidence."""
from collections import Counter
from datetime import date
import json
from pathlib import Path
import re

import pandas as pd

from src import pacing
from src.access import plans
from src.attachments import PDF_TEXT, PDF_VISUAL, TEXT_ACTIONS, validate_attachments
from src.catalog.api_media import media_input, RULES as MEDIA_RULES
from src.classifier import classify_rules
from src.collectors.base import database
from src.config import CATEGORIES
from src.plan import get_plan
from src.quick_recommend import (
    DEMAND_FLOOR, DEMAND_WEIGHT, PRIORITIES, PRIOR_SOURCE, _estimate, _personal,
    _rank, compare, mostly_ascii, tier_prices,
)
from src.public_evidence import current_rows
from src.state import load_registry
from src.task_analyzer import PATTERNS, RULES, demand, difficulty, required_tools
from src.tokens import estimate_tokens

WEB = json.loads((Path(__file__).resolve().parents[1] / "shared/web_entries.json").read_text(encoding="utf-8"))
TIERS = json.loads((Path(__file__).resolve().parents[1] / "shared/plan_tiers.json").read_text(encoding="utf-8"))
PROVIDERS = json.loads((Path(__file__).resolve().parents[1] / "data/catalog/api_providers.json").read_text("utf-8"))
OUTPUT = {"low": (80, 700), "normal": (200, 2000), "high": (400, 6000)}


def catalog_stale():
    return (date.today() - date.fromisoformat(WEB["checked_on"])).days > WEB["review_after_days"]


def free_name(plan, language):
    if plan in plans():
        return plans()[plan]["name"][language]
    return next(site["name"][language] for site in WEB["sites"].values() if site["free"] == plan)


def _profile(task, attachments, category, level, intent, output):
    detected, _, method = classify_rules(task)
    category = category or detected
    tools = set(required_tools(task))
    if output == "file":
        tools.add("file editing")
    needs = []
    visual = bool(PATTERNS["attachment_visual"].search(task)) or intent == "explain"
    for item in attachments:
        kind = item["kind"]
        if kind == "pdf":
            kind = PDF_TEXT if item.get("text_layer") is True and not visual else PDF_VISUAL
        needs.append(kind)
    scale = sum(item.get("pages") or 0 for item in attachments)
    need = level or ("high" if PDF_VISUAL in needs and scale >= RULES["long_visual_pages"] else demand(task, category))
    return dict(category=category, category_uncertain=method != "rules", demand=need,
                tools=sorted(tools), attachment_needs=needs, attachments=attachments,
                visual_detail=visual, input_tokens=estimate_tokens(task), difficulty=difficulty(task), length=len(task))


def _web_issue(site, plan, profile):
    files = profile["attachments"]
    if set(profile["tools"]) - set(site["free_tools"]):
        return "needs_tools"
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


def _api_gain(path, pick, paid, profile, registry, prior_source, chinese):
    """The first paid row whose interval lies above every model the picked plan can use (spec 2.2, layer 2).

    The plan's strongest model is the reference, so the web entry gets the benefit of the doubt. A plan without a
    verified model mapping, or evidence without a shared comparable signal, never yields an API option."""
    if not pick or pick["kind"] == "api" or not paid:
        return None
    ids = registry["catalog_model_id"] if "catalog_model_id" in registry else pd.Series(registry.index, registry.index)
    index = {str(key): model for model, key in ids.items()} | {model: model for model in registry.index}
    models = [index.get(mapping["model"]) for mapping in plan_models(pick["host"], pick["plan"])]
    if not models or None in models:
        return None
    reference = [dict(model=model, cost=1.) for model in models]
    with database(path) as db:
        _estimate(reference, profile["category"], _personal(db, registry), current_rows(db, registry),
                  None, prior_source, chinese=chinese)
    for row in paid:
        if all(compare(row, ref)["quality_change"] == "better" for ref in reference):
            return dict(compare(row, max(reference, key=lambda ref: ref["quality"] + ref["half_width"])),
                        evidence_against=[str(ids.get(model, model)) for model in models],
                        evidence_labels=[str(registry.at[model, "display_name"]) for model in models])
    return None


def tier_order(plan, profile, models):
    """Order one plan's models (shared/plan_tiers.json, same rule as entry_routes.js). Hard tasks: strongest prior
    first. Otherwise the lightest model (lowest API list price) whose prior clears the demand floor, to save the
    plan's allowance. None when any model lacks a public-benchmark prior for this category."""
    data = TIERS["plans"].get(plan, {}).get(profile["category"])
    if not data or not models or any(model not in data for model in models):
        return None
    if profile["demand"] == "high":
        return sorted(range(len(models)), key=lambda i: (-data[models[i]]["prior"], i))
    floor = TIERS["floors"][profile["demand"]]
    return sorted(range(len(models)), key=lambda i: ((0, data[models[i]]["price"]) if data[models[i]]["prior"] >= floor
                                                     else (1, -data[models[i]]["prior"]), i))


def web_routes(settings, profile, host=None, blocked=()):
    config = settings["access_config"]
    provisional = not config["configured"]
    permitted = set(config["free_entries"]) | (set(settings["subscriptions"]) - {site["free"] for site in WEB["sites"].values()})
    if provisional and host in WEB["sites"]:
        permitted = {WEB["sites"][host]["free"]}
    excluded = Counter()
    rows = []
    exhausted = []
    for hostname, site in WEB["sites"].items():
        for plan in site["plans"]:
            if plan not in permitted:
                continue
            before = len(rows)
            if config["region"] not in site["regions"] and not (provisional and hostname == host):
                excluded["region_unknown"] += 1
                continue
            issue = _web_issue(site, plan, profile)
            if issue:
                excluded[issue] += 1
                continue
            plan_info = plans().get(plan, {"models": [], "source": site["free_source"]})
            options = plan_models(hostname, plan)
            order = tier_order(plan, profile, [mapping["model"] for mapping in options])
            if order:
                options = [options[i] for i in order]
            for mapping in options or [None]:
                model = mapping["model"] if mapping else None
                if model in blocked:
                    excluded["quota_exhausted"] += 1
                    continue
                family = re.search(r"\b(Opus|Sonnet|Haiku|Fable)\b", mapping["quote"]) if mapping else None
                label = family[0] if family else model or site["site"]
                entry_id = f"{hostname}:{plan}:{label}"
                rows.append(dict(entry_id=entry_id, model=model if not family else None,
                                 family=family[0] if family else None, label=label, plan=plan, host=hostname,
                                 provider=site["provider"], site=site["site"], destination=site["url"],
                                 kind="free" if plan == site["free"] else "subscription",
                                 environment=f"{site['site']} web", confidence="low", cost=0., cost_upper=0.,
                                 source=plan_info["source"], quota="unknown",
                                 tier="lighter" if order and order[0] != 0 and profile["demand"] != "high" else None))
            if options and len(rows) == before and all(m["model"] in blocked for m in options):
                exhausted.append(plan)
    # Evidence for API variants does not establish that the consumer site runs the same configuration.
    rows.sort(key=lambda row: (row["host"] != host, row["kind"] != "subscription"))
    excluded["exhausted_plans"] = exhausted
    return rows, excluded


def _close(plan, category, a, b):
    """True when two models' public-benchmark ranges overlap in this category: the evidence cannot order them."""
    data = TIERS["plans"].get(plan, {}).get(category, {})
    if a not in data or b not in data:
        return False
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
    fits = profile["demand"] == "high" and current["plan"] == pick["plan"] and \
        _close(pick["plan"], profile["category"], pick["model"], current["model"])
    return "fits" if fits else "switch"


def _api_cap(config, budget, billed=0.):
    month = config["api_monthly"]
    if month == 0 or config["api_per_task"] == 0 or budget == 0:
        return 0.
    if month is None or config["api_billed"] is None or config["api_billed_on"] != date.today().isoformat():
        return None
    # The user reconciles the account total through today. Later usage must be reconciled before a new run.
    return min(max(0., month - max(config["api_billed"], billed)),
               *(v if v is not None else float("inf") for v in (config["api_per_task"], budget)))


def _verified_api_spend(path, providers):
    if not providers:
        return 0.
    names = [provider + " API" for provider in providers]
    placeholders = ",".join("?" for _ in names)
    with database(path) as db:
        row = db.execute(f"""SELECT COALESCE(SUM(actual_cost), 0) FROM usage_events
                             WHERE source IN ({placeholders}) AND cost_measurement='billed'
                             AND substr(timestamp, 1, 7)=? AND actual_cost >= 0""",
                         (*names, date.today().strftime("%Y-%m"))).fetchone()
    return float(row[0])


def _api_issue(entry, model_key, profile, region):
    """Why this API model cannot be recommended for the task, or None. Plain text needs only catalog prices (U13);
    attachments need the vendor's verified media billing; a web task needs a model that lists web search and a
    published search price (U14). A region is excluded only when the vendor's verified list leaves it out."""
    media = MEDIA_RULES.get(entry.provider)
    if profile["attachments"] and (not media or "models" in media and model_key not in media["models"]):
        return "api_attachment_rules_unknown"
    if media and region not in media["regions"]:
        return "region_unknown"
    needed = set(profile["tools"])
    if needed - set(str(entry.get("tools") or "").split("|")):
        return "api_tool_unsupported"
    if "web" in needed and "web_search" not in PROVIDERS["providers"].get(entry.provider, {}):
        return "api_tool_price_unknown"
    if bool(entry.get("shuts_down_soon", False)) or pd.isna(entry.max_output_tokens) or pd.isna(entry.context_tokens):
        return "api_capability_unknown"
    return None


def _web_search(provider, profile):
    """The search scenario for a web task: calls and result tokens from our stated assumption, fees from the vendor."""
    if "web" not in profile["tools"]:
        return None
    price, scenario = PROVIDERS["providers"][provider]["web_search"], PROVIDERS["web_search_scenario"]
    calls, tokens = scenario["calls"], scenario["result_tokens_per_call"]
    return dict(calls=calls, usd_per_call=price["usd_per_call"], result_tokens_per_call=tokens,
                result_tokens=[calls[0] * tokens[0], calls[1] * tokens[1]], results_billed_as=price["results_billed_as"],
                fees=[calls[0] * price["usd_per_call"][0], calls[1] * price["usd_per_call"][1]],
                source=price["source"], assumption=scenario["note"])


def _api_routes(path, settings, profile, registry, priority, floor, prior_source, chinese, cap, pace=None):
    config = settings["access_config"]
    excluded = Counter()
    if not config["configured"] or not config["allow_api"]:
        return [], excluded
    if not settings["api_vendors"]:
        return [], Counter(api_account=1)
    if cap is None:
        return [], Counter(api_budget_unknown=1)
    if cap <= 0:
        return [], Counter(api_budget=1)
    rows = []
    answer_min, answer_max = OUTPUT[profile["demand"]]
    # This capped textual Responses API scenario uses cumulative output, including reasoning.
    output_cap = {"low": 1000, "normal": 4000, "high": 12000}[profile["demand"]]
    for model, entry in registry.iterrows():
        if entry.provider not in settings["api_vendors"]:
            continue
        provider = entry.provider
        model_key = entry.get("catalog_model_id")
        if not isinstance(model_key, str):
            model_key = model
        issue = _api_issue(entry, model_key, profile, config["region"])
        if issue:
            excluded[issue] += 1
            continue
        info = PROVIDERS["providers"].get(provider, {})
        search = _web_search(provider, profile)
        media, issue = media_input(provider, model_key, profile)
        if issue:
            excluded[issue] += 1
            continue
        # Budget all media at the input rate, plus message overhead and provider rounding headroom.
        framing = 256 + 32 * len(profile["attachments"])
        image_estimate = media["estimate_tokens"] if media else 0
        image_upper = media["upper_tokens"] if media else 0
        found_low, found_high = search["result_tokens"] if search else (0, 0)
        input_point = profile["input_tokens"] + image_estimate + found_low
        input_limit = profile["input_bytes"] + framing + image_upper + found_high
        actual_cap = min(int(entry.max_output_tokens), output_cap)
        if (actual_cap < answer_max or input_limit + actual_cap > entry.context_tokens
                or pd.notna(entry.price_max_input_tokens) and input_limit > entry.price_max_input_tokens):
            excluded["context_limit"] += 1
            continue
        price_in, price_out = tier_prices(entry, input_limit)
        writes = info.get("cache_write")
        cache_write = writes["multiplier"] if writes and model_key.startswith(tuple(writes["model_prefixes"])) else 1.
        fees = search["fees"] if search else (0., 0.)
        upper = (input_limit * price_in * cache_write + actual_cap * price_out) / 1e6 + fees[1]
        low_in, low_out = tier_prices(entry, input_point)
        lower = (input_point * low_in + answer_min * low_out) / 1e6 + fees[0]
        if upper > cap:
            excluded["api_budget"] += 1
            continue
        rounds = 3
        # In a manually replayed transcript without cache, earlier inputs and answers re-enter the next request.
        replay_input = rounds * input_limit + (input_limit + actual_cap) * rounds * (rounds - 1) // 2
        in_replay, out_replay = tier_prices(entry, rounds * input_limit + (rounds - 1) * actual_cap)
        replay_upper = (replay_input * in_replay * cache_write + rounds * actual_cap * out_replay) / 1e6
        replay_context = rounds * (input_limit + actual_cap)
        if replay_context > entry.context_tokens or (pd.notna(entry.price_max_input_tokens)
                                                       and replay_context - actual_cap > entry.price_max_input_tokens):
            replay_upper = None
        cache_hit = None
        rate = entry.get("cached_input_usd_per_million")
        same_tier = (in_replay, out_replay) == (low_in, low_out)
        if (replay_upper and same_tier and cache_write > 1 and input_point >= 1024
                and pd.notna(rate) and 0 <= rate < in_replay):
            # Only model the first repeated visible prefix. All other tokens keep the conservative write-rate ceiling.
            reused = input_point // 128 * 128
            discount = (rounds - 1) * reused * (in_replay * cache_write - rate) / 1e6
            cache_hit = {"tokens_per_hit": reused, "upper": replay_upper - discount, "source": writes["source"]}
        reasoning = info.get("reasoning")
        media_cost = [image_estimate * low_in / 1e6, image_upper * price_in * cache_write / 1e6] if media else None
        rows.append(dict(entry_id=f"api:{model}", model=model, provider=provider, kind="api",
                         site=info.get("endpoint", entry.environment),
                         label=entry.display_name, environment=entry.environment, destination=None, cost=lower,
                         cost_upper=upper, source=entry.source, price_checked=entry.checked_on,
                         estimate={"input_tokens": [input_point, input_limit],
                                   "answer_tokens": [answer_min, answer_max], "total_output_cap": actual_cap,
                                   "reasoning": "included_in_output" if reasoning else "unverified",
                                   "source": reasoning["source"] if reasoning else entry.source,
                                   "region_source": MEDIA_RULES.get(provider, {}).get("region_source"),
                                   "media_input": media, "web_search": search,
                                   "cached": False, "cache_write_multiplier": cache_write,
                                   "attachment_cost": media_cost,
                                   "multi_turn": {"rounds": rounds, "upper": replay_upper,
                                                  "scenario": "explicit_replay_no_cache",
                                                  "attachments_replayed": bool(media), "cache_hit": cache_hit}}))
    if not rows:
        return rows, excluded
    with database(path) as db:
        _estimate(rows, profile["category"], _personal(db, registry), current_rows(db, registry),
                  None, prior_source, chinese=chinese)
    if profile["attachments"]:
        for row in rows:
            row.update(confidence="low", comparison_available=False)
    requirement = DEMAND_FLOOR[profile["demand"]] if floor is None else floor
    eligible = [row for row in rows if row["quality"] >= requirement]
    if not eligible:
        excluded["quality_floor"] += len(rows)
    return _rank(eligible, priority, pace, DEMAND_WEIGHT[profile["demand"]]), excluded


def recommend_entry(path, task, priority="Balanced", budget=None, floor=None, *, attachments=None,
                    host=None, category=None, level=None, choose=None, intent=None, output="text",
                    registry=None, prior_source=PRIOR_SOURCE, settings=None, api=True, current_model=None):
    attachments = validate_attachments([] if attachments is None else attachments)
    if not isinstance(task, str) or len(task) > 6000 or not (task.strip() or attachments and intent in TEXT_ACTIONS):
        raise ValueError("Enter one task, up to 6,000 characters.")
    if (priority not in PRIORITIES or category is not None and category not in CATEGORIES
            or level is not None and level not in OUTPUT or intent not in (None, *TEXT_ACTIONS)
            or output not in ("text", "file") or host is not None and not isinstance(host, str)
            or current_model is not None and (not isinstance(current_model, str) or len(current_model) > 100)):
        raise ValueError("Choose an available recommendation option.")
    settings = get_plan(path) if settings is None else settings
    profile = _profile(task, attachments, category, level, intent, output)
    registry = load_registry() if registry is None else registry
    blocked = pacing.blocked(path, registry) if settings["quotas"].get("rows") else {}
    blocked = {registry.at[model, "catalog_model_id"] if "catalog_model_id" in registry else model: value
               for model, value in blocked.items()}
    web, excluded = web_routes(settings, profile, host, blocked)
    quota_gaps = excluded.pop("exhausted_plans")
    if host and any(r["host"] == host for r in web):
        web = [r for r in web if r["host"] == host]
    paid = []
    config = settings["access_config"]
    billed = _verified_api_spend(path, settings["api_vendors"]) if api and config["allow_api"] else 0.
    cap = _api_cap(config, budget, billed)
    pace = None
    if api and not web:
        # V3.4 monthly pacing still leans paid picks cheaper; included entries add no spend to pace.
        pace = pacing.month_lambda(path)
        paid, failures = _api_routes(path, settings, {**profile, "input_bytes": len(task.encode("utf-8"))},
                                     registry, priority, floor, prior_source, not mostly_ascii(task), cap, pace)
        excluded.update(failures)
        if not paid:
            pace = None
    rows = web or paid
    pick = next((row for row in rows if row["entry_id"] == choose), rows[0] if rows else None)
    api_option = None
    if api and web and profile["demand"] == "high" and config["allow_api"]:
        # A feasible included entry exists. A paid option is shown beside it only with a clear, comparable gain.
        gains, _ = _api_routes(path, settings, {**profile, "input_bytes": len(task.encode("utf-8"))},
                               registry, "Best Quality", floor, prior_source, not mostly_ascii(task), cap)
        api_option = _api_gain(path, pick, gains, profile, registry, prior_source, not mostly_ascii(task))
    alts = [compare(row, pick) for row in rows if row is not pick][:3] if pick else []
    if any(item["kind"] == "unknown" for item in attachments):
        excluded["attachment_unknown"] += 1
    configured = settings["access_config"]["configured"]
    reason = ("setup" if not configured and not host else excluded.most_common(1)[0][0] if excluded
              else "no_candidates")
    return {**profile, "recommendation": pick, "vs_current": vs_current(pick, web, profile, host, current_model),
            "budget": {"manual": budget, "monthly": settings["access_config"]["api_monthly"],
                       "remaining_cap": cap},
            "quota_blocked": list(blocked.values()), "alternatives": alts, "pacing": pace,
            "api_option": api_option, "quota_gaps": quota_gaps, "excluded": dict(excluded),
            "reason_code": None if pick else reason, "configured": configured, "mode": "local" if api else "offline",
            "catalog_date": WEB["checked_on"], "catalog_stale": catalog_stale(), "catalog_version": WEB["version"]}
