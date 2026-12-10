"""Write shared/plan_tiers.json: for each web plan with several mapped models, each model's public-benchmark
prior by task category and its API list price, plus the demand floors. Python and the extension read the same file.

    python scripts/plan_tiers.py          # rewrite from the newest bundled catalog
    python scripts/plan_tiers.py --check  # exit 1 if it is out of date (tests run this)

The API price is a proxy for the model's class inside a plan (a lighter model uses less of the plan's allowance).
The web product may run a different configuration than the API, so this only orders models within one plan; it
never supports a quality claim between entries.
"""
from datetime import date
import json
from pathlib import Path
import sys
import tempfile

ROOT = Path(__file__).resolve().parents[1]
TARGET = ROOT / "shared/plan_tiers.json"
sys.path.insert(0, str(ROOT))


def render():
    from src.access import plans
    from src.catalog import store
    from src.collectors.base import database
    from src.config import CATEGORIES
    from src.public_evidence import current_rows
    from src.quick_recommend import DEMAND_FLOOR, PRIOR_SOURCE, _estimate, _personal

    folder = sorted((ROOT / "data/catalog/versions").glob("*/catalog.json"))[-1].parent.name
    registry = store.registry_frame(store.load(f"bundled/{folder}"), date.fromisoformat(folder))
    ids = registry["catalog_model_id"] if "catalog_model_id" in registry else None
    index = {str(ids[model]) if ids is not None else model: model for model in registry.index}
    with tempfile.TemporaryDirectory() as temp, database(Path(temp) / "empty.sqlite") as db:
        personal, published = _personal(db, registry), current_rows(db, registry)
    out = {}
    for plan, info in plans().items():
        models = [mapping["model"] for mapping in info["models"]]
        if len(models) < 2 or any(model not in index for model in models):
            continue
        out[plan] = {}
        for category in CATEGORIES:
            rows = [dict(model=index[model], cost=1.) for model in models]
            _estimate(rows, category, personal, published, None, PRIOR_SOURCE)
            if any(row["prior_basis"][0]["source"] == "price" for row in rows):
                continue   # no public benchmark for one of the models: no ordering for this category
            out[plan][category] = {model: {"prior": round(row["prior"], 4), "half_width": round(row["half_width"], 4),
                                           "price": float(registry.at[index[model], "output_usd_per_million"])}
                                   for model, row in zip(models, rows, strict=True)}
    payload = {"version": 1, "catalog": f"bundled/{folder}", "prior_source": PRIOR_SOURCE,
               "floors": {"low": DEMAND_FLOOR["low"], "normal": DEMAND_FLOOR["normal"]}, "plans": out}
    return json.dumps(payload, ensure_ascii=False, indent=1, sort_keys=True) + "\n"


if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(0 if TARGET.exists() and TARGET.read_text(encoding="utf-8") == render() else 1)
    TARGET.write_text(render(), encoding="utf-8")
    print("wrote", TARGET.relative_to(ROOT))
