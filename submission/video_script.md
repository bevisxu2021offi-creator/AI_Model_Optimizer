# Team video script

Target length: about 7 minutes. Assign speakers after confirming the roster and time the actual recording.

## 0:00–0:55 · Motivation

When we send every task to the same AI model, we commit to the same price-quality trade-off every time. Our project asks what happens if we route a batch with an explicit budget, quality floor and capacity limit. We use an optimization model and compare it with fixed-model choices.

## 0:55–1:45 · Data

Show the data slide. RouterBench gives outcomes for each of 11 models on each of 36,497 tasks. That gives us 401,467 matched observations. The source includes partial-credit scores and historical inference costs. We keep each task's model rows together during splitting. We estimate the cost and score from training tasks, then evaluate on 3,000 held-out tasks.

## 1:45–3:05 · Optimization

Point to the decision variable on the slide. Each binary variable answers one question: does task i go to model j? Each task must go to exactly one model. The estimated score must clear a floor for every task. Total estimated cost must fit the budget and each model has a maximum workload. We either minimize total cost or maximize total score. This extends the assignment structure covered in class. Show which terms change and which constraints stay in the formulation.

## 3:05–3:55 · Robust extension

The usual constraint takes the estimated mean as input. The robust version asks whether an assignment still clears the floor when the estimate takes a lower value. We subtract 1.96 times the standard error. The model stays linear because the worst value for a selected assignment is the lower endpoint. This is a sensitivity check for the mean. Individual task outcomes can still fall below the floor.

## 3:55–5:10 · Results

Point to the cost-quality plot. Five of 30 settings were feasible. At a floor of 0.55, our lowest-cost solution cost 1.13 dollars and had mean quality 0.604. The best fixed model earned 0.783 and cost 9.84 dollars. The quality objective recovered much of that difference, scoring 0.743 at a cost of 6.74 dollars. The robust method was infeasible at 0.55 and found a feasible assignment at 0.50 under the largest budget. Explain that test outcomes were withheld when assigning models.

## 5:10–6:30 · Demo

Follow the demo runbook. Start with one math task. Add a coding task and solve the batch. Lower the budget to zero and show the infeasibility message. Use Personal History to show a synthetic rating and explain how it enters a category-model estimate. Open the research dashboard and point to the five feasible settings.

## 6:30–7:05 · Limits and conclusion

These benchmark models and prices are historical. Category averages leave a lot of variation across tasks, and we need genuine feedback before measuring personal improvement. The experiment shows what we gain and lose when we change the objective and how easily feasibility can change with a stricter floor.
