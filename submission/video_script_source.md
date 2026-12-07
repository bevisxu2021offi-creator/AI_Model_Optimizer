# Presenter script · target 7–8 minutes with demo

## 0:00–0:50 · The problem

Imagine that our team uses several models. Some are cheap and fast. Others give better answers on harder tasks. If we use one model for everything, we may spend too much or miss a quality target. We treat the choice as an assignment problem. The system predicts a cost and quality for each possible route, then makes the choices together.

## 0:50–1:40 · Data

RouterBench has recorded answers from eleven historical models on the same prompts. It provides a quality score and a historical cost for each pair. We split by prompt ID and remove exact normalized duplicates across the training boundary. We fit models on training, choose the reserve on validation, and evaluate on held-out prompts. No paid calls are needed.

## 1:40–2:40 · Learning

We turn characters and short character sequences into TF-IDF features. Logistic regression predicts a benchmark category. Ridge regression predicts each model's quality and cost. A nonlinear prompt-shape model checks whether text is necessary for every gain. These predictors receive only features available before choosing a model. Then we compare them with category averages.

[[PREDICTION]]

## 2:40–3:35 · Optimization

Define a binary decision for every task-model pair. One means we assign that task to that model. Each task has one assignment. The plan must fit a budget and respect model capacity. A minimum estimated quality removes assignments that fail the quality requirement. The objective is to maximize estimated quality. Cost minimization is a separate mode.

## 3:35–4:20 · Outside-class extension

An estimated cost can be lower than what we observe. We estimate an error reserve per model using validation outcomes. We pick the reserve using separate validation batches. The optimizer includes the reserves in the budget. This is a box model. It protects against costs inside the specified intervals, and real errors can still be outside those intervals.

## 4:20–5:10 · What happened

[[SUMMARY]]

We also ran a preference simulation. Each policy sees only feedback for the model it selected. [[PERSONAL]] Treat these as simulation results. They do not estimate the effect of deploying the model for this team.

## 5:10–7:15 · Live demo

Launch Demo and open AI Usage. The usage events are synthetic, but the local collectors really parse and store them. Click Run Sample Collectors and point out that importing the same source IDs again creates zero new records. Open New Task, select Coding, load the preset and run optimization. Read out the exact historical model, category, evidence count and estimated cost. Show the other feasible choices. In Batch Optimization load the three-task example. Set the budget to zero and show the infeasibility message. Restore the original budget. Open History to add a simulated rating and show how the evidence count changes after recommending again. End at Research, showing the measured curves.

## 7:15–7:45 · Limits

The benchmark models predate current versions. Browser tokens are estimates. Logged token counts measure usage, not quality. Category recovery on this benchmark is easier than generalizing to a new workload. A better prediction error alone cannot tell us whether the resulting decisions improve. The study shows how to test both stages on the same held-out tasks.
