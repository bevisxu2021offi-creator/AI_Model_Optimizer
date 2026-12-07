# Data Dictionary

| Field | Type | Description |
|---|---|---|
| task_id | string | Original RouterBench sample identifier |
| prompt | string | Task prompt |
| source_category | string | Original benchmark name |
| task_category | string | Project mapping: math, code, knowledge, reasoning, or general |
| model_id | string | Historical model identifier |
| model_version | string | Historical snapshot label |
| quality_score | float | Observed task score in [0, 1], including partial credit |
| cost | float | Reported task inference cost in USD |
| data_source | string | Public source name |
| collection_date | string | Upstream collection date, unknown for this snapshot |
| split | string | train, validation, or test |

## Local usage

`usage_events` stores normalized metadata keyed by `(source, source_event_id)`. Unknown values are SQL NULL. Claude Code represents uncached input, cache reads and cache creation separately. Codex reported totals are preserved without re-adding cached or reasoning subsets. Cost columns distinguish actual and estimated values, and explicit quality labels distinguish observed outcomes from user ratings. `data_sources` stores source consent and last sync status. `sync_state` holds file digests. The original `history` table remains available to the feedback interface.
