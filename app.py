import json
import os
import sqlite3
from contextlib import closing
from datetime import date, datetime, timezone
from pathlib import Path
from uuid import uuid4

from src.collectors.__main__ import PARSERS, sync
from src.decision_constraints import eligible_history, latency_estimate, quotas, similar_tasks
from src.privacy import delete_usage
from src.product_ui import cached_bridge, connect_browser, launch_demo, onboarding, onboarding_done, recommend_page, usage_page
from src.browser_pairing import clear_pairing, pairing
from src.public_evidence import current_rows, save as save_public_evidence
from src.decisions import link_execution, migrate_decisions, save_recommendation
from src.config import DEMO_PORT
from src.paths import history_path, pop_migration_notice
from src.demo import DEMO_PATH, demo_enabled, reset_demo, sample_usage
from src.ml.prediction import SNAPSHOT, PromptPredictor
from src.model_updates.catalog import apply_verified, check_all as check_catalog, schedule
from src.collectors.base import database, files_for, store
from src.collectors.history_import import records
from src.personalization import rating_evidence
from src.token_learning import learn_output
from src.usage_cost import estimated_text_cost

import pandas as pd
import streamlit as st

from src.optimizer import solve_assignment
from src.performance_estimator import category_statistics, matrices
from src.task_analyzer import CATEGORIES, analyze, difficulty

ROOT = Path(__file__).resolve().parent
DEMO = demo_enabled()
DB_PATH = DEMO_PATH if DEMO else history_path()
FIELDS = ["task_category", "model_used", "quality_score"]


@st.cache_data
def training_stats():
    dataset = ROOT / "data/processed/task_model_performance.csv"
    if DEMO or not dataset.exists():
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


@st.cache_resource
def frozen_predictor():
    return PromptPredictor() if SNAPSHOT.exists() else None


st.set_page_config(page_title="AI Optimizer", layout="wide")
st.title("AI Optimizer")
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
if DEMO:
    if DEMO_PATH.is_symlink():
        st.error("Use a regular, isolated demo database.")
        st.stop()
    if not DEMO_PATH.exists():
        sample_usage(DEMO_PATH)
    st.info("Classroom demo · Synthetic usage and feedback. Public benchmark predictions run locally.")
    if st.sidebar.button("Reset Demo"):
        reset_demo()
        for key in list(st.session_state):
            del st.session_state[key]
        st.rerun()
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
    migrate_decisions(db)
    if not DEMO:
        registry = apply_verified(db, registry)
    usage = pd.read_sql_query("SELECT * FROM usage_events ORDER BY timestamp DESC", db)
    public_rows = {} if DEMO else current_rows(db, registry)
    browser_feedback = (pd.read_sql_query("SELECT * FROM browser_feedback", db)
                        if db.execute("SELECT 1 FROM sqlite_master WHERE name='browser_feedback'").fetchone()
                        else pd.DataFrame(columns=["timestamp","task_category","model_used","quality_score"]))
outcomes = usage[usage["quality_measurement"].isin(["observed", "user_rating"])].copy()
outcomes["model_used"] = outcomes["model_id"]
known_version = outcomes["model_id"].map(registry["version"])
mismatch = outcomes["model_version"].notna() & outcomes["model_version"].ne(known_version)
outcomes.loc[mismatch, "model_used"] = (outcomes.loc[mismatch, "model_id"]
                                        + " @ " + outcomes.loc[mismatch, "model_version"])
feedback = pd.concat([history, browser_feedback, outcomes[["timestamp", "task_category", "model_used", "quality_score"]]],
                     ignore_index=True)
if not DEMO:
    legacy = pop_migration_notice(DB_PATH)
    if legacy:
        st.sidebar.info(f"Your history was copied from {legacy} to {DB_PATH}. The old file was kept.")
    config = pairing(DB_PATH)
    if config:
        try:
            cached_bridge(DB_PATH).start(config)
        except OSError:
            st.sidebar.warning("Browser bridge port is busy. Close the standalone bridge, then reload.")
    section = st.sidebar.radio("Navigation", ["Recommend", "My Usage", "Models", "Settings", "More"])
    if section == "More":
        page = st.sidebar.radio("More tools", ["Advanced routing", "Batch Optimization", "History", "Insights", "Research"])
        if st.sidebar.button("Launch offline Demo"):
            launch_demo()
            st.sidebar.link_button("Open Demo", f"http://127.0.0.1:{DEMO_PORT}/")
        if page == "Advanced routing":
            page = "New Task"
    else:
        page = section
else:
    guided_steps = [
        ("View synthetic usage and run sample collectors.", "AI Usage"),
        ("Load the coding preset and request a recommendation.", "Recommend"),
        ("Review the model, evidence and estimated cost.", "Recommend"),
        ("Load the batch preset and compare the result under a smaller budget.", "Batch Optimization"),
        ("Open Record result and save a simulated model rating.", "Recommend"),
        ("Review the held-out research results.", "Research"),
    ]

    def set_demo_step(index):
        st.session_state.guided_step = index
        st.session_state.demo_page = guided_steps[index][1]

    page = st.sidebar.radio(
        "Navigation", ["AI Usage", "Recommend", "New Task", "Batch Optimization", "History", "Research"],
        key="demo_page",
    )
    with st.sidebar.expander("Guided demo", expanded=True):
        step = st.session_state.get("guided_step")
        if step is None:
            st.button("Start Guided Demo", on_click=set_demo_step, args=(0,))
        else:
            st.caption(f"Step {step + 1} of {len(guided_steps)}")
            st.write(guided_steps[step][0])
            previous, next_step = st.columns(2)
            previous.button("Previous", on_click=set_demo_step, args=(step - 1,), disabled=step == 0)
            next_step.button("Next", on_click=set_demo_step, args=(step + 1,),
                             disabled=step == len(guided_steps) - 1)
            st.button("Restart guide", on_click=set_demo_step, args=(0,))
st.header(page if page != "New Task" or DEMO else "Advanced routing", anchor=False)
with st.sidebar.expander("Learning preferences"):
    half_life = st.number_input("Feedback half-life (days)", min_value=1, value=30)
    prior = st.number_input("Benchmark prior weight", min_value=1, value=10)
if page == "Recommend":
    if not DEMO and not onboarding_done(DB_PATH):
        onboarding(DB_PATH)
    else:
        recommend_page(DB_PATH, DEMO)
if page == "My Usage":
    usage_page(usage)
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
for key, public in public_rows.items():
    if pd.isna(api_ratings.at[key, "quality"]):
        api_ratings.at[key, "quality"] = public["lower_score"]
        api_ratings.at[key, "samples"] = public["samples"]
        api_ratings.at[key, "personal_ratings"] = 0
all_models = models + list(registry.index)
if page in {"New Task", "Batch Optimization"}:
    predictor = frozen_predictor()
    options = ["RouterBench replay", "API catalog + personal ratings"]
    if predictor:
        options.insert(0, "RouterBench text ML")
    mode = st.radio("Routing evidence", options, horizontal=True)
    use_ml = mode == "RouterBench text ML"
    replay = mode != "API catalog + personal ratings"
    batch = page == "Batch Optimization"
    key = "batch_prompt" if batch else "single_prompt"
    if DEMO:
        presets = json.loads((ROOT / "demo/tasks.json").read_text())
        if batch:
            if st.button("Load batch preset"):
                st.session_state[key] = presets["Batch"]
        else:
            preset = st.selectbox("Demo task", list(presets)[:-1], index=1)
            if st.button("Load task preset"):
                st.session_state[key] = presets[preset]
    task_text = st.text_area("Tasks, one per line" if batch else "Task",
                             "Help me solve a probability problem.", key=key)
    if replay:
        st.info("RouterBench replay uses 11 historical model configurations and historical task costs.")
    else:
        st.info("Formal assignments use exact-model personal ratings or reviewed public binary outcome evidence.")
        local_only = st.checkbox("Only recommend configurations that execute locally")
        environments = st.multiselect("Allowed API environments", registry["environment"].unique(),
                                      default=list(registry["environment"].unique()))
        reasoning_required = st.checkbox("Require a documented reasoning mode")
        exact_effort = st.selectbox("Required exact reasoning mode",
                                    ["Any", "none", "low", "medium", "high", "xhigh", "thinking", "non-thinking"])
        deadline = st.number_input("Maximum p90 call duration (seconds, 0 = no limit)", min_value=0.0)
        with st.expander("Model request quotas for this batch"):
            quota_models = st.multiselect("Set remaining requests for these exact configurations", registry.index)
            quota_limits = {model: st.number_input(f"Remaining requests · {model}", min_value=0,
                                                  value=1, key=f"quota-{model}") for model in quota_models}
        if local_only:
            st.caption("All configurations in the API catalog execute on provider infrastructure.")
        estimated_in = max(1, (len(task_text.encode()) + 3) // 4)
        observed_outputs = usage[(usage["task_category"] == analyze(task_text)[0])
                                 & (usage["token_measurement"] == "measured")
                                 & usage["output_tokens"].notna()]
        recent = observed_outputs["output_tokens"]
        model_outputs = observed_outputs.groupby("model_id")["output_tokens"].agg(["count", "median"])
        per_model = model_outputs.loc[model_outputs["count"] >= 5, "median"].round().clip(lower=1).copy()
        train_local = not DEMO and not batch and st.checkbox("Use validated output-token regression from linked local records")
        if train_local:
            with database(DB_PATH) as db:
                lengths = pd.read_sql_query("SELECT task_id,prompt_length FROM tasks", db)
            joined = observed_outputs.merge(lengths, on="task_id")
            improvements = []
            for model, model_rows in joined.groupby("model_id"):
                if model not in registry.index:
                    continue
                match = model_rows[model_rows.environment.eq(registry.at[model, "environment"])]
                version = registry.at[model, "version"]
                match = match[match.model_version.isna() | match.model_version.eq(version)]
                if exact_effort != "Any":
                    match = match[match.reasoning_mode.eq(exact_effort)]
                trained = learn_output(match, len(task_text))
                if trained:
                    point, n_train, n_val, mae, baseline = trained
                    per_model.loc[model] = point
                    improvements.append(f"{model}: {point} tokens, validation MAE {mae:.0f} vs median {baseline:.0f} "
                                        f"({n_train} training / {n_val} validation tasks)")
            if improvements:
                st.caption(" · ".join(improvements))
            else:
                st.caption("No output regression has enough measured history and a lower validation error than its median.")
        use_model_history = st.checkbox("Use model-specific output estimates when supported by five measured calls",
                                        value=True)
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
        planning_output = (per_model.reindex(registry.index).fillna(tokens_out) if use_model_history
                           else pd.Series(tokens_out, index=registry.index))
        prices = (tokens_in * registry["input_usd_per_million"]
                  + planning_output * registry["output_usd_per_million"]) / 1_000_000
        api_ratings["cost"] = prices.reindex(api_index, level="model_id")
        st.caption("Estimates apply to one uncached text request and exclude account, tool and retry charges.")
    tasks = ([line.strip() for line in task_text.splitlines() if line.strip()]
             if page == "Batch Optimization" else ([task_text.strip()] if task_text.strip() else []))
    if not 1 <= len(tasks) <= 100:
        st.warning("Enter 1 to 100 tasks.")
    else:
        categories = {}
        needs_tools = {}
        ml_categories, ml_quality, ml_cost = predictor.predict(tasks) if use_ml else (None, None, None)
        for i, task in enumerate(tasks, start=1):
            category, tools = analyze(task)
            if use_ml:
                category = str(ml_categories[i - 1])
            left, right = st.columns([2, 1])
            left.write(task)
            left.caption(f"Estimated difficulty: {difficulty(task)}")
            categories[i] = right.selectbox(f"Task {i} category", CATEGORIES,
                                            index=CATEGORIES.index(category), key=f"category-{i}-{category}")
            needs_tools[i] = set(right.multiselect(f"Task {i} required tools", ["web", "file editing"],
                                                 default=tools, key=f"tools-{i}-{tuple(tools)}"))
        left, middle, right = st.columns(3)
        budget = left.number_input("Total estimated budget (USD)", min_value=0.0, value=0.01, format="%.6f")
        threshold = middle.slider("Minimum estimated quality per task", 0.0, 1.0, 0.10 if DEMO else 0.55, 0.01)
        objective = right.selectbox("Objective", ["Minimize cost", "Maximize quality"])
        capacity = right.number_input("Maximum tasks per model", min_value=1, value=len(tasks), key=f"cap-{len(tasks)}")
        choices = models if replay else registry.index[
            (registry["context_tokens"] >= tokens_in + planning_output)
            & (planning_output <= registry["max_output_tokens"])
            & (tokens_in <= registry["price_max_input_tokens"].fillna(float("inf")))
            & registry["environment"].isin(environments)
            & (not local_only)
            & (registry["reasoning"].notna() if reasoning_required else True)
        ].tolist()
        unavailable = st.multiselect("Exclude unavailable configurations", choices, key=f"excluded-{mode}")
        enabled = [model for model in choices if model not in unavailable]
        robust = replay and not use_ml and st.checkbox("Use conservative benchmark bounds (public data only)")
        robust_cost = use_ml and (ROOT / "experiments/v3/robustness.json").exists() and st.checkbox("Reserve for historical cost uncertainty")
        if not DEMO and not batch:
            with database(DB_PATH) as db:
                archive = pd.read_sql_query(
                    "SELECT t.task_id,t.category,t.prompt_length,t.created_at,u.model_id AS actual_model,"
                    "u.quality_score,u.duration FROM tasks t JOIN usage_events u USING(task_id)", db)
            matches = similar_tasks(len(tasks[0]), categories[1], archive)
            if not matches.empty:
                with st.expander("Similar completed tasks"):
                    st.caption("Same category, then closest prompt length. Recorded outcomes belong to the actual model.")
                    st.dataframe(matches.drop(columns=["length_distance"]), hide_index=True)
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
                if use_ml:
                    quality = pd.DataFrame(ml_quality, index=categories, columns=predictor.models, dtype=float)[enabled]
                    costs = pd.DataFrame(ml_cost, index=categories, columns=predictor.models)[enabled]
                    for task, category in categories.items():
                        history_here = ratings.loc[category].reindex(enabled).fillna(0)
                        quality.loc[task] = ((prior * quality.loc[task] + history_here["total"])
                                             / (prior + history_here["weight"]))
                    if robust_cost:
                        margin = json.loads((ROOT / "experiments/v3/robustness.json").read_text())["cost_margin"]
                        costs = costs.add(pd.Series(margin).reindex(enabled), axis=1)
                for task, tools in needs_tools.items():
                    for model in enabled:
                        blocked = not tools <= capability.get(model, set())
                        if not replay:
                            version = registry.at[model, "version"]
                            if exact_effort != "Any":
                                supported = str(registry.at[model, "reasoning"]).split("/")
                                blocked |= exact_effort not in supported
                                specific = eligible_history(usage, categories[task],
                                                            registry.at[model, "environment"], exact_effort)
                                labels = specific[specific.model_id.eq(model)
                                                  & (specific.model_version.isna() | specific.model_version.eq(version))
                                                  & specific.quality_measurement.isin(["user_rating", "observed"])]
                                quality.at[task, model] = labels.quality_score.mean()
                            if deadline:
                                observed = eligible_history(usage, categories[task], registry.at[model, "environment"],
                                                            None if exact_effort == "Any" else exact_effort)
                                model_history = observed[observed.model_id.eq(model)
                                    & (observed.model_version.isna() | observed.model_version.eq(version))]
                                latency = latency_estimate(model_history)
                                blocked |= latency is None or latency > deadline
                        if blocked:
                            costs.at[task, model] = float("nan")
                result = solve_assignment(categories, quality, costs, budget, threshold,
                                          quotas(dict.fromkeys(enabled, capacity), {} if replay else quota_limits),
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
                                     "Reasoning options": None if replay else (registry.at[model, "reasoning"]
                                                          if exact_effort == "Any" else exact_effort),
                                     "Quality": quality.at[task, model],
                                     "Cost (USD)": costs.at[task, model], "Public samples": int(record["samples"]),
                                     "Personal ratings": int(record["personal_ratings"]),
                                     "Public source": (None if replay or int(record["personal_ratings"])
                                                       else public_rows.get((categories[task], model), {}).get("source_url"))})
                    with database(DB_PATH) as db:
                        for row in rows:
                            task = row["Task"]
                            model = row["Model ID"]
                            row["Task ID"] = save_recommendation(
                                db, categories[task], difficulty(tasks[task-1]), len(tasks[task-1]),
                                model, row["Cost (USD)"], row["Quality"], row["Environment"],
                                None if replay or exact_effort == "Any" else exact_effort)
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
    with database(DB_PATH) as db:
        recommendation_log = pd.read_sql_query(
            "SELECT r.task_id,r.recommended_model,r.estimated_quality,t.category "
            "FROM recommendations r JOIN tasks t USING(task_id) ORDER BY r.created_at DESC LIMIT 100", db)
    if not recommendation_log.empty:
        st.dataframe(recommendation_log, hide_index=True)
    pending = usage[usage["task_id"].isna()]
    if not recommendation_log.empty and not pending.empty:
        with st.form("link-usage"):
            task_id = st.selectbox("Task to link", recommendation_log.task_id)
            event_id = st.selectbox("Usage event to link", pending.event_id)
            if st.form_submit_button("Link observed usage"):
                with database(DB_PATH) as db:
                    link_execution(db, int(event_id), task_id)
                st.rerun()
    linked = usage[usage["task_id"].notna() & usage["model_id"].notna()
                   & usage["task_id"].isin(recommendation_log.task_id)]
    if not linked.empty:
        with st.form("observed-result"):
            event = st.selectbox("Score a linked execution", linked.event_id,
                                 format_func=lambda event: f"{event} · {linked.set_index('event_id').at[event, 'model_id']}")
            observed_score = st.slider("Execution quality rating", 0.0, 1.0, 0.5, 0.05)
            if st.form_submit_button("Save execution feedback"):
                actual = linked.set_index("event_id").loc[event]
                category = recommendation_log.set_index("task_id").at[actual.task_id, "category"]
                with database(DB_PATH) as db:
                    db.execute("UPDATE usage_events SET quality_score=?, quality_measurement='user_rating', "
                               "task_category=COALESCE(task_category,?) WHERE event_id=?",
                               (observed_score, category, int(event)))
                st.rerun()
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
    release = ROOT / "experiments/v3"
    if (release / "routing.csv").exists() and (release / "robustness.json").exists():
        st.dataframe(pd.read_csv(release / "classification.csv"), hide_index=True)
        metrics = pd.read_csv(release / "prediction_metrics.csv")
        st.dataframe(metrics[metrics.category == "all"], hide_index=True)
        routing = pd.read_csv(release / "routing.csv")
        st.dataframe(routing.groupby(["method"], as_index=False).agg(
            feasibility=("feasible","mean"), observed_quality=("actual_quality","mean"),
            observed_budget_violation=("budget_violation","mean")), hide_index=True)
        for chart in sorted(release.glob("*.png")):
            st.image(str(chart))
    closure = release / "closure_ablation.csv"
    if closure.exists():
        st.subheader("Supplementary partial-feedback ablation")
        extra = pd.read_csv(closure)
        st.dataframe(extra.groupby("method", as_index=False).agg(
            feasible_batches=("feasible", "sum"), simulated_quality=("simulated_quality", "mean")),
            hide_index=True)
    st.subheader("V2 comparison")
    st.dataframe(pd.read_csv(ROOT / "experiments/baseline_results.csv"), hide_index=True)
    st.dataframe(pd.read_csv(ROOT / "experiments/results.csv"), hide_index=True)
    for chart in sorted((ROOT / "experiments/figures").glob("*.png")):
        st.image(str(chart))

if page in {"Overview", "AI Usage"}:
    if DEMO and st.button("Run Sample Collectors"):
        st.write(f"Imported {sample_usage(DB_PATH)} new sample events.")
        with database(DB_PATH) as db:
            usage = pd.read_sql_query("SELECT * FROM usage_events ORDER BY timestamp DESC", db)
    days = st.selectbox("Time range", [1, 7, 30, "All time"], index=3 if DEMO else 1)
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

if page == "Settings" and DEMO:
    st.info("Live log sources are disabled in Demo Mode.")

if page == "Settings" and not DEMO:
    st.subheader("Connected AI tools")
    with st.expander("Connect Browser", expanded=True):
        connect_browser(DB_PATH)
    st.subheader("Model catalog updates")
    st.caption("Checks five entries on official OpenAI, Google, Anthropic and DeepSeek pages. Other entries are maintained manually.")
    with database(DB_PATH) as db:
        cadence = schedule(db)
    options = ["Off", "Daily", "Weekly"]
    planned = st.selectbox("Background catalog check", options, index=options.index(cadence))
    if st.button("Save update schedule"):
        with database(DB_PATH) as db:
            schedule(db, planned)
        st.success("Saved. Scheduled checks run when the optional macOS background sync is enabled.")
    if st.button("Check public catalog now"):
        with database(DB_PATH) as db:
            st.write(check_catalog(db))
    with st.expander("Add reviewed public quality evidence"):
        st.caption("Enter comparable binary pass/fail results for an exact configuration. The app uses a conservative Wilson score when personal evidence is unavailable.")
        model = st.selectbox("Evidence model", registry.index)
        version = st.text_input("Version reported in the evaluation", str(registry.at[model, "version"]),
                                key=f"public-version-{model}")
        environment = st.text_input("Environment reported in the evaluation", str(registry.at[model, "environment"]),
                                    key=f"public-environment-{model}")
        category = st.selectbox("Evaluated category", CATEGORIES, key="public-evidence-category")
        url = st.text_input("Public benchmark results URL")
        samples = st.number_input("Binary outcomes", min_value=10, max_value=1_000_000, value=10)
        successes = st.number_input("Successful outcomes", min_value=0, max_value=samples)
        reviewed = st.checkbox("I checked the source, exact configuration and outcome definition")
        if st.button("Save reviewed evidence", disabled=not reviewed):
            try:
                with database(DB_PATH) as db:
                    save_public_evidence(db, registry, model=model, version=version, environment=environment,
                                         category=category, url=url, successes=successes, samples=samples)
            except ValueError as error:
                st.error(str(error))
            else:
                st.rerun()
        if public_rows:
            st.dataframe(pd.DataFrame(public_rows.values()), hide_index=True)
    with database(DB_PATH) as db:
        st.dataframe(pd.read_sql_query("SELECT checked_at, model_id, status FROM catalog_checks "
                                      "ORDER BY id DESC LIMIT 10", db), hide_index=True)
    st.subheader("Local data sources")
    st.caption("Select a specific JSONL file or dedicated log folder. Only metadata is stored. "
               "Collection starts when you save the source and sync.")
    with database(DB_PATH) as db:
        sources = {row["source"]: dict(row) for row in db.execute("SELECT * FROM data_sources")}
        learning = dict(db.execute("SELECT source, task_learning FROM source_options"))
    for name, parser in PARSERS.items():
        current = sources.get(name, {})
        with st.expander(name, expanded=False):
            location = st.text_input("Authorized log path", current.get("path", ""), key=f"{name}-path")
            enabled = st.checkbox("Enable source", bool(current.get("enabled")), key=f"{name}-enabled")
            feature_opt_in = st.checkbox("Analyze task text locally and retain derived features",
                                         bool(learning.get(name)), key=f"{name}-learn")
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
                        db.execute("INSERT OR REPLACE INTO source_options VALUES (?, ?)",
                                   (name, int(feature_opt_in)))
                        if feature_opt_in != bool(learning.get(name)):
                            db.execute("DELETE FROM log_cursors WHERE source=?", (name,))
                    st.rerun()
            if st.button("Preview saved source", key=f"{name}-preview", disabled=not current.get("enabled")):
                try:
                    file = next(files_for(Path(current["path"])), None)
                    sample = list(parser(file.read_bytes(), file, {}, bool(learning.get(name))))[:10] if file else []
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
    if st.button("Rebuild enabled source cursors"):
        with database(DB_PATH) as db:
            db.execute("DELETE FROM log_cursors WHERE source IN (SELECT source FROM data_sources WHERE enabled=1)")
        st.success("Cursors cleared. Deleted event IDs remain blocked.")
    if not usage.empty:
        st.download_button("Export usage metadata", usage.to_csv(index=False), "ai-usage.csv", "text/csv")
        with st.form("delete-usage-slice"):
            selected_source = st.selectbox("Usage source to delete", ["All", *sorted(usage.source.unique())])
            event_id = st.selectbox("Delete only this event (optional)", [None, *usage.event_id])
            use_dates = st.checkbox("Restrict to a UTC date range")
            date_range = st.date_input("UTC date range (both endpoints included)", value=(date.today(), date.today()))
            confirm_slice = st.checkbox("Confirm deletion of the selected usage")
            if st.form_submit_button("Delete selected usage") and confirm_slice:
                if use_dates and len(date_range) != 2:
                    st.error("Select both date endpoints.")
                else:
                    try:
                        with database(DB_PATH) as db:
                            delete_usage(db, None if selected_source == "All" else selected_source,
                                         None if event_id is None else int(event_id),
                                         *(date_range if use_dates else (None, None)))
                    except ValueError as error:
                        st.error(str(error))
                    else:
                        st.rerun()
    if st.checkbox("Confirm deletion and pause of all usage sources"):
        if st.button("Delete usage metadata"):
            cached_bridge(DB_PATH).stop()
            clear_pairing(DB_PATH)
            with database(DB_PATH) as db:
                db.execute("UPDATE data_sources SET enabled=0, last_sync=NULL, status=NULL")
                db.execute("DELETE FROM usage_events")
                if db.execute("SELECT 1 FROM sqlite_master WHERE name='browser_feedback'").fetchone():
                    db.execute("DELETE FROM browser_feedback")
                st.rerun()
