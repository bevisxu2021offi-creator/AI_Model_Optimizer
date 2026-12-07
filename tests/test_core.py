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


def test_capacity_competes_under_shared_budget():
    from itertools import product

    tasks = ["x", "y", "z"]
    quality = pd.DataFrame({"a": [.9, .8, .9], "b": [.6, .7, .5]}, index=tasks)
    cost = pd.DataFrame({"a": [1, 1, 1], "b": [2, 4, 3]}, index=tasks)
    capacity = {"a": 2, "b": 2}
    valid_costs = []
    for choices in product(quality.columns, repeat=len(tasks)):
        price = sum(cost.at[t, m] for t, m in zip(tasks, choices))
        if (price <= 5 and choices.count("a") <= 2 and choices.count("b") <= 2
                and all(quality.at[t, m] >= .6 for t, m in zip(tasks, choices))):
            valid_costs.append(price)
    result = solve_assignment(tasks, quality, cost, 5, .6, capacity)
    assert result.cost == min(valid_costs) == 4
    assert result.assignments["x"] == "b"
    assert solve_assignment(tasks, quality, cost, 3, .6, capacity).status == "Infeasible"
    cost.loc["x", "b"] = float("nan")  # Tool-ineligible configuration.
    assert solve_assignment(tasks, quality, cost, 5, .6, capacity).status == "Infeasible"


def test_invalid_assignment_inputs():
    import pytest

    quality = pd.DataFrame({"a": [.9]}, index=["x"])
    for ids in ([], ["x", "x"]):
        with pytest.raises(ValueError, match="unique"):
            solve_assignment(ids, quality, quality, 1, .5)
    with pytest.raises(ValueError, match="nonnegative"):
        solve_assignment(["x"], quality, -quality, 1, .5)


def test_unknown_pickle_never_deserializes(tmp_path, monkeypatch):
    import pytest
    import data_processor

    raw = tmp_path / "untrusted.pkl"
    raw.write_bytes(b"untrusted")
    monkeypatch.setattr(data_processor.pickle, "loads", lambda _: pytest.fail("deserialized"))
    with pytest.raises(ValueError, match="SHA-256 mismatch"):
        data_processor.process(raw, tmp_path / "out.csv")
