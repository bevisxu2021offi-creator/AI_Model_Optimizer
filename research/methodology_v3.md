# V3 methods and provenance

## RouterBench

The pinned 0-shot source is https://huggingface.co/datasets/withmartian/routerbench/tree/7840214. Its SHA-256 is recorded in the processor and V3 snapshot metadata. The processing code validates bytes before pickle loading. Read the source terms and constituent benchmark rights before redistributing prompts or responses. The code repository uses MIT and the pinned RouterBench data card has no separate license declaration.

Original split counts are 25,496 training, 5,419 validation and 5,582 test. Normalize prompt whitespace and case and discard training duplicates with any validation or test prompt. V3 keeps 25,486 training tasks. Validation does not share an exact normalized prompt with test after the filter. Qualitative generalization beyond benchmark-family patterns remains untested.

The fitted pipeline uses character hashing, train-only IDF, length/digit/Unicode/newline features, logistic regression and Ridge cost/quality heads. The nonlinear quality comparator uses histogram boosting on prompt-shape features only. Quality keeps partial credit. The cost head learns a logarithmic transform and predicts historical task costs. The numeric inference artifact is NPZ with object loading disabled. No vocabulary or raw benchmark text is included.

## Routing

Use the same seed and held-out 3,000 tasks as V2, split into 20 independent 150-task budgets. Floor values 0.10 and 0.25 were introduced after recognizing that the original category-floor settings often rule out a prompt-specific complete assignment. The stricter 0.50 and 0.55 scenarios remain in the results. All test algorithms share scenario budgets, planning floor values and model capacity. Nominal ML IP and greedy use identical inputs. Predictor comparisons intentionally change estimates; their feasibility is conditional on those estimates. Descriptive references see the same recorded outcomes only after assignment, except the ideal oracle.

Cost margins use model-wise one-sided residual quantiles with a distinct calibration and selection partition. Validation ranking considers observed overspend and a feasibility floor. Both nominal and conservative outputs keep timed-out incumbents only with solver feasibility and post-checks. The output keeps statuses and all violations.

## LLMRouterBench token audit

Source: https://huggingface.co/datasets/NPULH/LLMRouterBench. An HTTP range request for bytes 0–16,777,215 of `bench-release.tar.gz` returned 16 MiB. Run `experiments/inspect_token_sample.py` against the prefix. This read 15 complete ArenaHard coding files and 3,795 model-task rows. All contained prompt and completion token counts. Cost and score are record fields, and elapsed time is an aggregate field. Raw output and prompts are present upstream and were not included in outputs. All inspected files carry the upstream test split, so they were not used for fitting. The sample describes one dataset and does not establish a general token model. The data repository has a top-level MIT notice, and underlying dataset terms should also be checked.

## Other sources

- https://arxiv.org/abs/2403.12031
- https://arxiv.org/abs/2406.18665
- https://arxiv.org/abs/2601.07206
- https://doi.org/10.1287/opre.1030.0065

## Supplementary V3 closure analyses

The budget ablation compares five policies on the archived 20 batches at floor 0.10 and reference multiplier 1.5. Each strategy updates from only its own assigned simulated actions. A seeded preference changes sign halfway through the replay. The output preserves infeasible batches and shows quality conditional on feasibility.

The measured token experiment evaluates the product's fixed bytes/4 and characters/4 input heuristics against recorded prompt tokens, and the fixed 500 output assumption against recorded completions. The sampled test split remains untouched by fitting. The local product can separately train a chronology-gated output regression using an individual's consented, linked measured events.
