import os
import sqlite3
from contextlib import closing
from datetime import datetime, timezone
from pathlib import Path
from uuid import uuid4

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


def save_ratings(rows):
    timestamp = datetime.now(timezone.utc).isoformat()
    with closing(sqlite3.connect(DB_PATH)) as db, db:
        db.executemany(
            "INSERT INTO history (task_id, timestamp, task_category, model_used, quality_score) VALUES (?, ?, ?, ?, ?)",
            [(str(uuid4()), timestamp, *row) for row in rows],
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
ratings = history[history["quality_score"].between(0, 1)].groupby(
    ["task_category", "model_used"]
)["quality_score"].agg(["count", "sum"]).reindex(stats.index).fillna(0)
personalized = stats.assign(
    quality=(100 * stats["quality"] + ratings["sum"]) / (100 + ratings["count"]),
    personal_ratings=ratings["count"].astype(int),
)

api_index = pd.MultiIndex.from_product([CATEGORIES, registry.index], names=stats.index.names)
api_ratings = history[history["quality_score"].between(0, 1)].groupby(
    ["task_category", "model_used"]
)["quality_score"].agg(quality="mean", personal_ratings="count").reindex(api_index)
api_ratings = api_ratings.assign(samples=0, lower=float("nan"))
all_models = models + list(registry.index)

router, personal, compare, research = st.tabs(["AI Router", "Personal History", "Model Comparison", "Research"])
with router:
    mode = st.radio("Routing evidence", ["RouterBench replay", "API catalog + personal ratings"], horizontal=True)
    replay = mode == "RouterBench replay"
    if replay:
        st.info("RouterBench replay uses 11 historical model configurations and historical task costs.")
    else:
        st.info("Enter your ratings for exact API model IDs. Catalog entries without a rating in the task category are ineligible.")
        tokens_in = st.number_input("Input tokens per task", min_value=1, value=1000)
        tokens_out = st.number_input("Billed output tokens per task", min_value=1, value=500)
        prices = (tokens_in * registry["input_usd_per_million"]
                  + tokens_out * registry["output_usd_per_million"]) / 1_000_000
        api_ratings["cost"] = prices.reindex(api_index, level="model_id")
        st.caption("Costs model standard text rates. Account access and tool fees are outside this estimate.")
    task_text = st.text_area("Tasks, one per line", "Help me solve a probability problem.")
    tasks = [line.strip() for line in task_text.splitlines() if line.strip()]
    if not 1 <= len(tasks) <= 100:
        st.warning("Enter 1 to 100 tasks.")
    else:
        categories = {}
        needs_tools = []
        for i, task in enumerate(tasks, start=1):
            category, tools = analyze(task)
            left, right = st.columns([2, 1])
            left.write(task)
            left.caption(f"Estimated difficulty: {difficulty(task)}")
            categories[i] = right.selectbox(f"Task {i} category", CATEGORIES,
                                            index=CATEGORIES.index(category), key=f"category-{i}-{category}")
            if right.multiselect(f"Task {i} required tools", ["web", "file editing"],
                                 default=tools, key=f"tools-{i}-{tuple(tools)}"):
                needs_tools.append(i)
        left, middle, right = st.columns(3)
        budget = left.number_input("Total estimated budget (USD)", min_value=0.0, value=0.01, format="%.6f")
        threshold = middle.slider("Minimum estimated quality per task", 0.0, 1.0, 0.55, 0.01)
        objective = right.selectbox("Objective", ["Minimize cost", "Maximize quality"])
        capacity = right.number_input("Maximum tasks per model", min_value=1, value=len(tasks), key=f"cap-{len(tasks)}")
        choices = models if replay else registry.index[
            (registry["context_tokens"] >= tokens_in + tokens_out)
            & (tokens_out <= registry["max_output_tokens"])
        ].tolist()
        unavailable = st.multiselect("Exclude unavailable configurations", choices, key=f"excluded-{mode}")
        enabled = [model for model in choices if model not in unavailable]
        robust = replay and st.checkbox("Use conservative benchmark bounds (public data only)")
        if st.button("Optimize assignments", type="primary"):
            if needs_tools:
                st.warning("No configurations with verified tool access for task(s) "
                           + ", ".join(map(str, needs_tools)) + ".")
            elif not enabled:
                st.error("Select at least one available configuration.")
            else:
                estimates = personalized if replay else api_ratings
                if robust:
                    estimates = stats.assign(personal_ratings=0)
                quality, lower, costs = (frame[enabled] for frame in matrices(pd.Series(categories), estimates))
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

with personal:
    st.subheader("Personal History")
    if history.empty:
        st.info("Cold start · No personal ratings recorded.")
    st.dataframe(history, hide_index=True)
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
            save_ratings(frame.itertuples(index=False, name=None))
            st.rerun()
    confirm = st.checkbox("Confirm deletion of all local ratings")
    if st.button("Delete all personal history", disabled=not confirm):
        with closing(sqlite3.connect(DB_PATH)) as db, db:
            db.execute("DELETE FROM history")
        st.rerun()

with compare:
    st.subheader("Historical training estimates")
    st.dataframe(stats.reset_index(), hide_index=True)
    st.subheader("API model catalog")
    st.caption("Catalog entries require matching outcome data before they can enter the router.")
    st.dataframe(registry.reset_index(), hide_index=True)

with research:
    st.subheader("Held-out research results")
    st.dataframe(pd.read_csv(ROOT / "experiments/baseline_results.csv"), hide_index=True)
    st.dataframe(pd.read_csv(ROOT / "experiments/results.csv"), hide_index=True)
    for chart in sorted((ROOT / "experiments/figures").glob("*.png")):
        st.image(str(chart))
