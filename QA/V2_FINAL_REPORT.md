# V2 verification report

## Research

The official Fall 2026 guidelines were found and reviewed. The project uses course ILP and matching. The proposed outside-class method is a box-robust assignment constraint on learned category means, with margin selection on validation. The full course record was unavailable, so eligibility of this specific variation remains for course staff to confirm.

The pinned RouterBench snapshot was reprocessed after verifying its SHA-256. It returned 36,497 tasks, 401,467 task-model records and 11 historical models. Validation and test each used a separate 3,000-task batch. Original results remain in experiments/v1/. No paid inference was used.

| Method | Feasible in planning | Observed budget exceeded among feasible plans |
|---|---:|---:|
| Binary IP, minimize cost | 10/12 | 2/10 |
| Quality IP | 10/12 | 10/10 |
| Constrained greedy | 9/12 | 4/9 |
| Validation-tuned robust IP | 10/12 | 10/10 |
| Fixed k = 1.96 robust IP | 4/12 | 4/4 |

Minimum estimated budgets were $1.002748 at quality floor 0.50 and $1.095204 at floor 0.55. At 1.5 times the minimum for 0.55, quality IP reached observed quality 0.679933 at cost $1.898463, and constrained greedy reached 0.667267 at $1.652695. Both passed the estimated budget constraint and exceeded the budget on recorded benchmark costs. Returned IP solutions in the recorded run had optimal solver status. Greedy incomplete means the heuristic did not construct a full assignment. Fixed, random, category-best and oracle comparisons are descriptive and carry separate violation indicators.

Validation selected k = 0. At floor 0.55 the original fixed margin makes the problem infeasible even without a budget. Simulated public, equal-history and recency-weighted policies averaged 0.781179, 0.779976 and 0.812871. The replay reveals all alternatives after each task and imposes a preference reversal. The scores measure simulated outcomes.

## Product

V1 supported historical routing, a two-model price catalog and manually entered ratings. V2 adds opt-in Claude Code and Codex adapters, metadata import, additive SQLite schema initialization, recency-weighted explicit outcomes, a seven-provider catalog, tool and environment filters, usage and evidence views, and macOS lifecycle scripts.

| Source | Available when enabled | Boundaries |
|---|---|---|
| Claude Code JSONL | Assistant message/session ID, exact model if logged, token components and timestamp | Missing outcome, duration, retries and invoice stay unknown |
| Codex JSONL | Session, per-call token counts, model and reasoning effort where logged | Cumulative-only records are skipped |
| Metadata CSV/JSON | Supplied measured or estimated tokens, labeled outcomes and costs | API-equivalent cost estimates cover compatible OpenAI Responses counts when cache input is explicit |
| ChatGPT, Claude and Gemini browser apps | No live connection | Tokens and model metadata unavailable automatically |
| Gemini CLI and generic VS Code agents | No direct collector | User can import compatible metadata |

The catalog retains provider sources and check dates. Models with unverified separate output caps stay out of formal recommendations. Verified public outcome evidence for current exact model IDs remains incomplete. The app shows candidates and uses personal evidence when available. Planning token estimates use an input byte heuristic and historical category output when available. Tool fees, retries, subscriptions and human rework are outside the cost estimate. The insights view describes grouped evidence and sample coverage.

## Executed checks

- 11 automated tests passed. Coverage includes assignment with competing capacity against full enumeration, budget and eligibility, missing evidence, robust bounds, invalid inputs, rejecting unverified pickle, history migration, incremental and repeated imports, log mutation, incomplete logs, pause and resume, exact-model recency and cached API cost.
- Playwright ran against a loopback server with a throwaway SQLite database. Checks covered desktop and mobile routing, zero-budget error, navigation, usage import and deduplication, dashboard refresh, cold start and unlocking a model with an exact-ID rating. The mobile router had no page-wide horizontal overflow. Screenshots are in QA/screenshots/. Loading-state timing and exhaustive device and accessibility coverage remain open.
- macOS 15.0 arm64 with Python 3.14 passed clean dependency installation, localhost health check, start, stop and keep-data uninstall in a temporary copy. The delete-data option was exercised on a separate synthetic database. The optional LaunchAgent imported a synthetic log and was then disabled and removed. No personal logs or accounts were connected.
- The report and deck were rendered and visually reviewed. The report has four body pages and five appendix pages. The eight-slide deck was rendered with LibreOffice. Recheck the final PDF after entering the roster and recording link.

## Remaining work

- Enter the confirmed 3–6 member roster and real 5–10 minute video URL. Confirm the outside-class variation with course staff and check page guidance for the actual team size.
- Validate provider format coverage on explicitly authorized real files. Add supported adapters for Gemini CLI, VS Code providers and web chat. The Chrome extension, local gateway and menu bar app remain unimplemented.
- Validate personal recommendations with chronological outcomes. Add stronger current-model public evidence, subscription billing and limits, and outcome confidence calibration. Current prior and recency defaults are illustrative.
- Confirm redistribution rights before sharing raw RouterBench. This branch keeps task-level files local and provides reproduction steps from the pinned upstream release.
