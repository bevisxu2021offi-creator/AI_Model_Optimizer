# Adaptive AI Model Routing Under Cost and Quality Constraints

University of California, Berkeley · IEOR 240 · Fall 2026
Team members: [Enter official team roster]
Video share link: [Insert the team's 5–10 minute video URL]

## 1. Motivation and research question

A single AI model can be expensive for routine tasks and unreliable on tasks outside its strengths. We ask how much an integer-programming router can reduce observed cost, and what quality it gives up, when it must meet estimated quality floors and model capacity limits. We also test how uncertainty in historical quality estimates changes feasibility.

RouterBench provides matched model outcomes for the same prompts [1]. RouteLLM studies routing from preference data [2]. Our formulation instead uses an explicit batch budget and model capacities. LLMRouterBench provides a larger benchmark and motivates comparison against simple baselines [3].

## 2. Data and evaluation

The RouterBench 0-shot snapshot has 36,497 tasks and 401,467 observations across 11 historical models. Every task has a score and reported inference cost for each model. Scores lie between 0 and 1 and include partial credit. Each source benchmark maps to one of five broad categories: code, math, knowledge, reasoning, or general.

A deterministic SHA-256 hash of the task identifier assigns 25,496 tasks to training, 5,419 to validation, and 5,582 to test. Validation is reserved. We evaluate 3,000 test tasks sampled with seed 42. Before routing, the policy uses test task IDs and categories, training category-model means, and training-derived budgets. Held-out quality and cost are joined after the assignments are fixed. The five budgets are quantiles of model-wide training mean costs multiplied by batch size. The two floors, 0.50 and 0.55, define a sensitivity grid.

## 3. Binary assignment model

For task i and model j, x<sub>ij</sub> equals 1 if i is assigned to j. Let c<sub>ij</sub> be the mean training cost and q<sub>ij</sub> the mean training score for the task's category and model. Let B be the estimated batch budget, Q the quality floor, and K<sub>j</sub> the capacity of model j.

Minimize ∑<sub>i,j</sub> c<sub>ij</sub>x<sub>ij</sub>, or maximize ∑<sub>i,j</sub> q<sub>ij</sub>x<sub>ij</sub>.

Each task receives one model: ∑<sub>j</sub> x<sub>ij</sub> = 1 for every i.
Each task meets the estimated floor: ∑<sub>j</sub> q<sub>ij</sub>x<sub>ij</sub> ≥ Q for every i.
The batch respects its budget: ∑<sub>i,j</sub> c<sub>ij</sub>x<sub>ij</sub> ≤ B.
Model capacity is limited: ∑<sub>i</sub> x<sub>ij</sub> ≤ K<sub>j</sub> for every j.
All x<sub>ij</sub> are binary.

The experimental capacity is 1,500 tasks per model. This formulation uses the course's binary integer programming and assignment structure. We solve it with PuLP and HiGHS and check a small instance by enumerating its assignments.

[[PAGE]]

## 4. Robust quality floor

Our advanced extension uses a box uncertainty set for the category-model mean. Its lower endpoint is L = max(0, q − 1.96 × s / √n), where s and n are the training standard deviation and count in that category-model cell. Since x is nonnegative, the worst-case quality constraint replaces each q with L. The objective and the cost and capacity constraints stay linear.

This margin addresses uncertainty in an estimated mean. Task-level scores can still fall below the floor. The normal approximation, correlated benchmark tasks, and estimation across multiple cells also limit statistical interpretation. We treat the margin as a sensitivity parameter.

## 5. Results

The experiment includes 30 solves across three methods, five budgets, and two quality floors. Five solves are optimal and 25 are infeasible. All four lower budgets, from $0.31 to $0.73, are infeasible for all tested methods. At $6.84, the results depend on the objective and the floor.

[[RESULTS]]

At floor 0.55, Binary IP uses $1.13 instead of $9.84 for the best fixed model, an 88.5% cost reduction with a 0.179 drop in observed mean quality. Under the same estimated budget, Quality IP earns 0.743 at $6.74. The best fixed model exceeds the estimated comparison budget in observed cost and sends all tasks to one model. The baselines are descriptive reference points and do not enforce the IP constraints.

At floor 0.50, the conservative model is feasible at $6.84. Its observed mean quality is 0.590 and cost is $1.04, close to nominal cost minimization. At floor 0.55, the conservative assignment is infeasible at all five budgets. The observed floor failure rates remain substantial, which motivates better task-level predictions.

[[PAGE]]

## 6. Working prototype and limitations

The local Streamlit router classifies short descriptions with keyword rules and lets the user correct the category. It can route one or several tasks under a shared estimated budget, filter eligible models, and show cost, estimated quality and the evidence count behind each assignment. The prototype flags tool-dependent tasks when no eligible configuration has verified access.

In benchmark mode, a local rating adjusts the public mean using a prior weight of 100 training-equivalent ratings. For a category-model cell with n local ratings of mean r, the displayed estimate is (100q + nr) / (100 + n). Conservative benchmark mode uses public bounds only. An API catalog mode estimates token cost from published rates and uses ratings for exact model IDs. Catalog entries without matching ratings stay ineligible. The demo uses synthetic ratings to exercise the software. We have no study of personal accuracy gains.

The data describe historical model versions and benchmark tasks. Live prices, latency, tool execution, and individual satisfaction need separate evidence. Coarse categories can conceal differences in difficulty, and the split protects task IDs while allowing recurring benchmark templates across splits. Reported achieved cost can differ from planned cost. Several optimal solutions can have equal estimated objectives and differ in realized outcomes.

## 7. Conclusion

The model makes the cost-quality trade-off explicit. The cost objective saves money relative to the strongest fixed baseline, while the quality objective spends more of the shared budget to recover much of the quality. Conservative bounds can change the feasible set. Better task features and a prospective evaluation with genuine feedback are the next research steps.

## References

[1] Hu et al. (2024). RouterBench: A Benchmark for Multi-LLM Routing System. https://arxiv.org/abs/2403.12031

[2] Ong et al. (2025). RouteLLM: Learning to Route LLMs with Preference Data. https://arxiv.org/abs/2406.18665

[3] Li et al. (2026). LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing. https://arxiv.org/abs/2601.07206

## Reproduction

Run experiments/run_experiments.py after processing the RouterBench snapshot. The runner writes the full grid, fixed/random/category baselines, and a perfect-information oracle. The oracle maximizes per-task observed quality and breaks ties by the lowest observed cost. The README records environment and launch commands. Appendix A visualizes the feasible settings. The complete CSV records the infeasible settings as well.
