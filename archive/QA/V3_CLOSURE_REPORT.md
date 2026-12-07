# V3 closure verification

This follow-up supersedes the incomplete-item statuses in V3_FINAL_REPORT.md. The V3 research baseline and previously measured results are unchanged.

| Item | Result | Remaining boundary |
|---|---|---|
| Gemini CLI | Adds current session JSONL metadata with measured token categories, append deduplication and independent opt-in local features. Synthetic fixture passed. | Legacy JSON snapshots, rewind interpretation and real user files were not exercised. |
| Privacy | UTC date/source intersection and tombstones tested. Backup recovery verifies a read-only source and writes a new destination. | Recovery does not overwrite the active database and must be selected by the owner. |
| Similar-task evidence | Matching category and nearest prompt length expose linked historical outcomes without stored prompt text. | Coarse metadata similarity. No embedding-based retrieval. |
| Planning constraints | Per-model remaining request quota and exact effort filter integrated. Duration requires at least five observed matching calls and checks p90. | Quotas are user-entered. No automatic account quota, subscription plan allocation or latency guarantee. |
| Public cold start | User-reviewed binary evidence, public URL, exact ID/version/environment and Wilson lower score. Tested rejection of mismatches and stale evidence. | No general trusted score feed. No unsupported benchmark scores were supplied. |
| Provider refresh | Five official entries returned verified in a live public check across OpenAI, Google, Anthropic and DeepSeek. Last good values survive parsing failures. | Qwen, xAI and Mistral remain manual. A valid catalog entry does not establish an account's actual price or quota. |
| Personal output prediction | Optional chronological Ridge model with a training median comparator, exact environment, version and selected mode. Requires at least 30 distinct linked measured tasks before fitting. Tested on synthetic data. | No private history was inspected. Deployment improvement is unverified. |
| Independent token study | 3,795 published model-task records. Bytes/4 input mean absolute error 86.3 tokens. Fixed 500-token output error 2,211.9, with underestimation on 85.1% of records. | Only sampled files from the upstream test split. Evaluated fixed assumptions without training on test labels. |
| Partial-feedback optimization ablation | Five configurations and 100 batch-policy results. All policies had the same budgets and feedback was limited to their own prior selections. In this simulation ML IP routed 17/20 batches at quality 0.532. ML + feedback routed 20/20 at quality 0.553. Applying the reserve yielded 20/20 and quality 0.513. | Conditional means use different feasibility subsets and preferences are simulated. |
| Browser capture | Existing Chromium local pairing and domain fixtures retained. | Real logged-in sites, interactive permissions and long streaming behavior require an authorized browser session to verify. |
| Course release | Appendix B added to the English PDF. Research dashboard surfaces the new results. | Actual roster, recorded video and accessible URL, additional course materials and instructor confirmation remain external dependencies. |

Reproduce the supplementary public experiments with `PYTHONPATH=. python experiments/closure_research.py --archive-prefix /path/to/published-prefix.gz`. Results are `experiments/v3/closure_ablation.csv` and `experiments/v3/closure_token_metrics.csv`. Report generation reads both files. The published-prefix procedure and source are in `research/methodology_v3.md`.

User-controlled launch paths and the existing optional collector schedule remain unchanged. No external deployment, release, push, merge, paid API call or private-chat read was performed.

## Final checks

- 22 automated tests passed. Desktop Playwright reran API cold start, personal evidence unlock, the duration constraint with no matching measured calls, Settings, and mobile routing without horizontal overflow. Three additional offline Demo runs passed with outbound HTTP disabled.
- The PDF contains four body pages and five appendix pages. Nine pages and ten slides were rerendered. The supplemental table and metrics were visually checked, and the source counts were reconciled with the CSV.
- VS Code's isolated extension-host log recorded activation of the development extension. The test did not produce its command-assertion evidence marker, so end-to-end command operation remains unverified.
