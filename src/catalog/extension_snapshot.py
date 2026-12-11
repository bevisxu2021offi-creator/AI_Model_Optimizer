"""Only allowlisted public catalog fields may enter the extension snapshot."""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FIELDS = ("model_id", "display_name", "provider", "context_tokens", "max_input_tokens", "max_output_tokens",
          "modalities", "price_schedule", "regions", "retirement_date", "source_url", "checked_on")
TIER_FIELDS = ("up_to_input_tokens", "input", "output", "cached_input")
SCHEDULE_FIELDS = ("effective_from", "effective_to", "currency", "region", "kind")


def _prices(schedules):
    return [{**{key: item.get(key) for key in SCHEDULE_FIELDS},
             "tiers": [{key: tier.get(key) for key in TIER_FIELDS} for tier in item["tiers"]]}
            for item in schedules if item.get("currency") == "USD"]


def public_snapshot(payload, ref):
    public_map = json.loads((ROOT / "data/benchmarks/model_map.json").read_text(encoding="utf-8"))
    models = []
    checked = []
    for model in payload["models"]:
        if model.get("verification") != "verified" or model.get("lifecycle") == "retired":
            continue
        public = {key: model.get(key) for key in FIELDS}
        public["price_schedule"] = _prices(public["price_schedule"])
        if not public["price_schedule"]:
            continue
        basis = public_map["catalog"].get(public["model_id"], {})
        if basis.get("lmarena"):
            public["benchmark"] = {"name": basis["lmarena"], "match": basis.get("lmarena_match"),
                                   "date": public_map["lmarena_publish"]}
        models.append(public)
        if public.get("checked_on"):
            checked.append(public["checked_on"])
    return {"schema": 1, "ref": ref, "checked_on": max(checked, default=None), "models": models}


def bundled_snapshot():
    folder = sorted((ROOT / "data/catalog/versions").glob("*/catalog.json"))[-1]
    return public_snapshot(json.loads(folder.read_text(encoding="utf-8")), f"bundled/{folder.parent.name}")


def active_snapshot():
    from src.catalog import store

    ref = store.active_ref()
    return public_snapshot(store.load(ref), ref)
