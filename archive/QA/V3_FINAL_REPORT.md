# V3 final review

Course status: **Ready for Team Completion**. The assessment build is on local branch `v3-final-release`, based on V2 commit `9a37558`. V1 and V2 results are archived. No V3 remote push or merge was made.

## Research results

The verified RouterBench zero-shot file supplied 36,497 tasks, 11 historical model IDs and 401,467 paired rows. Train-only character IDF and Ridge fit 25,486 prompts after exact normalized de-duplication against validation and test. The test predictor metrics cover 5,582 prompts. Assignment uses the same seeded 3,000 task IDs as V2 and 20 separate budgets. The main sweep has 5,760 rows. The reduced floors were added after the initial feasibility pilot and should be interpreted as exploratory. Test outcomes did not fit predictors or determine margins. The LLMRouterBench archive prefix audit found prompt and completion counts in 3,795 rows from 15 test files in one coding dataset. Those rows were not used to fit a token predictor.

| Held-out measure | Reference | V3 |
|---|---:|---:|
| Category macro F1 | Rules 0.286 | Logistic 0.979 |
| Quality MAE | Category mean 0.368 | Ridge 0.322 |
| Cost MAE (USD/call) | Category mean 0.000306 | Ridge 0.000107 |
| Observed quality of top-ranked prediction | Category mean 0.778 | Ridge 0.760 |

At floor 0.10 and 1.5× reference budget, category IP solved 20/20 batches and both ML IP variants solved the same 17. In those matched batches category IP scored 0.526, nominal ML IP scored 0.539, constrained greedy scored 0.513 and cost-robust ML IP scored 0.500. Observed overspends went from 11/17 with nominal ML to 0/17 with the reserve. This is one exploratory setting. The 90% cost residual quantile was selected on validation. Conditional rankings and time-limited feasible incumbents are retained in the raw experiment output.

The partial-feedback simulation yielded 0.722 public-only, 0.756 equal-history and 0.759 recency-weighted mean quality. Every policy saw only its chosen outcome after selecting. These are simulated trajectories, and the method has not been evaluated on real personal workload outcomes.

The course methods are integer programming, matching, capacity and sensitivity analysis. The proposed outside-class extension is box-robust budgeting with residual calibration. Full course coverage and instructor acceptance are outstanding.

## Feature matrix

| Feature | State | Evidence and limits |
|---|---|---|
| Historical text ML + exact assignment | Implemented and Tested | `src/ml/prediction.py`, `src/optimizer.py`, 5,760 rows and offline execution. Historical model evidence only |
| Claude Code and Codex opt-in JSONL | Implemented and Tested | Metadata parsers and incremental cursors tested on synthetic logs. Provider token counters are measured where present |
| Task feature opt-in | Implemented and Tested | Local rule-derived category, difficulty, length and tools. No raw prompt in the fixture's stored representation |
| Task/recommendation/execution linkage | Implemented and Tested | Explicit link and labeled feedback use the actual model, with prior benchmark shrinkage or exact-model evidence |
| Local SQLite migration and deletion | Partially Implemented | Additive schema, pre-V3 backup and per-source/event tombstones. No time-range purge or automated rollback command |
| Chrome MV3 package | Implemented and Tested | ChatGPT, Claude and Gemini fixture adapters. Chromium package pairing and ChatGPT fixture import tested with one pregranted fixture host. Live websites and interactive permission dialogs remain unverified. Browser tokens are estimates |
| VS Code extension | Implemented but Not Independently Tested | Manual metadata export and app shortcut. Syntax check passed. No agent chat or token hook |
| Gemini CLI | Not Implemented | Generic CSV/JSON import remains available |
| Catalog updater | Partially Implemented | Official live document check for one exact OpenAI snapshot succeeded. Manual or optional daily/weekly checks. Unit tests cover stale parser fallback. Other providers remain manually sourced |
| Current-model cold start | Partially Implemented | Candidates are visible, and a personal category rating unlocks a verified API configuration. No transfer of historical model quality |
| Personal output planning | Partially Implemented | Measured same-category output median when available, including a per-model median with five measurements. Simulator does not establish real-world effectiveness |
| Subscription optimization and time/SLA | Not Implemented | No general tier, quota, mode-specific quality or latency model |
| Offline classroom mode | Implemented and Tested | Three consecutive Playwright flows with external requests blocked, no API key, real frozen model and solver, fixture dedup and reset |
| Course artifacts | Implemented and Tested | PDF, ten-slide PPTX, shared numeric prose, English video script and demo plan. Team roster, actual video URL and staff confirmation are blocked on team action |

## Test execution

- 17 unit/integration tests passed on macOS 15.0 arm64, in addition to Playwright desktop and mobile smoke checks.
- The app's desktop API mode showed unverified cold-start choices, accepted an exact-model rating, and returned an eligible assignment afterward. Mobile replay routed without document-wide horizontal overflow.
- The V3 installation smoke test used a temporary directory and separate synthetic database. Clean dependency install, startup health check, stop and both uninstall modes passed. A fixture-only LaunchAgent ran and was disabled. A broad initial staging copy included the local SQLite file. The temporary copy was removed without opening it, and the original file was left in place.
- Browser tests for three source DOM fixtures checked disabled/enabled capture and no duplication after a repeated render. The Chromium package test paired to a temporary bridge and toggled one pregranted fixture domain. Python bridge tests rejected a wrong secret, wrong origin and unexpected payload text.
- The source check for OpenAI fetched the public documentation over TLS. Token, price and capability data remain separate from measured user outcomes.
- The PDF and PPTX were exported and rendered in PyMuPDF and LibreOffice respectively. See QA/screenshots/v3 for page/slide previews, offline demo and product views.
- Native UI packaging is outside this release. Browser marketplace publishing and live account data collection were not attempted.

## Follow-up

See [V3 closure verification](V3_CLOSURE_REPORT.md) for the updated status of Gemini CLI, catalog refresh, personal routing constraints, privacy management, and supplementary experiments.
