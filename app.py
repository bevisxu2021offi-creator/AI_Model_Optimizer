import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

from src.collectors.__main__ import PARSERS, sync
from src.collectors.base import database, files_for, store
from src.collectors.history_import import records
from src.personalization import rating_evidence
from src.usage_cost import estimated_text_cost

import pandas as pd
import streamlit as st

from src.optimizer import solve_assignment
from src.performance_estimator import category_statistics, matrices
from src.task_analyzer import CATEGORIES, analyze, difficulty

ROOT = Path(__file__).resolve().parent
DB_PATH = Path(os.environ.get("ROUTER_HISTORY_PATH", ROOT / "data/personal_history.sqlite"))
FIELDS = ["task_category", "model_used", "quality_score"]


@st.cache_data
def training_stats():
    dataset = ROOT / "data/processed/task_model_performance.csv"
    if not dataset.exists():
        return pd.read_csv(ROOT / "data/processed/training_category_statistics.csv",
                           index_col=["task_category", "model_id"])
    frame = pd.read_csv(dataset,
                        usecols=["split", "task_category", "model_id", "quality_score", "cost"])
    return category_statistics(frame[frame["split"] == "train"])


def save_ratings(rows, identifiers=None):
    timestamp = datetime.now(timezone.utc).isoformat()
    rows = list(rows)
    identifiers = identifiers or [str(uuid4()) for _ in rows]
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.executemany(
            "INSERT OR IGNORE INTO history (task_id, timestamp, task_category, model_used, quality_score) VALUES (?, ?, ?, ?, ?)",
            [(identifier, timestamp, *row) for identifier, row in zip(identifiers, rows)],
        )


st.set_page_config(page_title="Adaptive AI Model Router", layout="wide")
st.title("Adaptive AI Model Router")
st.caption("Local model assignment with budget, quality, and capacity constraints.")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
with closing(sqlite3.connect(DB_PATH)) as db, db:
    db.execute("""CREATE TABLE IF NOT EXISTS history (
        task_id TEXT PRIMARY KEY, timestamp TEXT, task_category TEXT, task_difficulty TEXT,
        model_recommended TEXT, model_used TEXT, success INTEGER, quality_score REAL,
        user_satisfaction REAL, revisions INTEGER, actual_cost REAL, completion_time REAL, feedback TEXT
    )""")
    history = pd.read_sql_query("SELECT * FROM history ORDER BY timestamp DESC", db)

stats = training_stats()
registry = pd.read_csv(ROOT / "data/model_registry.csv").set_index("model_id")
models = list(stats.index.get_level_values("model_id").unique())
with database(DB_PATH) as db:
    usage = pd.read_sql_query("SELECT * FROM usage_events ORDER BY timestamp DESC", db)
outcomes = usage[usage["quality_measurement"].isin(["observed", "user_rating"])].copy()
outcomes["model_used"] = outcomes["model_id"]
known_version = outcomes["model_id"].map(registry["version"])
mismatch = outcomes["model_version"].notna() & outcomes["model_version"].ne(known_version)
outcomes.loc[mismatch, "model_used"] = (outcomes.loc[mismatch, "model_id"]
                                        + " @ " + outcomes.loc[mismatch, "model_version"])
feedback = pd.concat([history, outcomes[["timestamp", "task_category", "model_used", "quality_score"]]],
                     ignore_index=True)
page = st.sidebar.radio("Navigation",
    ["New Task", "Overview", "AI Usage", "Models", "History", "Insights",
     "Batch Optimization", "Research", "Settings"])
st.header(page, anchor=False)
half_life = st.sidebar.number_input("Feedback half-life (days)", min_value=1, value=30)
prior = st.sidebar.number_input("Benchmark prior weight", min_value=1, value=10)
evidence = rating_evidence(feedback, half_life)
ratings = evidence.reindex(stats.index).fillna(0)
personalized = stats.assign(
    quality=(prior * stats["quality"] + ratings["total"]) / (prior + ratings["weight"]),
    personal_ratings=ratings["count"].astype(int),
)
api_index = pd.MultiIndex.from_product([CATEGORIES, registry.index], names=stats.index.names)
api_evidence = evidence.reindex(api_index)
api_ratings = api_evidence.assign(quality=api_evidence["total"] / api_evidence["weight"],
                                  personal_ratings=api_evidence["count"], samples=0, lower=float("nan"))
all_models = models + list(registry.index)
if page in {"New Task", "Batch Optimization"}:
    mode = st.radio("Routing evidence", ["RouterBench replay", "API catalog + personal ratings"], horizontal=True)
    task_text = st.text_area("Tasks, one per line" if page == "Batch Optimization" else "Task",
                             "Help me solve a probability problem.")
    replay = mode == "RouterBench replay"
    if replay:
        st.info("RouterBench replay uses 11 historical model configurations and historical task costs.")
    else:
        st.info("Enter ratings for exact API model IDs. A category rating is required for a formal assignment.")
        local_only = st.checkbox("Only recommend configurations that execute locally")
        environments = st.multiselect("Allowed API environments", registry["environment"].unique(),
                                      default=list(registry["environment"].unique()))
        reasoning_required = st.checkbox("Require a documented reasoning mode")
        if local_only:
            st.caption("All configurations in the API catalog execute on provider infrastructure.")
        estimated_in = max(1, (len(task_text.encode()) + 3) // 4)
        recent = usage.loc[usage["task_category"] == analyze(task_text)[0], "output_tokens"].dropna()
        estimated_out = max(1, int(recent.median())) if not recent.empty else 500
        tokens_in = st.number_input("Input tokens per task", min_value=1, value=estimated_in,
                                    key=f"input-{estimated_in}")
        tokens_out = st.number_input("Billed output tokens per task", min_value=1, value=estimated_out,
                                     key=f"output-{estimated_out}")
        if len(recent) >= 5:
            low, high = recent.quantile([0.25, 0.75])
            st.caption(f"Middle half of {len(recent)} recorded category outputs: {low:,.0f}–{high:,.0f} tokens.")
        st.caption("Input uses a rough UTF-8 bytes estimate. Output uses the category history median or a 500-token planning assumption.")
        unverified = api_ratings.groupby(level="model_id").quality.count()
        candidates = registry.loc[(unverified == 0) | registry["max_output_tokens"].isna(),
                                  ["provider", "environment"]].copy()
        if not candidates.empty:
            candidates["Evidence"] = ["Missing verified output limit" if pd.isna(registry.at[m, "max_output_tokens"])
                                      else "Missing outcome evidence" for m in candidates.index]
            st.write("Unverified candidates")
            st.dataframe(candidates)
        prices = (tokens_in * registry["input_usd_per_million"]
                  + tokens_out * registry["output_usd_per_million"]) / 1_000_000
        api_ratings["cost"] = prices.reindex(api_index, level="model_id")
        st.caption("Estimates apply to one uncached text request and exclude account, tool and retry charges.")
    tasks = ([line.strip() for line in task_text.splitlines() if line.strip()]
             if page == "Batch Optimization" else ([task_text.strip()] if task_text.strip() else []))
    if not 1 <= len(tasks) <= 100:
        st.warning("Enter 1 to 100 tasks.")
    else:
        categories = {}
        needs_tools = {}
        for i, task in enumerate(tasks, start=1):
            category, tools = analyze(task)
            left, right = st.columns([2, 1])
            left.write(task)
            left.caption(f"Estimated difficulty: {difficulty(task)}")
            categories[i] = right.selectbox(f"Task {i} category", CATEGORIES,
                                            index=CATEGORIES.index(category), key=f"category-{i}-{category}")
            needs_tools[i] = set(right.multiselect(f"Task {i} required tools", ["web", "file editing"],
                                                 default=tools, key=f"tools-{i}-{tuple(tools)}"))
        left, middle, right = st.columns(3)
        budget = left.number_input("Total estimated budget (USD)", min_value=0.0, value=0.01, format="%.6f")
        threshold = middle.slider("Minimum estimated quality per task", 0.0, 1.0, 0.55, 0.01)
        objective = right.selectbox("Objective", ["Minimize cost", "Maximize quality"])
        capacity = right.number_input("Maximum tasks per model", min_value=1, value=len(tasks), key=f"cap-{len(tasks)}")
        choices = models if replay else registry.index[
            (registry["context_tokens"] >= tokens_in + tokens_out)
            & (tokens_out <= registry["max_output_tokens"])
            & (tokens_in <= registry["price_max_input_tokens"].fillna(float("inf")))
            & registry["environment"].isin(environments)
            & (not local_only)
            & (registry["reasoning"].notna() if reasoning_required else True)
        ].tolist()
        unavailable = st.multiselect("Exclude unavailable configurations", choices, key=f"excluded-{mode}")
        enabled = [model for model in choices if model not in unavailable]
        robust = replay and st.checkbox("Use conservative benchmark bounds (public data only)")
        if st.button("Optimize assignments", type="primary"):
            capability = {} if replay else registry["tools"].fillna("").map(lambda x: set(x.split("|"))).to_dict()
            unsupported = [task for task, tools in needs_tools.items()
                           if tools and not any(tools <= capability.get(m, set()) for m in enabled)]
            if unsupported:
                st.warning("No configurations with verified tool access for task(s) "
                           + ", ".join(map(str, unsupported)) + ".")
            elif not enabled:
                st.error("No configuration meets the current environment, privacy, availability and token filters.")
            else:
                estimates = personalized if replay else api_ratings
                if robust:
                    estimates = stats.assign(personal_ratings=0)
                quality, lower, costs = (frame[enabled].copy() for frame in matrices(pd.Series(categories), estimates))
                for task, tools in needs_tools.items():
                    for model in enabled:
                        if not tools <= capability.get(model, set()):
                            costs.at[task, model] = float("nan")
                result = solve_assignment(categories, quality, costs, budget, threshold,
                                          dict.fromkeys(enabled, capacity),
                                          "cost" if objective == "Minimize cost" else "quality",
                                          lower if robust else None)
                if not result.assignments:
                    st.error(f"Solver status: {result.status}. Review the budget, quality floor, and capacity.")
                else:
                    st.success(f"Optimal estimated cost USD {result.cost:.6f} · Mean quality {result.expected_quality:.3f}")
                    st.caption(
                        "Each listed assignment meets the selected quality floor, estimated budget and capacity. "
                        "Scores use the evidence counts shown below."
                    )
                    rows = []
                    for task, model in result.assignments.items():
                        record = estimates.loc[(categories[task], model)]
                        rows.append({"Task": task, "Model ID": model,
                                     "Environment": "Benchmark replay" if replay else registry.at[model, "environment"],
                                     "Quality": quality.at[task, model],
                                     "Cost (USD)": costs.at[task, model], "Public samples": int(record["samples"]),
                                     "Personal ratings": int(record["personal_ratings"])})
                    st.dataframe(pd.DataFrame(rows), hide_index=True)
                    if len(tasks) == 1:
                        scores = lower if robust else quality
                        alternatives = pd.DataFrame({"Cost (USD)": costs.loc[1], "Eligibility score": scores.loc[1]})
                        alternatives = alternatives[
                            (alternatives["Cost (USD)"] <= budget)
                            & (alternatives["Eligibility score"] >= threshold)
                        ].drop(index=result.assignments[1])
                        st.write("Other feasible choices")
                        st.dataframe(alternatives.sort_values("Cost (USD)").head(3))

if page == "History":
    st.subheader("Personal History")
    if history.empty:
        st.info("Cold start · No personal ratings recorded.")
    query = st.text_input("Search ratings by category or model")
    selected_history = history[history["task_category"].fillna("").str.contains(query, case=False, regex=False)
                               | history["model_used"].fillna("").str.contains(query, case=False, regex=False)]
    st.dataframe(selected_history, hide_index=True)
    st.subheader("Import usage metadata")
    event_file = st.file_uploader("Usage CSV or JSON", type=["csv", "json"], key="usage-file")
    if event_file:
        try:
            preview = list(records(event_file.getvalue(), event_file.name.rsplit(".", 1)[-1].lower()))
            for item in preview:
                model = item.get("model_id")
                if (item.get("environment") == "OpenAI Responses API" and model in registry.index
                        and registry.at[model, "provider"] == "OpenAI"
                        and not {"actual_cost", "estimated_cost"} & item.keys()):
                    estimate = estimated_text_cost(item, registry.loc[model])
                    if estimate is not None:
                        item.update(estimated_cost=estimate, cost_measurement="estimated_current_api_rate")
            st.dataframe(pd.DataFrame(preview[:10]), hide_index=True)
            if st.button("Import usage"):
                with database(DB_PATH) as db:
                    st.success(f"Imported {store(db, 'Metadata import', preview)} events.")
        except (ValueError, TypeError, UnicodeError, OverflowError) as error:
            st.error(str(error))
    selected_history = selected_history.dropna(subset=["model_used", "quality_score"])
    if not selected_history.empty:
        rating_id = st.selectbox("Select a rating to edit or delete", selected_history["task_id"],
                                 index=None, format_func=lambda key: (
                                     selected_history.set_index("task_id").at[key, "model_used"] + " · " + key[:8]))
        if rating_id:
            with st.form("edit-rating"):
                old = float(selected_history.set_index("task_id").at[rating_id, "quality_score"])
                revised = st.slider("Revised quality rating", 0.0, 1.0, old, 0.05)
                save = st.form_submit_button("Update selected rating")
                remove = st.form_submit_button("Delete selected rating")
                if save or remove:
                    with closing(sqlite3.connect(DB_PATH)) as db, db:
                        if save:
                            db.execute("UPDATE history SET quality_score=? WHERE task_id=?", (revised, rating_id))
                        else:
                            db.execute("DELETE FROM history WHERE task_id=?", (rating_id,))
                    st.rerun()
    with st.form("feedback", clear_on_submit=True):
        category = st.selectbox("Feedback category", CATEGORIES)
        model = st.selectbox("Exact model used", all_models)
        score = st.slider("Personal quality rating", 0.0, 1.0, 0.5, 0.05)
        if st.form_submit_button("Save rating"):
            save_ratings([(category, model, score)])
            st.rerun()
    st.caption("CSV columns: task_category, model_used, quality_score.")
    upload = st.file_uploader("Import personal ratings", type="csv")
    if st.button("Import CSV", disabled=upload is None):
        try:
            frame = pd.read_csv(upload, usecols=FIELDS)[FIELDS]
            frame["quality_score"] = pd.to_numeric(frame["quality_score"], errors="coerce")
            if (frame.empty or not frame["task_category"].isin(CATEGORIES).all()
                    or not frame["model_used"].isin(all_models).all()
                    or not frame["quality_score"].between(0, 1).all()):
                raise ValueError("Use known categories, exact model IDs and scores from 0 to 1.")
        except ValueError as error:
            st.error(str(error))
        else:
            import hashlib
            signature = hashlib.sha256(upload.getvalue()).hexdigest()
            save_ratings(frame.itertuples(index=False, name=None),
                         [f"ratings:{signature}:{i}" for i in range(len(frame))])
            st.rerun()
    confirm = st.checkbox("Confirm deletion of all local ratings")
    if st.button("Delete all personal history", disabled=not confirm):
        with closing(sqlite3.connect(DB_PATH)) as db, db:
            db.execute("DELETE FROM history")
        st.rerun()

if page == "Models":
    st.subheader("Historical training estimates")
    st.dataframe(stats.reset_index(), hide_index=True)
    st.subheader("API model catalog")
    st.caption("Catalog entries require matching outcome data before they can enter the router.")
    st.dataframe(registry.reset_index(), hide_index=True)

if page == "Research":
    st.subheader("Held-out research results")
    st.dataframe(pd.read_csv(ROOT / "experiments/baseline_results.csv"), hide_index=True)
    st.dataframe(pd.read_csv(ROOT / "experiments/results.csv"), hide_index=True)
    for chart in sorted((ROOT / "experiments/figures").glob("*.png")):
        st.image(str(chart))

if page in {"Overview", "AI Usage"}:
    days = st.selectbox("Time range", [1, 7, 30, "All time"], index=1)
    dates = pd.to_datetime(usage["timestamp"], utc=True, errors="coerce", format="mixed")
    visible = usage if days == "All time" else usage[dates >= pd.Timestamp.now(tz="UTC") - pd.Timedelta(days=days)]
    if visible.empty:
        st.info("No usage in this time range. Connect a local source in Settings or import metadata in History.")
    else:
        columns = st.columns(5)
        columns[0].metric("Usage events", len(visible))
        for column, field, label, measurement in zip(
                columns[1:], ["total_tokens", "total_tokens", "actual_cost", "estimated_cost"],
                ["Reported total tokens", "Estimated tokens", "Actual cost", "Estimated cost"],
                ["measured", "estimated", None, None]):
            values = visible[field] if measurement is None else visible.loc[
                visible["token_measurement"] == measurement, field]
            value = values.sum(min_count=1)
            column.metric(label, "Unknown" if pd.isna(value) else f"{value:,.0f}" if field == "total_tokens"
                          else f"${value:,.4f}")
        st.bar_chart(visible["model_id"].fillna("Unknown").value_counts())
        st.dataframe(visible.drop(columns=["source_event_id"]), hide_index=True)

if page == "Insights":
    st.subheader("Personal outcome evidence")
    if evidence.empty:
        st.info("Record explicit outcomes in History to compare models within a category.")
    else:
        insights = evidence.assign(weighted_quality=evidence["total"] / evidence["weight"])
        range_dates = pd.to_datetime(feedback["timestamp"], utc=True, errors="coerce", format="mixed")
        st.caption(f"Feedback date range {range_dates.min():%Y-%m-%d} to {range_dates.max():%Y-%m-%d}. "
                   "Scores use dated feedback for the exact model and category. Informal ratings and sparse samples limit comparisons.")
        insights["evidence"] = insights["count"].map(lambda n: "Sparse" if n < 5 else "Descriptive")
        st.dataframe(insights.drop(columns="total").reset_index(), hide_index=True)
    comparisons = usage.dropna(subset=["model_id", "task_category"])
    if not comparisons.empty:
        profile = comparisons.groupby(["task_category", "model_id"]).agg(
            events=("event_id", "count"), retries_reported=("retry_count", "count"),
            mean_reported_retries=("retry_count", "mean"),
            billed_events=("actual_cost", "count"), mean_actual_cost=("actual_cost", "mean"),
            timed_events=("duration", "count"), mean_duration_seconds=("duration", "mean"),
        )
        st.subheader("Cost and rework evidence")
        st.caption("Counts show coverage for each metric. Reported retries measure rework activity separately from quality.")
        st.dataframe(profile.reset_index(), hide_index=True)

if page == "Settings":
    st.subheader("Local data sources")
    st.caption("Select a specific JSONL file or dedicated log folder. Only metadata is stored. "
               "Collection starts when you save the source and sync.")
    with database(DB_PATH) as db:
        sources = {row["source"]: dict(row) for row in db.execute("SELECT * FROM data_sources")}
    for name, parser in PARSERS.items():
        current = sources.get(name, {})
        with st.expander(name, expanded=True):
            location = st.text_input("Authorized log path", current.get("path", ""), key=f"{name}-path")
            enabled = st.checkbox("Enable source", bool(current.get("enabled")), key=f"{name}-enabled")
            if st.button("Save source", key=f"{name}-save"):
                candidate = Path(location).expanduser().resolve() if location.strip() else None
                if enabled and (candidate is None or not candidate.exists() or
                                candidate in {*Path.home().parents, Path.home()}):
                    st.error("Select an existing dedicated log folder or JSONL file.")
                else:
                    with database(DB_PATH) as db:
                        db.execute("INSERT INTO data_sources(source, path, enabled) VALUES (?, ?, ?) "
                                   "ON CONFLICT(source) DO UPDATE SET path=excluded.path, enabled=excluded.enabled",
                                   (name, str(candidate or ""), int(enabled)))
                    st.rerun()
            if st.button("Preview saved source", key=f"{name}-preview", disabled=not current.get("enabled")):
                try:
                    file = next(files_for(Path(current["path"])), None)
                    sample = list(parser(file.read_bytes(), file))[:10] if file else []
                    if sample:
                        st.dataframe(pd.DataFrame(sample), hide_index=True)
                    else:
                        st.info("No usage-bearing records in the first log file.")
                except (OSError, ValueError) as error:
                    st.error(str(error))
            if current.get("last_sync"):
                st.caption(f"{current['last_sync']} · {current['status']}")
    if st.button("Sync enabled sources"):
        st.write(sync(DB_PATH))
    if st.checkbox("Confirm deletion and pause of all usage sources"):
        if st.button("Delete usage metadata"):
            with database(DB_PATH) as db:
                db.execute("UPDATE data_sources SET enabled=0, last_sync=NULL, status=NULL")
                db.execute("DELETE FROM usage_events")
                st.rerun()
