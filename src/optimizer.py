import math
import time
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from numbers import Integral, Real

import pulp


@dataclass
class OptimizationResult:
    status: str
    assignments: dict = field(default_factory=dict)
    cost: float | None = None
    expected_quality: float | None = None
    solver_seconds: float | None = None


def eligible_pairs(tasks, quality, costs, floor, bound=None):
    """Filter task-specific capabilities via absent/NaN cells and apply the quality floor."""
    eligibility = quality if bound is None else bound
    models = sorted(set(quality.columns) & set(costs.columns) & set(eligibility.columns))
    candidates = {}
    for task in tasks:
        pairs = []
        for model in models:
            if any(task not in frame.index for frame in (quality, costs, eligibility)):
                break
            score, cost, limit = quality.at[task, model], costs.at[task, model], eligibility.at[task, model]
            if isinstance(cost, Real) and math.isfinite(cost) and cost < 0:
                raise ValueError("Costs must be nonnegative.")
            if all(isinstance(value, Real) and math.isfinite(value)
                   for value in (score, cost, limit)) and limit >= floor:
                pairs.append((model, float(cost), float(score)))
        candidates[task] = tuple(pairs)
    return candidates


def solve_assignment(tasks, quality, costs, budget, quality_requirement,
                     model_capacity=None, mode="cost", robust_quality=None, *, time_limit=None):
    """Solve assignment exactly, grouping tasks with identical eligible cost/quality rows."""
    tasks = list(tasks)
    if not tasks or len(tasks) != len(set(tasks)):
        raise ValueError("Use nonempty, unique task IDs.")
    if budget is not None and (not math.isfinite(budget) or budget < 0):
        raise ValueError("Budget must be finite and nonnegative.")
    if mode not in ("cost", "quality") or not 0 <= quality_requirement <= 1:
        raise ValueError("Invalid objective or quality floor.")
    if any(not isinstance(n, Integral) or n < 0 for n in (model_capacity or {}).values()):
        raise ValueError("Capacities must be nonnegative integers.")
    pairs = eligible_pairs(tasks, quality, costs, quality_requirement, robust_quality)
    if any(not items for items in pairs.values()):
        return OptimizationResult("Infeasible")
    groups = defaultdict(list)
    for task, options in pairs.items():
        groups[options].append(task)
    problem = pulp.LpProblem("model_routing", pulp.LpMinimize if mode == "cost" else pulp.LpMaximize)
    per_model = defaultdict(list)
    expanded = []
    cost_terms, quality_terms = [], []
    # Scale dollar coefficients to avoid solver tolerance at ordinary sub-cent prices.
    scale = 1_000_000
    for i, (options, members) in enumerate(groups.items()):
        counts = {}
        for j, (model, cost, score) in enumerate(options):
            count = problem.add_variable(f"x_{i}_{j}", lowBound=0, upBound=len(members),
                                         cat="Binary" if len(members) == 1 else "Integer")
            counts[model] = count
            per_model[model].append(count)
            cost_terms.append(cost * scale * count)
            quality_terms.append(score * count)
        problem += pulp.lpSum(counts.values()) == len(members)
        expanded.append((members, counts))
    total_cost = pulp.lpSum(cost_terms)
    if budget is not None:
        problem += total_cost <= budget * scale
    for model, capacity in (model_capacity or {}).items():
        problem += pulp.lpSum(per_model[model]) <= capacity
    problem.setObjective(total_cost if mode == "cost" else pulp.lpSum(quality_terms))

    start = time.perf_counter()
    stats = problem.solve(pulp.HiGHS(msg=False, mip_rel_gap=0, timeLimit=time_limit))
    seconds = time.perf_counter() - start
    status = getattr(stats, "status_str", None) or str(getattr(stats, "solver_status_code", "Unknown"))
    optimal = status.lower().startswith("optimal")
    incumbent = problem.solverModel.getInfo().primal_solution_status == 2
    if not optimal and not (time_limit is not None and incumbent):
        return OptimizationResult(status, solver_seconds=seconds)
    assignments = {}
    for members, counts in expanded:
        selected = [model for model, count in counts.items() for _ in range(round(pulp.value(count)))]
        assignments.update(zip(members, selected, strict=True))
    if any(count > (model_capacity or {}).get(model, len(tasks))
           for model, count in Counter(assignments.values()).items()):
        return OptimizationResult("Numerical capacity violation", solver_seconds=seconds)
    cost = math.fsum(costs.at[t, m] for t, m in assignments.items())
    if budget is not None and cost > budget + 1e-10:
        return OptimizationResult("Numerical budget violation", solver_seconds=seconds)
    score = math.fsum(quality.at[t, m] for t, m in assignments.items()) / len(tasks)
    return OptimizationResult("Optimal" if optimal else f"Feasible ({status})", assignments, cost, score, seconds)
