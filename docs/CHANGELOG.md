# Changelog

Release notes for versions before V3.1. The current instructions are in the [README](../README.md).

## V3 — research and offline product

- Prompt classification, quality and cost prediction, constraint-checked routing, cost margins, partial-feedback replay and a token schema audit.
- Reproduce: `python experiments/run_v3.py`, then `python submission/generate_submission.py`. V1 and V2 outputs are archived.
- Offline classroom demo (`Launch_Demo.command`, port 8514, `.runtime/demo.sqlite`).
- Pages: **New Task** for one request, **Batch Optimization** for one request per line under a shared budget. RouterBench replay uses training evidence for 11 historical configurations. A separate API catalog uses documented text rates and eligible personal ratings for the selected category. Current configurations with incomplete evidence are shown as candidates.
- Current-model catalog checks cover five registered OpenAI, Google, Anthropic and DeepSeek entries. They run only when enabled in Settings and the optional macOS background sync job is active.
- See [course mapping](../research/course_mapping_v3.md) and the [final report](../archive/QA/V3_FINAL_REPORT.md).

## V2 — local app on macOS

- `./install_mac.sh` creates a project-local environment and opens the app on 127.0.0.1. `start_mac.command` / `stop_mac.command` for later sessions. `./uninstall_mac.sh --keep-data` removes the runtime and keeps history. `--delete-data` also removes the database.
- `ROUTER_HISTORY_PATH` points to a separate SQLite file for a demo or test.
- **Settings** log sources: enter the specific Claude Code or Codex JSONL path or log directory you approve (common roots: `~/.claude/projects`, `~/.codex/sessions`), enable, save, preview and sync. Only user-selected paths are read. Supported usage fields are imported and chat text is ignored. No source is enabled by default.
- `./sync_mac.command enable` installs a user LaunchAgent that syncs enabled sources every five minutes and at login. `./sync_mac.command disable` removes it.
- **History** imports ratings as CSV (`task_category,model_used,quality_score`, categories `math,code,knowledge,reasoning,general`) and usage as CSV/JSON with an ISO 8601 timestamp including a timezone. Optional fields: `model_id`, `model_version`, `session_id`, `total_tokens`, `token_measurement`, `actual_cost`, `estimated_cost`, `task_category`, `quality_score`. Imported quality needs `quality_measurement=observed` or `user_rating`. Use a stable `source_event_id` when available. Imports are idempotent. Auto-import never infers quality from token counts, retries or session completion.
- The Chrome extension originally paired through a manually started bridge (`python -m src.collectors.browser_bridge EXTENSION_ID`). The VS Code extension provides manual metadata export.
- See the [V2 final report](../archive/QA/V2_FINAL_REPORT.md).
