"""Product routing by verified entry, with rules-only web routing and optional local evidence."""
from collections import Counter
from datetime import date
import json
from pathlib import Path

import pandas as pd

from src import pacing, web_ratings
from src.attachments import PDF_TEXT, PDF_VISUAL, TEXT_ACTIONS, validate_attachments
from src.catalog.api_media import media_input, RULES as MEDIA_RULES
from src.classifier import classify_rules
from src.collectors.base import database
from src.config import CATEGORIES
from src.plan import get_plan
from src.quick_recommend import PRIOR_SOURCE, _estimate, _personal, mostly_ascii, tier_prices
from src.ranking import DEMAND_FLOOR, DEMAND_WEIGHT, PRIORITIES, compare, rank
from src.public_evidence import current_rows
from src.web_routes import WEB, arrange, catalog_stale, plan_models, vs_current, web_routes
from src.state import load_registry
from src.task_analyzer import PATTERNS, RULES, demand, difficulty, required_tools
from src.tokens import estimate_tokens

PROVIDERS = json.loads((Path(__file__).resolve().parents[1] / "data/catalog/api_providers.json").read_text(encoding="utf-8"))
OUTPUT = {"low": (80, 700), "normal": (200, 2000), "high": (400, 6000)}
ANY_REGION = "*"  # the whole-catalog comparison: a vendor's region list does not exclude it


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
    if media and region != ANY_REGION and region not in media["regions"]:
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
    ranked = rank(rows, priority, requirement, pace=pace, weight=DEMAND_WEIGHT[profile["demand"]], relax=False)["ranked"]
    if not ranked:
        excluded["quality_floor"] += len(rows)
    return ranked, excluded


def _whole_catalog(settings, registry):
    """D3: the Lab's comparison across every catalog model, through the same estimate and ranking as the home
    page: every vendor's API counts as reachable, with no monthly cap; no subscription or free entry is used."""
    config = {**settings["access_config"], "configured": True, "allow_api": True, "free_entries": [],
              "region": settings["access_config"]["region"] or ANY_REGION}
    return {**settings, "subscriptions": [], "api_vendors": sorted(set(registry["provider"])), "access_config": config}


def recommend_entry(path, task, priority="Balanced", budget=None, floor=None, *, attachments=None,
                    host=None, category=None, level=None, choose=None, intent=None, output="text",
                    registry=None, prior_source=PRIOR_SOURCE, settings=None, api=True, current_model=None,
                    limit_hits=(), whole_catalog=False):
    attachments = validate_attachments([] if attachments is None else attachments)
    if not isinstance(task, str) or len(task) > 6000 or not (task.strip() or attachments and intent in TEXT_ACTIONS):
        raise ValueError("Enter one task, up to 6,000 characters.")
    if (priority not in PRIORITIES or category is not None and category not in CATEGORIES
            or level is not None and level not in OUTPUT or intent not in (None, *TEXT_ACTIONS)
            or output not in ("text", "file") or host is not None and not isinstance(host, str)
            or current_model is not None and (not isinstance(current_model, str) or len(current_model) > 100)
            or not isinstance(limit_hits, (list, tuple)) or len(limit_hits) > 20
            or any(not isinstance(model, str) or len(model) > 100 for model in limit_hits)):
        raise ValueError("Choose an available recommendation option.")
    settings = {**(get_plan(path) if settings is None else settings), "personal": web_ratings.evidence(path)}
    profile = _profile(task, attachments, category, level, intent, output)
    registry = load_registry() if registry is None else registry
    settings = _whole_catalog(settings, registry) if whole_catalog else settings
    blocked = pacing.blocked(path, registry) if settings["quotas"].get("rows") else {}
    blocked = {registry.at[model, "catalog_model_id"] if "catalog_model_id" in registry else model: value
               for model, value in blocked.items()}
    # U19: the extension saw "limit reached" on a site for these models (model IDs only, no page text)
    blocked.update({model: {"model": model, "source": "page"} for model in limit_hits})
    web, excluded = web_routes(settings, profile, host, blocked)
    quota_gaps = excluded.pop("exhausted_plans")
    web = arrange(web, host)
    paid = []
    config = settings["access_config"]
    billed = _verified_api_spend(path, settings["api_vendors"]) if api and config["allow_api"] else 0.
    cap = (float("inf") if budget is None else budget) if whole_catalog else _api_cap(config, budget, billed)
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
    reason = excluded.most_common(1)[0][0] if excluded else "no_candidates"
    here = [row for row in web if row["host"] == host] or web
    return {**profile, "recommendation": pick, "vs_current": vs_current(pick, here, profile, host, current_model),
            "budget": {"manual": budget, "monthly": settings["access_config"]["api_monthly"],
                       "remaining_cap": cap},
            "quota_blocked": list(blocked.values()), "alternatives": alts, "pacing": pace,
            "api_option": api_option, "quota_gaps": quota_gaps, "excluded": dict(excluded),
            "reason_code": None if pick else reason, "configured": configured, "mode": "local" if api else "offline",
            "catalog_date": WEB["checked_on"], "catalog_stale": catalog_stale(), "catalog_version": WEB["version"]}
