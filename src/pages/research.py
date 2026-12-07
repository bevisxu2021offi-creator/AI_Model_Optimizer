"""Research: V3 held-out results, ablation and the V2 comparison."""
import pandas as pd
import streamlit as st

from src.config import RESEARCH_V2_DIR, RESEARCH_V3_DIR


def render(ctx):
    st.subheader("Held-out research results")
    release = RESEARCH_V3_DIR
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
    st.dataframe(pd.read_csv(RESEARCH_V2_DIR / "baseline_results.csv"), hide_index=True)
    st.dataframe(pd.read_csv(RESEARCH_V2_DIR / "results.csv"), hide_index=True)
    for chart in sorted((RESEARCH_V2_DIR / "figures").glob("*.png")):
        st.image(str(chart))
