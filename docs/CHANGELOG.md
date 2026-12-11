# Changelog

Release notes. The current instructions are in the [README](../README.md).

## V3.6 — suggestions in Chrome's side panel (development)

- Clicking the extension icon opens Chrome's side panel (Chrome 114 or newer) instead of a popup. It stays open across tabs and follows the tab you are on.
- On chatgpt.com, claude.ai and gemini.google.com you allow reading each site's chat box once. While the panel is open it updates when you pause typing (200 ms), attach a file or send. The first line says whether the model selected on the page fits (quiet), or which one to switch to and how (prominent). Below it are one line of reasons and the basis: your ratings plus public benchmarks.
- After you send, the suggestion stays, marked "The question you just sent", until the next question. The extension's own rules answer first; the app's result replaces them when it is connected.
- Nothing is added to chat pages. Reading stops when the panel closes, and sites you have not allowed are never read. Attachments are read as metadata only.
- Rating days use local dates, not UTC. Extension 0.9.0.

## V3.5 — local entry and attachment routing (development)

- Versioned entry settings, separate site consent for in-page drafts, cached offline web rules and paired local results.
- Bounded local attachment metadata handling, explicit web incremental costs, and capped OpenAI text API scenarios.
- Local entry feedback, source checks, and four self-contained offline attachment examples.
- The [V3.5 report](V3_5_REPORT.md) records verification scope and open acceptance criteria.
- Follow-up round: the V3.4 monthly pace note works again for paid picks; a separate API option appears beside an included entry only when intervals separate on a hard task; within a plan, simpler tasks use the lightest model that clears the floor (shared Python/extension data in `shared/plan_tiers.json`); verified-only upgrade suggestions (Claude Free → Pro, Pro → Max); usage outcomes (requests, executable entries, local time, actions, availability, redo rate, linked cost by basis); macOS PDF page pre-fill without parsing, used only after confirmation; the extension says settings come from the app and when they last synced; ChatGPT and Mistral composer selectors updated after a live public-page check. Extension 0.6.12.

## V3.4 — current models, benchmark estimates, models you can use

Details, evidence and limits: [V3_4_REPORT.md](V3_4_REPORT.md); sources: [DATA_SOURCES.md](DATA_SOURCES.md).
- Model catalog from official pricing pages only: 53 records from 10 vendors (2026-12-09), weekly update check with a diff, apply and rollback; promotional prices end on their date; models within 30 days of shutdown are not recommended.
- Starting estimates from LMArena (with attribution) instead of price; the card names the benchmark and date. Artificial Analysis is used only if you download its data with your own key (kept on your computer; no snapshot ships, since redistribution is unverified).
- Task difficulty enters ranking: hard tasks favour quality, easy ones the cheapest good-enough model.
- Settings → Models I can use: subscriptions and API vendors (yes / no only, never a key).
- Multilingual matching model installed up front, from Hugging Face, ModelScope or hf-mirror (pinned SHA-256), or offline from a bundle.
- Alternative cards show quality and cost on two lines; no default $0.01 per-task cap; footer and sync text fixes.
- Pre-merge regression (`QA/v3_4_regression.py`, screenshots in `QA/screenshots/v3_4/regression/`): Lab budget empty by default and Chinese multiselect placeholders; budget-limited picks say so; the catalog check no longer calls aggregator conflicts "updates"; Settings shows the matching model's folder relative to the project; a few generic task words (race condition, 无锁, 高可用, haiku, pull request; weather questions need the web); `run.py` starts Streamlit without the file watcher, which delayed shutdown by 20 s or more. Extension 0.5.2.

## V3.2 — cleanup, simpler interface, runs anywhere

Second round:
- Classifier: new held-out (70) and blind (50) test sets; only generic word-class rules added. Accuracy: original set 100%, held-out 100% (48.6% before), blind 68%.
- Every page and the demo guide are now translated; a test fails on any run of six English words in Chinese mode.
- The recommendation card sits above the form and the intro collapses, so the model name is on the first screen at 1280×900.
- Deploy button hidden (`toolbarMode = "minimal"`); launcher template leftovers removed; `run.py install --foreground`.
- README is the single entry point (quick start merged in; Chrome guide merged into the extension README; notes archived); links are checked by `tests/test_docs.py`.
- Settings → Model catalog: official links to each provider's published evaluations and CSV import of reviewed pass/fail evidence. No scores are invented.

First round:

- One cross-platform launcher, `run.py` (`install / start / demo / stop / sync / uninstall`), with `Install/Start/Demo.command` for Mac and matching `.bat` files for Windows. It replaces eight shell scripts (`install_mac.sh`, `start_mac.command`, `stop_mac.command`, `sync_mac.command`, `uninstall_mac.sh`, `Install_AI_Optimizer.command`, `Launch_AI_Optimizer.command`, `Launch_Demo.command`). A moved project folder rebuilds its `.venv` automatically.
- User data moved out of the project, to the per-user application data folder (`src/paths.py`). The old `data/personal_history.sqlite` is copied over once.
- Python 3.12+, macOS / Windows / Linux, Docker, and a hosted mode for Streamlit Community Cloud.
- New interface: four main pages plus More tools, example tasks, a result card with one-click rating, plain-language reasons and retry buttons when nothing qualifies, Chinese/English.
- New task classifier (`src/classifier.py`): bilingual rules first; the ML model only estimates quality and cost.
- `app.py` split into `src/pages/`; shared loading in `src/state.py`; constants in `src/config.py`. Old QA reports and screenshots moved to `archive/`.
- See [FEATURES.md](FEATURES.md) and [LIMITATIONS.md](LIMITATIONS.md).

## V3.1 — onboarding and daily workflows

- Quick **Recommend** page with priorities, an onboarding flow, **My Usage** reports with HTML/CSV export, and Chrome pairing from Settings (the app runs the bridge itself).
- The pre-V3.2 README described installation with `./install_mac.sh` (macOS 14+, Python 3.14 only) and the app on port 8512, with manual Streamlit runs defaulting to 8501.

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
