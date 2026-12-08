"""Advanced routing (New Task) and Batch Optimization."""
import json

import pandas as pd
import streamlit as st

from src.collectors.base import database
from src.config import DEFAULT_BUDGET, DEFAULT_QUALITY_FLOOR, DEMO_QUALITY_FLOOR, DEMO_TASKS_PATH, RESEARCH_V3_DIR
from src.decision_constraints import eligible_history, latency_estimate, quotas, similar_tasks
from src.decisions import save_recommendation
from src.optimizer import solve_assignment
from src.performance_estimator import matrices
from src.task_analyzer import CATEGORIES, analyze, difficulty
from src.token_learning import learn_output
from src.i18n import error, routing_mode, t
from src.classifier import classify
from src.ml.prediction import SNAPSHOT, PromptPredictor


@st.cache_resource
def frozen_predictor():
    return PromptPredictor() if SNAPSHOT.exists() else None


def render(ctx):
    db_path = ctx.db_path
    demo = ctx.demo
    page = ctx.page
    usage = ctx.state.usage
    registry = ctx.state.registry
    stats = ctx.state.stats
    models = ctx.state.models
    public_rows = ctx.state.public_rows
    ratings = ctx.prefs.ratings
    personalized = ctx.prefs.personalized
    api_ratings = ctx.prefs.api_ratings
    api_index = ctx.prefs.api_index
    prior = ctx.prior
    predictor = frozen_predictor()
    options = ["RouterBench replay", "API catalog + personal ratings"]
    if predictor:
        options.insert(0, "RouterBench text ML")
    mode = st.radio(t("route.mode"), options, horizontal=True, format_func=routing_mode, help=t("route.mode.help"))
    use_ml = mode == "RouterBench text ML"
    replay = mode != "API catalog + personal ratings"
    batch = page == "Batch Optimization"
    key = "batch_prompt" if batch else "single_prompt"
    if demo:
        presets = json.loads(DEMO_TASKS_PATH.read_text())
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
        st.info(t("route.replay.info"))
    else:
        st.info(t("route.catalog.info"))
        local_only = st.checkbox("Only recommend configurations that execute locally")
        environments = st.multiselect("Allowed API environments", registry["environment"].unique(),
                                      default=list(registry["environment"].unique()))
        reasoning_required = st.checkbox("Require a documented reasoning mode")
        exact_effort = st.selectbox("Required exact reasoning mode",
                                    ["Any", "none", "low", "medium", "high", "xhigh", "thinking", "non-thinking"])
        deadline = st.number_input(t("route.deadline"), min_value=0.0, help=t("route.deadline.help"))
        with st.expander("Model request quotas for this batch"):
            quota_models = st.multiselect("Set remaining requests for these exact configurations", registry.index)
            quota_limits = {model: st.number_input(f"Remaining requests · {model}", min_value=0,
                                                  value=1, key=f"quota-{model}") for model in quota_models}
        if local_only:
            st.caption("All configurations in the API catalog execute on provider infrastructure.")
        estimated_in = max(1, (len(task_text.encode()) + 3) // 4)
        observed_outputs = usage[(usage["task_category"] == classify(task_text)[0])
                                 & (usage["token_measurement"] == "measured")
                                 & usage["output_tokens"].notna()]
        recent = observed_outputs["output_tokens"]
        model_outputs = observed_outputs.groupby("model_id")["output_tokens"].agg(["count", "median"])
        per_model = model_outputs.loc[model_outputs["count"] >= 5, "median"].round().clip(lower=1).copy()
        train_local = not demo and not batch and st.checkbox("Use validated output-token regression from linked local records")
        if train_local:
            with database(db_path) as db:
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
        st.warning(error("Enter 1 to 100 tasks."))
    else:
        categories = {}
        needs_tools = {}
        _, ml_quality, ml_cost = predictor.predict(tasks) if use_ml else (None, None, None)
        for i, task in enumerate(tasks, start=1):
            # classify() decides the task type; the ML model only supplies quality and cost estimates.
            category, tools = classify(task)[0], analyze(task)[1]
            left, right = st.columns([2, 1])
            left.write(task)
            left.caption(f"Estimated difficulty: {difficulty(task)}")
            categories[i] = right.selectbox(f"Task {i} category", CATEGORIES,
                                            index=CATEGORIES.index(category), key=f"category-{i}-{category}")
            needs_tools[i] = set(right.multiselect(f"Task {i} required tools", ["web", "file editing"],
                                                 default=tools, key=f"tools-{i}-{tuple(tools)}"))
        left, middle, right = st.columns(3)
        budget = left.number_input("Total estimated budget (USD)", min_value=0.0, value=DEFAULT_BUDGET, format="%.6f")
        threshold = middle.slider("Minimum estimated quality per task", 0.0, 1.0, DEMO_QUALITY_FLOOR if demo else DEFAULT_QUALITY_FLOOR, 0.01)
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
        robust_cost = use_ml and (RESEARCH_V3_DIR / "robustness.json").exists() and st.checkbox("Reserve for historical cost uncertainty")
        if not demo and not batch:
            with database(db_path) as db:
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
                        margin = json.loads((RESEARCH_V3_DIR / "robustness.json").read_text())["cost_margin"]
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
                    with database(db_path) as db:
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
                        alternatives = pd.DataFrame({"Cost (USD)": costs.loc[1], t("route.score"): scores.loc[1]})
                        alternatives = alternatives[
                            (alternatives["Cost (USD)"] <= budget)
                            & (alternatives[t("route.score")] >= threshold)
                        ].drop(index=result.assignments[1])
                        st.write("Other feasible choices")
                        st.caption(t("route.score.help"))
                        st.dataframe(alternatives.sort_values("Cost (USD)").head(3))
