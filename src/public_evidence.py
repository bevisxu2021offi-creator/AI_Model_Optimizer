"""User-reviewed binary benchmark evidence for exact current model configurations.

The app never invents or scrapes scores. evaluation_guide() only says where each provider publishes evaluations;
a person reads them, checks that the version and environment match, and enters pass/fail counts by hand
(save) or in bulk (import_csv). Scores become a conservative Wilson lower bound.
"""
import csv
import io
import math
from urllib.parse import urlsplit

import pandas as pd

from src.task_analyzer import CATEGORIES


def schema(db):
    db.execute("""CREATE TABLE IF NOT EXISTS public_evidence (
        model_id TEXT NOT NULL, version TEXT NOT NULL, environment TEXT NOT NULL,
        category TEXT NOT NULL, source_url TEXT NOT NULL, successes INTEGER NOT NULL,
        samples INTEGER NOT NULL, lower_score REAL NOT NULL,
        PRIMARY KEY(model_id,version,environment,category,source_url)
    )""")


# Official pages where each provider publishes model or system cards with evaluation results. Each link was
# checked to respond on 2026-12-07. Third-party leaderboards are deliberately left out.
EVALUATION_SOURCES = {
    "Anthropic": "https://www.anthropic.com/system-cards",
    "OpenAI": "https://openai.com/research/index/",
    "Google": "https://deepmind.google/models/model-cards/",
    "DeepSeek": "https://huggingface.co/deepseek-ai",
    "Alibaba Cloud": "https://huggingface.co/Qwen",
    "xAI": "https://docs.grok.com/developers/models",
    "Mistral": "https://docs.mistral.ai/models/",
}
# The columns of an evidence CSV are save()'s keyword arguments.
CSV_FIELDS = ("model", "version", "environment", "category", "url", "successes", "samples")
_EVIDENCE_FIELDS = ("category", "url", "successes", "samples")


def evaluation_guide(registry):
    """One row per current catalog model: its official model page and where its provider publishes evaluations."""
    return pd.DataFrame({
        "model": registry.index,
        "name": registry["display_name"].fillna(pd.Series(registry.index, index=registry.index)).values,
        "provider": registry["provider"].values,
        "version": registry["version"].astype(str).values,
        "environment": registry["environment"].astype(str).values,
        "model_page": registry["source"].values,
        "evaluations": [EVALUATION_SOURCES.get(provider) for provider in registry["provider"]],
    })


def template_csv(registry):
    """A CSV with the exact model, version and environment filled in and no scores; rows left blank are skipped."""
    out = io.StringIO()
    writer = csv.writer(out)
    writer.writerow(CSV_FIELDS)
    for model in registry.index:
        writer.writerow([model, registry.at[model, "version"], registry.at[model, "environment"], "", "", "", ""])
    return out.getvalue()


def validate(registry, *, model, version, environment, category, url, successes, samples):
    """Return the Wilson lower bound, or raise ValueError if the evidence does not qualify."""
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
    return max(0., lower)


def _store(db, model, version, environment, category, url, successes, samples, lower):
    schema(db)
    db.execute("INSERT OR REPLACE INTO public_evidence VALUES(?,?,?,?,?,?,?,?)",
               (model, version, environment, category, url, successes, samples, lower))


def save(db, registry, *, model, version, environment, category, url, successes, samples):
    lower = validate(registry, model=model, version=version, environment=environment, category=category,
                     url=url, successes=successes, samples=samples)
    _store(db, model, version, environment, category, url, successes, samples, lower)


def import_csv(db, registry, data):
    """Import reviewed evidence rows. Every row is checked first; if any row fails, nothing is saved.

    Returns (rows saved, problems) where problems is a list of (CSV line number, English message).
    Rows whose category, url, successes and samples are all blank (the template's placeholders) are skipped.
    Importing the same file twice changes nothing: rows are keyed by model, version, environment, category and URL.
    """
    schema(db)
    text = data.decode("utf-8-sig") if isinstance(data, bytes) else data
    reader = csv.DictReader(io.StringIO(text))
    missing = [field for field in CSV_FIELDS if field not in (reader.fieldnames or [])]
    if missing:
        return 0, [(1, "CSV columns must be: " + ", ".join(CSV_FIELDS) + ".")]
    ready, problems = [], []
    for line, row in enumerate(reader, start=2):
        row = {field: (row.get(field) or "").strip() for field in CSV_FIELDS}
        if not any(row[field] for field in _EVIDENCE_FIELDS):
            continue
        try:
            successes, samples = int(row["successes"]), int(row["samples"])
        except ValueError:
            problems.append((line, "Successes and samples must be whole numbers."))
            continue
        values = dict(row, successes=successes, samples=samples)
        try:
            ready.append((values, validate(registry, **values)))
        except ValueError as problem:
            problems.append((line, str(problem)))
    if not ready and not problems:
        problems.append((1, "No evidence rows found."))
    if problems:
        return 0, problems
    for values, lower in ready:
        _store(db, **values, lower=lower)
    return len(ready), []


def current_rows(db, registry):
    schema(db)
    selected = {}
    for row in db.execute("SELECT * FROM public_evidence ORDER BY samples DESC, source_url"):
        model = row["model_id"]
        if (model in registry.index and row["version"] == registry.at[model,"version"]
                and row["environment"] == registry.at[model,"environment"]):
            selected.setdefault((row["category"], model), dict(row))
    return selected
