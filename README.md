# AI Optimizer V3.1

AI Optimizer recommends an AI model for your task using evidence and a budget you control.

- **Install on Mac:** double-click `Install_AI_Optimizer.command` (macOS 14+, Python 3.14).
- **Start:** double-click `Launch_AI_Optimizer.command`. In Recommend, describe your task and click Recommend.
- **Connect:** Settings → Connect Browser pairs the Chrome extension. Enable log or website sources only as needed.
- **Try offline:** double-click `Launch_Demo.command` after installation.

[快速开始](docs/QUICK_START.md) · [Chrome 配对](docs/CHROME_EXTENSION_GUIDE.md) · [课堂演示](docs/DEMO_GUIDE.md)


Local Streamlit application and reproducible IEOR 240 experiment. Learn cost and quality from historical tasks, then assign models under a budget, quality floor and capacity limits.

![Offline coding recommendation](QA/screenshots/v3/demo-recommendation.png)

- **Install on Mac:** run `./install_mac.sh` with Python 3.14.
- **Start:** double-click `Launch_AI_Optimizer.command`.
- **Offline classroom demo:** double-click `Launch_Demo.command` after installing dependencies.

See [the Chinese user guide](docs/USER_GUIDE.md), [team review notes](docs/TEAM_REVIEW_NOTES.md), and [the final verification report](QA/V3_FINAL_REPORT.md).

## Start the product

Use Python 3.14, the version used for validation. Aggregated training statistics are included for immediate use.

```bash
python3.14 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
streamlit run app.py --server.address 127.0.0.1 --browser.gatherUsageStats false
```

Open http://127.0.0.1:8501. Use **New Task** for one request and **Batch Optimization** for one request per line under a shared budget. RouterBench replay uses training evidence for 11 historical configurations. The separate API catalog uses documented text rates and eligible personal ratings for the selected category. Current configurations with incomplete evidence are visible as candidates.

Use **History** to record feedback or import ratings as CSV with `task_category,model_used,quality_score`. Supported categories are `math,code,knowledge,reasoning,general`. Importing the same file twice leaves the original records in place. View the exact model IDs in **Models**. By default the local SQLite database is `data/personal_history.sqlite`.

## Reproduce from the public snapshot

The experiment needs task-level data. If absent, download the exact snapshot from the upstream host. The data processor verifies the pinned hash before unpacking the local pickle.

```bash
mkdir -p data/raw
curl --fail --location 'https://huggingface.co/datasets/withmartian/routerbench/resolve/7840214/routerbench_0shot.pkl' -o data/raw/routerbench_0shot.pkl
python src/data_processor.py --raw data/raw/routerbench_0shot.pkl --output data/processed/task_model_performance.csv
python experiments/run_v3.py
python -m pytest -q
python submission/generate_submission.py
```

The experiment writes results, baselines, and figures under `experiments/`. Runtime depends on the machine. The report takes the results table from CSV. If the experimental design changes, revise the report prose and presentation metrics. To finalize the PDF, fill in the roster and real video URL at the top of `submission/report_source.md` and rerun the generator.

## Release inventory

- `submission/` contains the English PDF and source, eight-slide PPTX, video script, demo runbook, and submission checklist.
- `QA/` contains the review, test evidence, and browser/PDF previews.
- `research/` contains data, literature, market, and course mapping notes.
- `app.py`, `src/`, and `data/` contain the runnable product, solver, and data artifacts.

## V2 local app on macOS

On macOS 14 or later with Python 3.14, run `./install_mac.sh`. The installer creates a project-local environment and opens the local app on 127.0.0.1. Use `start_mac.command` and `stop_mac.command` for subsequent sessions. `ROUTER_HISTORY_PATH` can point to a separate SQLite file for a demo or test. `./uninstall_mac.sh --keep-data` removes the runtime and preserves history. `--delete-data` explicitly selects database removal.

In **Settings**, enter the specific Claude Code or Codex JSONL path or dedicated log directory you approve, enable the source, save, preview it, and sync. Common roots are `~/.claude/projects` and `~/.codex/sessions`. Log schemas can change between tool versions. The sync reads only user-selected paths, imports supported usage fields, and ignores chat text. No source is enabled by default. The optional `./sync_mac.command enable` installs a user LaunchAgent to sync enabled sources every five minutes and at login. Use `./sync_mac.command disable` to remove it. Closing the local server leaves that explicitly enabled agent active until disabled.

Use **History** to import usage CSV/JSON files with an ISO 8601 timestamp including a timezone. Optional fields include `model_id`, `model_version`, `session_id`, `total_tokens`, `token_measurement`, `actual_cost`, `estimated_cost`, `task_category` and `quality_score`. Imported quality needs `quality_measurement=observed` or `user_rating`. Use a stable `source_event_id` when available. Claude Code and Codex auto-import never infer quality from token counts, retries or session completion. Use **New Task** or **Batch Optimization** to recommend from evidence. Current models with missing scores appear as candidates.

## Research releases

Run `python experiments/run_v3.py` and then `python submission/generate_submission.py`. V1 and V2 outputs are archived. V3 results include prompt classification, quality and cost prediction, constraint-checked routing, cost margins, partial-feedback replay and a token schema audit. See [the course mapping](research/course_mapping_v3.md) and [submission checklist](submission/submission_checklist.md).

## Browser and editor extensions

See [Chrome setup](extensions/chrome/README.md) and [VS Code setup](extensions/vscode/README.md). Chrome uses a paired loopback receiver and estimated counters on individually authorized sites. VS Code provides manual metadata export. Current-model catalog background checks cover five registered OpenAI, Google, Anthropic and DeepSeek entries and run only when enabled in Settings and the optional macOS background sync job is active.
