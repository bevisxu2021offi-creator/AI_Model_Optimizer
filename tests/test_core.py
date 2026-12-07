import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import pandas as pd

from optimizer import solve_assignment
from data_processor import map_category


def test_category_mapping():
    assert map_category("grade-school-math") == "math"
    assert map_category("mbpp") == "code"
    assert map_category("mmlu-high-school-physics") == "knowledge"


def test_brute_force_assignment_small_case():
    tasks = ["t1", "t2", "t3"]
    models = ["a", "b"]
    quality = pd.DataFrame(
        [[0.9, 0.6], [0.8, 0.7], [0.7, 0.95]],
        index=tasks,
        columns=models,
    )
    costs = pd.DataFrame(
        [[1.0, 3.0], [2.0, 1.0], [1.0, 2.0]],
        index=tasks,
        columns=models,
    )

    result = solve_assignment(tasks, quality, costs, budget=5.0,
                              quality_requirement=0.6,
                              model_capacity={"a": 3, "b": 3},
                              mode="cost")
    assert result.status == "Optimal"
    assert abs(result.cost - 3.0) < 1e-9

    brute_cost = float("inf")
    for a in (0, 1):
        for b in (0, 1):
            for c in (0, 1):
                choices = [a, b, c]
                cost = sum(costs.iloc[i, choice] for i, choice in enumerate(choices))
                meets_floor = all(quality.iloc[i, choice] >= 0.6 for i, choice in enumerate(choices))
                if cost <= 5.0 and meets_floor:
                    brute_cost = min(brute_cost, cost)
    assert abs(result.cost - brute_cost) < 1e-9



def test_missing_evidence_and_robust_floor():
    tasks = ["task"]
    index = ["task"]
    quality = pd.DataFrame({"known": [0.8], "unknown": [float("nan")]}, index=index)
    costs = pd.DataFrame({"known": [2.0], "unknown": [0.0]}, index=index)
    lower = quality - 0.2
    nominal = solve_assignment(tasks, quality, costs, 2, 0.7)
    robust = solve_assignment(tasks, quality, costs, 2, 0.7, robust_quality=lower)
    over_budget = solve_assignment(tasks, quality, costs, 1, 0.7)
    assert nominal.assignments == {"task": "known"}
    assert robust.status == "Infeasible"
    assert over_budget.status == "Infeasible"
