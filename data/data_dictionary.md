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
