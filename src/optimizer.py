import math
import pulp


class OptimizationResult:
    def __init__(self, status, assignments=None, cost=None, expected_quality=None, solver_seconds=None):
        self.status = status
        self.assignments = assignments or {}
        self.cost = cost
        self.expected_quality = expected_quality
        self.solver_seconds = solver_seconds


def solve_assignment(tasks, quality, costs, budget, quality_requirement,
                     model_capacity=None, mode="cost", robust_quality=None):
    """Solve a binary task-to-model assignment problem."""
    import time

    model_names = sorted(set(costs.columns))
    task_names = list(tasks)
    problem = pulp.LpProblem("model_routing", pulp.LpMinimize if mode == "cost" else pulp.LpMaximize)
    x = {}
    for i, task in enumerate(task_names):
        for j, model in enumerate(model_names):
            if (
                task in quality.index and model in quality.columns and task in costs.index
                and math.isfinite(quality.at[task, model])
                and math.isfinite(costs.at[task, model])
                and (robust_quality is None or math.isfinite(robust_quality.at[task, model]))
            ):
                x[(task, model)] = problem.add_variable(
                    f"x_{i}_{j}", lowBound=0, upBound=1, cat="Binary"
                )

    for task in task_names:
        problem += pulp.lpSum(x[(task, model)] for model in model_names if (task, model) in x) == 1

    for task in task_names:
        if robust_quality is not None:
            problem += (
                pulp.lpSum(robust_quality.loc[task, model] * x[(task, model)]
                           for model in model_names if (task, model) in x)
                >= quality_requirement
            )
        else:
            problem += (
                pulp.lpSum(quality.loc[task, model] * x[(task, model)]
                           for model in model_names if (task, model) in x)
                >= quality_requirement
            )

    problem += pulp.lpSum(
        costs.loc[task, model] * x[(task, model)]
        for task in task_names for model in model_names if (task, model) in x
    ) <= budget

    if model_capacity:
        for model, capacity in model_capacity.items():
            problem += pulp.lpSum(
                x[(task, model)] for task in task_names if (task, model) in x
            ) <= capacity

    if mode == "cost":
        problem.sense = pulp.LpMinimize
        objective = pulp.lpSum(
            costs.loc[task, model] * x[(task, model)]
            for task in task_names for model in model_names if (task, model) in x
        )
    else:
        problem.sense = pulp.LpMaximize
        objective = pulp.lpSum(
            quality.loc[task, model] * x[(task, model)]
            for task in task_names for model in model_names if (task, model) in x
        )
    problem.setObjective(objective)

    started = time.perf_counter()
    solver = pulp.HiGHS(msg=False)
    stats = problem.solve(solver)
    status_code = getattr(stats, "solver_status_code", None)
    status = getattr(stats, "status_str", None) or str(status_code)
    if status.lower().startswith("optimal"):
        status = "Optimal"
    elapsed = time.perf_counter() - started

    if status != "Optimal":
        return OptimizationResult(status=status, solver_seconds=elapsed)

    assignments = {}
    total_cost = 0.0
    expected_quality = 0.0
    for task in task_names:
        for model in model_names:
            if (task, model) in x and pulp.value(x[(task, model)]) > 0.5:
                assignments[task] = model
                total_cost += costs.loc[task, model]
                expected_quality += quality.loc[task, model]
    return OptimizationResult(
        status=status,
        assignments=assignments,
        cost=total_cost,
        expected_quality=expected_quality / len(task_names),
        solver_seconds=elapsed,
    )
