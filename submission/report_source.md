# AI Model Routing with Learning and Optimization

UC Berkeley · Master of Analytics · IEOR 240 · Fall 2026

Team: [Submission blocker: add the confirmed team roster]

Video: [Submission blocker: add the Box or Google Drive share link]

## 1. Motivation and data

Model choice affects quality and cost. A team with many requests also has to fit a shared budget and model capacity. We learn estimates from completed benchmark tasks and test whether those estimates improve assignments on new tasks.

RouterBench (Hu et al., 2024) records quality and historical costs for the same prompts across several models. The verified zero-shot release contains 36,497 tasks, 401,467 model-task records and 11 historical models. All records for a task stay together. We remove exact normalized prompt overlaps from training before fitting. Validation selects settings. Test outcomes are held back for scoring.

Related work includes RouteLLM, which trains routers from preference data, and LLMRouterBench, which publishes a broader routing benchmark. We use RouterBench as the main source and inspect a separate LLMRouterBench sample for token fields. The benchmarks use different models and evaluation scales.

## 2. Prediction before routing

The classifier uses character TF-IDF and logistic regression. Character features capture parts of words and code. The five labels come from benchmark category rules, so classification measures how well the classifier recovers these labels on this benchmark.

For each historical model, Ridge regression predicts quality from prompt features. Quality predictions are clipped to [0, 1] so partial-credit outcomes remain meaningful. A second Ridge regression predicts log(1 + 10,000 × cost). We undo the transform and clip at zero. A prompt-shape boosting model is a nonlinear quality comparison. We also compare global and category means.

[[PREDICTION]]

[[PAGE]]

## 3. Integer assignment

Let x(i,j) equal 1 when task i uses model j. The inputs q(i,j) and c(i,j) are predicted quality and cost. K(j) is task capacity, B is the batch budget and Q is the planning quality floor.

Maximize Σ_(i) Σ_(j) q(i,j) x(i,j), or minimize Σ_(i) Σ_(j) c(i,j) x(i,j).
For each task i: Σ_(j) x(i,j) = 1.
For each model j: Σ_(i) x(i,j) ≤ K(j).
For the batch: Σ_(i) Σ_(j) c(i,j) x(i,j) ≤ B.
For each task i: Σ_(j) q(i,j) x(i,j) ≥ Q.

We use matching, binary decisions, capacity and sensitivity analysis from IEOR 240. The solver groups identical eligible rows into integer counts. A count can be expanded into that many whole assignments. HiGHS uses mixed-integer search. Runs that stop at the time cap report an incumbent only when the solver finds and verifies a complete feasible assignment.

## 4. Cost uncertainty extension

Let d(j) be the positive part of a quantile of actual minus predicted cost for model j on a calibration split. We allow each selected cost to vary within [max(0, c(i,j) − d(j)), c(i,j) + d(j)]. The worst total cost occurs when every selected cost is at its upper end. The robust budget therefore uses c(i,j) + d(j) in place of c(i,j). The nominal quality objective remains the same.

We split validation into a residual calibration set and a policy selection set. The selection rule minimizes observed budget violations at floor 0.10 and 1.5 times the nominal minimum, subject to retaining at least 75% of the feasible batch count. The residual quantile describes individual historical errors. It supplies no guarantee of joint batch coverage. We propose this procedure as the outside-class extension, subject to course staff confirmation.

A separate sensitivity run also subtracts a quality residual margin from the floor score. The V2 mean-error method selected zero and stays in the archive. V3 asks whether reserves for actual cost errors control a different failure.

[[PAGE]]

## 5. Held-out assignments

We keep the same seeded 3,000 test tasks as V2 and split them into 20 batches. Each model can take at most half a batch. We sweep budgets from 0.8 to 3 times each batch's nominal minimum. If the ML floor itself is infeasible, a separately labeled category minimum sets the comparison budgets. The initial 0.50 and 0.55 sweep showed widespread ML infeasibility. We added floors 0.10 and 0.25 for an exploratory comparison. The same test tasks remain in all reported settings.

Greedy and nominal ML IP use the same estimates and constraints. Category IP changes the predictors while keeping the same budget, floor value and capacity. The fixed, category-best, random and oracle policies are descriptive. The oracle sees held-out outcomes. Every complete plan is checked for planned and observed budget, quality and capacity violations.

[[SUMMARY]]

[[RESULTS]]

The observed cost uses the benchmark's historical cost column. Comparisons among feasible runs can reflect different sets of batches. We report a matched subset for the cost margin comparison. An estimated floor is a selection rule and does not guarantee an individual task score.

[[PAGE]]

## 6. Learning and product demo

[[PERSONAL]]

The simulated user has a model preference which reverses halfway through replay. Each policy observes only its own chosen model's outcome after each round. It uses that history to predict the next round. This structure is closer to deployment than V2's full-feedback replay, although real users have unobserved preferences and feedback is sparse.

The offline product runs the same prompt predictors and integer solver. It displays synthetic usage from actual parsing code and stores demo feedback separately. In the local product, users can link a usage event to a recommendation. Feedback then attaches to the exact model used. Current API models use separately documented prices and personal outcome evidence.

## 7. Limits and conclusion

The benchmark contains older models and narrow label definitions. Prompt markup can reveal the benchmark family. We lack evidence of generalization to new task distributions, languages and current model versions. A smaller prediction error does not necessarily improve ranking or downstream decisions. Cost reserves can trade spending protection for fewer eligible plans.

Browser usage estimates are separate from logged provider counts. A brief token-field audit confirms that some LLMRouterBench records have prompt and completion counts. We do not use those source test rows to fit a token predictor. User outcomes and prices need separate verification.

[[CHART]]

[[PAGE]]

## Appendix A · Reproduction and implementation

Install the pinned dependencies. Download the exact RouterBench snapshot listed in README.md. The processor checks its SHA-256 before deserialization. Run experiments/run_v3.py and submission/generate_submission.py. The NPZ artifact contains numeric coefficients and vocabulary-free hashing parameters. It loads with object deserialization disabled.

Dataset counts, predictions, category error breakouts, confusion matrices, validation choices, complete routing rows and the simulated replay are under experiments/v3/. The full V1 and V2 outputs remain in their archived directories. No benchmark prompt or model response is included in the numerical results.

[[CODE]]

The token audit downloaded a range of the LLMRouterBench archive and inspected complete records without running any models. Task-level input and completion counts exist in the inspected files. Aggregate time is available in artifact headers. A test-only coding sample cannot establish the personal or cross-category validity of a token model.

## References

Hu et al. (2024). RouterBench: A Benchmark for Multi-LLM Routing System. https://arxiv.org/abs/2403.12031

Ong et al. (2024). RouteLLM: Learning to Route LLMs with Preference Data. https://arxiv.org/abs/2406.18665

Hao et al. (2026). LLMRouterBench: A Massive Benchmark and Unified Framework for LLM Routing. https://arxiv.org/abs/2601.07206

Bertsimas and Sim (2004). The Price of Robustness. Operations Research 52(1), 35–53.

IEOR 240 Fall 2026. Project Description and Guidelines, Typed Notes (November 22), and Lecture 8 pre-notes.

[[PAGE]]

## Appendix B · Additional validation

[[CLOSURE_RESULTS]]

The five configurations receive the same batch budgets. Only outcomes of selected assignments update each policy, and the reserve uses the previously selected validation quantile. Feasibility varies, so the reported conditional means should not be treated as a matched causal comparison.

The token analysis uses recorded prompt and completion counts from the sampled upstream test partition. It evaluates fixed inference rules without fitting on those rows. An optional local output-token regression is fitted only to earlier measured tasks and activates only if it beats the training median on later tasks. This product mechanism was tested with fixtures and has not been validated on the team's personal data.
