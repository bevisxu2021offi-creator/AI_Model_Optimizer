# RouterBench snapshot audit

The source is the public 0-shot shard at Hugging Face revision `7840214` (99,567,659 bytes). The local SHA-256 matched the upstream LFS identifier, `ba4f77f19517610a707c374e99322d7750c30fc4ae7ff5527888595a1e65d36d`. The repository declares MIT for its code. The dataset card does not establish a blanket license for all component benchmarks. The release includes derived statistics and results and points to the upstream dataset for reproduction.

The processor pivots each task into 11 task-model rows, keeps the source benchmark label, maps it to one of five broad categories, and preserves numeric scores and reported costs. Quality scores include partial credit. Underlying collection dates, per-call latency, and token counts are unavailable for this shard. The rebuilt routing columns match the previous snapshot row for row.

The reconstructed data contains 401,467 rows, 36,497 task IDs, 11 observations per task, zero duplicate (task ID, model ID) pairs and no missing IDs, splits, model IDs, costs, or scores. The split counts are 25,496 train, 5,419 validation, and 5,582 test. Identical task IDs stay within one split. This audit does not establish benchmark-template or semantic deduplication across tasks.

Sources
- https://huggingface.co/datasets/withmartian/routerbench/tree/7840214
- https://github.com/withmartian/routerbench
- https://arxiv.org/abs/2403.12031

## V2 source and use check

The pinned 0-shot release URL responded successfully, and the local file matched SHA-256 `ba4f77f19517610a707c374e99322d7750c30fc4ae7ff5527888595a1e65d36d`. The processor hashes the same bytes it deserializes. Reprocessing reproduced 401,467 model-task rows, 36,497 distinct tasks and all three recorded split sizes. The GitHub code repository declares MIT. The pinned Hugging Face dataset card does not declare a separate dataset license and combines tasks from other benchmarks. The project keeps raw and long-form data local and points to the original release for reproduction.

LLMRouterBench reports task-level outcomes for 13 flagship and 20 lightweight models over 21 datasets. It is suitable for a separate study after reviewing per-file terms and matching scoring scales and model IDs. No LLMRouterBench outcomes were pooled with RouterBench or used to populate the current-model quality catalog.

Sources

- https://huggingface.co/datasets/withmartian/routerbench/tree/7840214
- https://github.com/withmartian/routerbench
- https://aclanthology.org/2026.findings-acl.1881/
