# Adaptive AI Model Routing

IEOR 240 · University of California, Berkeley · Fall 2026

Team members: [Submission blocker: enter the confirmed team roster]

Video: [Submission blocker: add the team’s Box or Google Drive share link]

## 1. Motivation and related work

Different AI models can answer the same task at different costs and with different success rates. A team with a shared budget needs to decide which tasks get which models. It may also limit how many requests go to one model. We ask how much observed quality changes as the estimated budget increases under these constraints.

RouterBench (Hu et al., 2024) records outcomes from several models on the same prompts. This lets us replay routes without paying for new calls. LLMRouterBench (Hao et al., 2026) is a newer benchmark with larger model pools and a wider range of tasks. This study uses the original RouterBench snapshot throughout so each method faces the same batch.

## 2. Data and evaluation

We use the zero-shot RouterBench release. It contains 36,497 tasks and 401,467 model-task records across 11 historical models. We assign tasks to five broad categories. A stable hash of the task ID keeps all outcomes for the same prompt in one split.

The split contains 25,496 training, 5,419 validation and 5,582 test tasks. We estimate category-model means and standard errors from training only. We use seeded samples of 3,000 tasks from each of validation and test. Routing receives category labels and training estimates. The test scores and recorded historical costs are used only to evaluate the chosen assignments.

A feasible plan meets the estimated budget, quality floor and capacity. Observed quality comes from benchmark outcomes. Observed cost is RouterBench’s recorded historical estimate for the assigned response. It is separate from the planning estimate and is not an invoice.

[[PAGE]]

## 3. Integer assignment model

Let x(i,j) be 1 when task i is assigned to model j and 0 otherwise. The training estimates for that pair are c(i,j) for cost and q(i,j) for quality. B is the shared budget, Q is the per-task quality floor, and K(j) is the capacity of model j. We solve either of these objectives.

Minimize Σ_(i) Σ_(j) c(i,j) x(i,j)
Maximize Σ_(i) Σ_(j) q(i,j) x(i,j)

For every task i: Σ_(j) x(i,j) = 1
For every model j: Σ_(i) x(i,j) ≤ K(j)
For the whole batch: Σ_(i) Σ_(j) c(i,j) x(i,j) ≤ B
For every task i: Σ_(j) q(i,j) x(i,j) ≥ Q

The binary assignment and capacity structure follows the matching and integer programming material in the course. Identical task rows are grouped into integer counts. Each count can be expanded into that many identical tasks, so grouping preserves the feasible assignments and objective values.

## 4. Extension for uncertain quality

We use a box uncertainty set for the category-model mean. Each estimate can vary independently within its interval. With multiplier k, the worst-case quality for a chosen pair is max(0, estimated mean − k × standard error). We substitute that lower endpoint in the floor constraint and keep the mean in the objective. We propose this as the outside-class variation and will confirm its coverage with course staff.

The standard error measures uncertainty in the estimated category mean. An individual score can vary widely within that category, even with a very precise mean. A lower bound on the mean therefore gives no per-task success guarantee. The intervals also lack simultaneous coverage across pairs.

## 5. Experiment design

For each quality floor we first minimize estimated cost with no budget cap. We evaluate budgets at 0.8, 1, 1.2, 1.5, 2 and 3 times that minimum. Each model can take at most half the tasks. Greedy uses the same eligibility rules and capacity. It assigns tasks with few eligible models first and spends any remaining budget on quality improvements. This heuristic can miss a feasible plan.

We compare k in {0, 0.5, 1, 1.96, 3} on validation at 1.5 times its nominal minimum. We require feasibility at both floors, then rank by observed violation rate, observed cost and smaller k. We freeze the selected parameter for test and also report the original k = 1.96 as a fixed reference.

[[PAGE]]

## 6. Results

[[SUMMARY]]

[[RESULTS]]

The budget and quality floor apply to planning estimates. A plan can meet both constraints and still overspend or fall short on held-out outcomes. The best fixed model, cheapest fixed model, random assignment and category best are descriptive references. The oracle sees the held-out scores and is an ideal reference. All five are checked against the planning constraints in the results CSV.

## 7. Personalization replay

[[PERSONAL]]

We simulate a user with a model preference that reverses halfway through a seeded replay. All methods score each next task before receiving any feedback from it. After each task all model outcomes are revealed, which gives more feedback than a deployed system would usually have. Equal-history and recency-weighted estimates use the same ten-observation public prior. The latter discounts past feedback with a half-life of 150 replay steps. These are illustrative settings and the scores measure simulated outcomes.

[[PAGE]]

## 8. Product demonstration

The Streamlit app runs locally. A user can route one task or a batch, set a shared budget and inspect estimated costs and evidence counts. The research mode uses historical RouterBench scores. The API catalog shows exact model IDs. The app offers catalog entries with missing evidence for manual evaluation while keeping them out of assignments that require a quality floor.

The product can import metadata from user-approved Claude Code and Codex logs or a CSV/JSON file. Token counts describe usage. The recommendation score uses explicit feedback or labeled outcome evidence. The demo uses a separate database and sample logs.

## 9. Limitations and conclusion

RouterBench represents older models and benchmark categories. Our costs do not capture current prices, subscription quotas or human rework. The test uses one seeded batch and aggregate categories, so the curves describe that experiment. Greedy provides a practical same-constraint reference and can miss assignments that require reallocating scarce capacity.

The minimum-budget sweep identifies where feasible assignments first appear. Additional estimated budget can improve observed quality, but estimated constraints and observed outcomes diverge. The robust sweep shows where larger margins remove options without improving measured performance. The simulated preference reversal illustrates why recency is worth testing on real chronological feedback.

[[PARETO]]

[[PAGE]]

## Appendix A · Formulation and implementation

Eligibility removes any pair with missing evidence, unavailable configuration or a planning score below the floor. A group g contains tasks with the same list of eligible model, cost and score triples. The solver uses integer count y(g,j) ≥ 0 and enforces Σ_(j) y(g,j) = group size. A single-task group uses binary variables. The same budget and capacity sums apply to the counts.

Key optimization code in src/optimizer.py

[[CODE]]

## Appendix B · Reproduction and outputs

Install requirements in an isolated Python environment. Follow the pinned download in README.md, then run the processor and experiments/run_experiments.py. The processor rejects files with a different SHA-256 before deserialization. The experiment outputs include solver status, observed and estimated cost, quality and capacity violations, runtime and model counts. Missing outcomes mean the method returned no complete plan.

The files experiments/results.csv, baseline_results.csv, minimum_budgets.csv, robustness_validation.csv and personalization.csv contain the complete results. The experiments/v1 directory preserves the original results and figures.

## References

Hu et al. (2024). RouterBench: A Benchmark for Multi-LLM Routing System. https://arxiv.org/abs/2403.12031

Hao et al. (2026). LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing. https://aclanthology.org/2026.findings-acl.1881/

IEOR 240 Fall 2026. Project Description and Guidelines, Typed Notes (November 22 update), and Lecture 8 pre-notes on ILP modeling.
