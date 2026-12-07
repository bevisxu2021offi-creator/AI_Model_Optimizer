# Adaptive AI Model Router

Local Streamlit application and reproducible IEOR 240 experiment. The router recommends model assignments from estimated cost, a per-task quality floor, model capacity, and evidence from RouterBench or personal ratings. It requires no API key.

## Start the product

Use Python 3.14, the version used for validation. The release ZIP has aggregated training statistics for immediate use.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open http://127.0.0.1:8501. Enter one task per line, review the suggested categories, set the shared budget, and select **Optimize assignments**. RouterBench replay models archived outcomes for 11 historical configurations. The separate API catalog mode uses documented token prices for two API IDs and requires your own category ratings. Enter estimated input and billed output tokens. The model still runs locally.

In **Personal History**, choose the category and exact model used and rate quality from 0 to 1. To import multiple independent ratings, upload a CSV with columns `task_category,model_used,quality_score`. Categories are `math,code,knowledge,reasoning,general`. Preview IDs in **Model Comparison**. The app appends each imported row as an observation, so import each set once. Records persist in `data/personal_history.sqlite`. To use a separate database, set `ROUTER_HISTORY_PATH` before starting Streamlit. To clear all records, use the confirmation checkbox and delete button.

## Reproduce from the public snapshot

The experiment needs task-level data. If absent, download the exact snapshot from the upstream host. Pickle can execute code when loaded. Verify the file hash before processing and use only this trusted file.

```bash
mkdir -p data/raw
curl --fail --location 'https://huggingface.co/datasets/withmartian/routerbench/resolve/7840214/routerbench_0shot.pkl' -o data/raw/routerbench_0shot.pkl
python -c 'import hashlib; from pathlib import Path; p=Path("data/raw/routerbench_0shot.pkl"); assert hashlib.sha256(p.read_bytes()).hexdigest() == "ba4f77f19517610a707c374e99322d7750c30fc4ae7ff5527888595a1e65d36d"'
python src/data_processor.py --raw data/raw/routerbench_0shot.pkl --output data/processed/task_model_performance.csv
python experiments/run_experiments.py
python -m pytest -q
python submission/generate_submission.py
```

The experiment writes results, baselines, and figures under `experiments/`. Runtime depends on the machine. The report takes the results table from CSV. If the experimental design changes, revise the report prose and presentation metrics. To finalize the PDF, fill in the roster and real video URL at the top of `submission/report_source.md` and rerun the generator.

## Release inventory

- `submission/` contains the English PDF and source, eight-slide PPTX, video script, demo runbook, and submission checklist.
- `QA/` contains the review, test evidence, and browser/PDF previews.
- `research/` contains data, literature, market, and course mapping notes.
- `app.py`, `src/`, and `data/` contain the runnable product, solver, and data artifacts.
