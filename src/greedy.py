from collections import Counter
from time import perf_counter

from src.optimizer import OptimizationResult, eligible_pairs


def constrained_greedy(tasks, quality, costs, budget, floor, capacity, bound=None):
    """Assign scarce tasks first at low cost, then spend available budget on upgrades."""
    started = perf_counter()
    options = eligible_pairs(tasks, quality, costs, floor, bound)
    chosen = {}
    counts = Counter()
    total = 0.0
    for task in sorted(tasks, key=lambda task: (len(options[task]), str(task))):
        for model, cost, _ in sorted(options[task], key=lambda item: (item[1], -item[2], item[0])):
            if counts[model] < capacity.get(model, len(tasks)) and total + cost <= budget + 1e-10:
                chosen[task] = model
                counts[model] += 1
                total += cost
                break
        else:
            return OptimizationResult("Greedy incomplete", solver_seconds=perf_counter() - started)
    upgrades = []
    for task, model in chosen.items():
        for candidate, cost, score in options[task]:
            gain = score - quality.at[task, model]
            extra = cost - costs.at[task, model]
            if gain > 0:
                upgrades.append((gain / extra if extra > 0 else float("inf"), task, model, candidate, extra))
    for _, task, old, model, extra in sorted(upgrades, key=lambda item: -item[0]):
        if chosen[task] == old and counts[model] < capacity.get(model, len(tasks)) and total + extra <= budget + 1e-10:
            chosen[task] = model
            counts[old] -= 1
            counts[model] += 1
            total += extra
    score = sum(quality.at[t, m] for t, m in chosen.items()) / len(tasks)
    return OptimizationResult("Feasible", chosen, total, score, perf_counter() - started)
