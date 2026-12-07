# Literature Review

## RouterBench
Hu et al. present RouterBench, a benchmark for routing prompts among 11 language models. It shows that routing can improve quality-cost tradeoffs compared with fixed model use. This project uses the public 0-shot task-model data for offline optimization, while keeping test quality hidden during policy estimation.

## LLMRouterBench
LLMRouterBench provides 33 models, more than 21 datasets, and 400K+ instances in a newer unified benchmark. It confirms complementary model strengths across domains and defines performance and performance-cost settings. The complete archive was not required for the first experiment because RouterBench provides a smaller, directly usable public snapshot.

## RouteLLM
RouteLLM studies learned routing under quality-cost tradeoffs. It informs the use of separate training and test records and the distinction between estimated and observed quality.

## Arena Human Preference
The Arena preference data is useful for studying human preferences, but is not used as personal user history in this project. Public human preferences are not equivalent to an individual user's experience.

## Relevance and Differences
The course project adds explicit binary assignment, shared budgets and capacity limits, robust lower bounds, and brute-force solver verification. It does not claim that benchmark accuracy equals real personalized satisfaction.
