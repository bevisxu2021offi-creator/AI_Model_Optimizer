# Video script · approximately 7 minutes

## 0:00–0:50 · The routing problem

Suppose a team has hundreds of AI tasks and a limited budget. Using one model for everything is easy, but some tasks cost more than they need to and some need a stronger model. We study how to assign one model to each task while keeping the estimated cost under a shared budget. We also set a quality floor and limit how many tasks each model receives.

## 0:50–1:45 · RouterBench

RouterBench gives us recorded outcomes for several models on the same prompts. We use the zero-shot release, with 36,497 tasks and 11 historical models. This lets us compare policies on the same prompts without making new API calls. We split by task ID, estimate costs and quality from training, choose the robustness setting on validation, and evaluate on a held-out batch of 3,000 tasks. The optimizer sees the task category and training averages. Actual benchmark outcomes are revealed only for evaluation.

## 1:45–2:45 · Course method

For every task and model pair, we define a binary variable. A value of one means we assign the task to that model. Each task needs one assignment. The cost across the batch must fit the budget. Each model has a capacity and each assigned pair has to meet the planning quality floor. We can minimize cost or maximize total expected quality. This is an integer assignment problem like the matching and ILP examples in the course. We combine tasks with identical estimates into integer counts to shorten the solve.

## 2:45–3:40 · Robust extension

Our proposed outside-class variation treats the category mean as uncertain. We subtract a multiple of the standard error from that mean and test the floor against this lower value. This changes which model choices are allowed. It protects against a lower estimate of the average. A single task can still go badly even if the average is well measured. On validation the smaller positive margins tied zero on observed violations, and the larger margins made the higher floor infeasible. The selection rule picked zero. We retained the original 1.96 setting as a separate reference.

## 3:40–4:55 · Results

We first find the cheapest feasible assignment for each floor, then set budgets around that point. The budget below the minimum gives no feasible assignment. At the 0.55 floor and about 1.64 dollars of estimated budget, quality IP reached about 0.680 observed mean quality. Greedy reached about 0.667 under the same planning constraints. Both exceeded the budget on the benchmark’s recorded costs. The planning estimates are category means, so costs on a different batch can be higher. Greedy is fast but it can get stuck when an early choice uses capacity another task needs. Fixed-model policies are useful references. The oracle can see the answer scores, so it gives an ideal reference.

## 4:55–6:20 · Live demo

Open New Task and route the example math question. Point out the assigned model, estimated cost and evidence counts. Open Batch Optimization, enter the two prompts in the demo plan and solve. Lower the budget to zero and show the infeasible result. Open History, import the synthetic usage CSV, then open AI Usage and choose All time. The dashboard shows recorded tokens and leaves missing costs unknown. Open Models and explain that a current model needs exact-model quality evidence before it can satisfy a formal quality floor.

## 6:20–7:05 · Personalization and limits

In a separate simulation, we made the preferred model change halfway through a replay. Each method predicted before seeing feedback from the next task. The recency-weighted policy reached about 0.813 mean simulated quality. The public baseline reached about 0.781. The simulation reveals every model outcome after each turn and we have yet to test this on real personal feedback. Our core result is that the minimum-budget sweep exposes the trade-off between cost and quality, while held-out outcomes show where planning estimates miss.
