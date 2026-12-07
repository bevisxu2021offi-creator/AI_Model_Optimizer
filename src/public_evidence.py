"""User-reviewed binary benchmark evidence for exact current model configurations."""
import math
from urllib.parse import urlsplit

from src.task_analyzer import CATEGORIES


def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS public_evidence (
        model_id TEXT NOT NULL, version TEXT NOT NULL, environment TEXT NOT NULL,
        category TEXT NOT NULL, source_url TEXT NOT NULL, successes INTEGER NOT NULL,
        samples INTEGER NOT NULL, lower_score REAL NOT NULL,
        PRIMARY KEY(model_id,version,environment,category,source_url)
    )""")


def save(db, registry, *, model, version, environment, category, url, successes, samples):
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username or parsed.password):
        raise ValueError("Use a public HTTPS evidence URL.")
    if model not in registry.index or registry.at[model, "version"] != version or registry.at[model, "environment"] != environment:
        raise ValueError("Evidence must match the exact model, version and execution environment.")
    if category not in CATEGORIES or not 0 <= successes <= samples or not 10 <= samples <= 1_000_000:
        raise ValueError("Provide at least ten labeled binary outcomes for a supported category.")
    p = successes / samples
    z = 1.96
    lower = (p + z*z/(2*samples) - z*math.sqrt(p*(1-p)/samples + z*z/(4*samples*samples))) / (1+z*z/samples)
    schema(db)
    db.execute("INSERT OR REPLACE INTO public_evidence VALUES(?,?,?,?,?,?,?,?)",
               (model, version, environment, category, url, successes, samples, max(0., lower)))


def current_rows(db, registry):
    schema(db)
    selected = {}
    for row in db.execute("SELECT * FROM public_evidence ORDER BY samples DESC, source_url"):
        model = row["model_id"]
        if (model in registry.index and row["version"] == registry.at[model,"version"]
                and row["environment"] == registry.at[model,"environment"]):
            selected.setdefault((row["category"], model), dict(row))
    return selected
