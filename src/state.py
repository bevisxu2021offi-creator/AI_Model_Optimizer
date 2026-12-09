"""Data loading shared by the Streamlit pages, the quick recommender and the browser bridge.

Nothing here imports Streamlit, so it can be used and tested outside the app.
"""
from dataclasses import dataclass, field
from datetime import datetime, timezone
from uuid import uuid4

import pandas as pd

from src.catalog import store
from src.collectors.base import database
from src.config import CATEGORIES, REGISTRY_PATH, TRAINING_DATA_PATH, TRAINING_STATS_PATH
from src.decisions import migrate_decisions
from src.demo import demo_enabled
from src.model_updates.catalog import apply_verified
from src.performance_estimator import category_statistics
from src.personalization import rating_evidence
from src.public_evidence import current_rows

FEEDBACK_COLUMNS = ["timestamp", "task_category", "model_used", "quality_score"]


def load_registry():
    """The API model catalog in use, indexed by model_id: the version applied in Settings → Models and prices
    (src/catalog/store.py), or the v3.3 list until one is applied. The demo always uses the v3.3 list."""
    if demo_enabled():
        return pd.read_csv(REGISTRY_PATH).set_index("model_id")
    return store.active_registry()


def load_training_stats(demo=False):
    if demo or not TRAINING_DATA_PATH.exists():
        return pd.read_csv(TRAINING_STATS_PATH, index_col=["task_category", "model_id"])
    frame = pd.read_csv(TRAINING_DATA_PATH, usecols=["split", "task_category", "model_id", "quality_score", "cost"])
    return category_statistics(frame[frame["split"] == "train"])


def browser_feedback(db):
    """Ratings sent by the Chrome extension's /feedback endpoint."""
    return pd.read_sql_query(f"SELECT {','.join(FEEDBACK_COLUMNS)} FROM browser_feedback", db)


def personal_history(db):
    return pd.read_sql_query("SELECT * FROM history ORDER BY timestamp DESC", db)


def save_ratings(path, rows, identifiers=None):
    """Insert (category, model, score) rows into history; identical identifiers are ignored."""
    timestamp = datetime.now(timezone.utc).isoformat()
    rows = list(rows)
    identifiers = identifiers or [str(uuid4()) for _ in rows]
    with database(path) as db:
        db.executemany(
            "INSERT OR IGNORE INTO history (task_id, timestamp, task_category, model_used, quality_score) VALUES (?, ?, ?, ?, ?)",
            [(identifier, timestamp, *row) for identifier, row in zip(identifiers, rows)],
        )


def rated_outcomes(usage, registry):
    """Usage events with explicit quality. Events from another model version are labelled 'model @ version'."""
    outcomes = usage[usage["quality_measurement"].isin(["observed", "user_rating"])].copy()
    outcomes["model_used"] = outcomes["model_id"]
    known_version = outcomes["model_id"].map(registry["version"])
    mismatch = outcomes["model_version"].notna() & outcomes["model_version"].ne(known_version)
    outcomes.loc[mismatch, "model_used"] = (outcomes.loc[mismatch, "model_id"]
                                            + " @ " + outcomes.loc[mismatch, "model_version"])
    return outcomes


@dataclass
class AppState:
    history: pd.DataFrame
    usage: pd.DataFrame
    registry: pd.DataFrame
    stats: pd.DataFrame
    public_rows: dict
    feedback: pd.DataFrame
    models: list = field(default_factory=list)

    @property
    def all_models(self):
        return self.models + list(self.registry.index)


def load_state(path, stats, demo=False):
    registry = load_registry()
    with database(path) as db:
        migrate_decisions(db)
        history = personal_history(db)
        if not demo:
            registry = apply_verified(db, registry)
        usage = pd.read_sql_query("SELECT * FROM usage_events ORDER BY timestamp DESC", db)
        public_rows = {} if demo else current_rows(db, registry)
        browser = browser_feedback(db)
    outcomes = rated_outcomes(usage, registry)
    feedback = pd.concat([history, browser, outcomes[FEEDBACK_COLUMNS]], ignore_index=True)
    return AppState(history, usage, registry, stats, public_rows, feedback,
                    list(stats.index.get_level_values("model_id").unique()))


@dataclass
class Personalization:
    evidence: pd.DataFrame
    ratings: pd.DataFrame
    personalized: pd.DataFrame
    api_ratings: pd.DataFrame
    api_index: pd.MultiIndex


def personalize(state, half_life, prior):
    """Blend benchmark statistics with dated personal ratings (and public evidence for API models)."""
    stats, registry = state.stats, state.registry
    evidence = rating_evidence(state.feedback, half_life)
    ratings = evidence.reindex(stats.index).fillna(0)
    personalized = stats.assign(
        quality=(prior * stats["quality"] + ratings["total"]) / (prior + ratings["weight"]),
        personal_ratings=ratings["count"].astype(int),
    )
    api_index = pd.MultiIndex.from_product([CATEGORIES, registry.index], names=stats.index.names)
    api_evidence = evidence.reindex(api_index)
    api_ratings = api_evidence.assign(quality=api_evidence["total"] / api_evidence["weight"],
                                      personal_ratings=api_evidence["count"], samples=0, lower=float("nan"))
    for key, public in state.public_rows.items():
        if pd.isna(api_ratings.at[key, "quality"]):
            api_ratings.at[key, "quality"] = public["lower_score"]
            api_ratings.at[key, "samples"] = public["samples"]
            api_ratings.at[key, "personal_ratings"] = 0
    return Personalization(evidence, ratings, personalized, api_ratings, api_index)
