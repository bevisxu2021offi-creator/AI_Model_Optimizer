# Data Feasibility Report

## Selected Dataset
**RouterBench 0-shot** (withmartian/routerbench), Hugging Face dataset and GitHub repository.

- License: MIT for the RouterBench repository.
- Availability: public; no account or authorization required for the 95 MB 0-shot file.
- Source page: https://huggingface.co/datasets/withmartian/routerbench
- Repository: https://github.com/withmartian/routerbench
- Downloaded file: `data/raw/routerbench_0shot.pkl`
- Downloaded size: approximately 95 MB.
- Research snapshot: 36,497 tasks and 401,467 task-model records.
- Models: 11 historical model configurations.
- Task categories: knowledge, math, reasoning, code, and general.
- Fields: task ID, prompt, source benchmark name, 11 quality columns, 11 response columns, 11 cost columns, and oracle model label.
- Quality scale: scores in [0, 1], including partial credit; each value is an observed answer score.
- Cost scale: task-level reported historical inference cost in USD.
- Data split: approximately 70% training, 15% validation, and 15% test using a deterministic task-ID hash. Every task-model pair for a task stays in the same split.

## Limitations
- The snapshot contains historical model names and may not represent current model versions.
- It does not contain reliable latency records for every model.
- RouterBench model-response quality and cost do not prove current real-world performance.
- The Oracle label is not used to train or estimate the deployed recommendation policy.

## Alternative
The LLMRouterBench paper and public Hugging Face archive listing were verified. The full archive was not downloaded or audited. RouterBench is retained because the existing matched shard was hash-verified and supports a reproducible experiment. RouterArena and Arena preference data were not used in fitting or testing.
