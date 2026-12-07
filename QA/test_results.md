# Verification matrix

| Case | Evidence | Status |
|---|---|---|
| Benchmark math task at cold start | Browser automated solve and default category | Pass |
| Coding plus math batch | Browser two-task input, optimize and render results | Pass |
| Zero budget | Browser explicit infeasibility and unit regression | Pass |
| Tool-dependent search and PDF editing | Browser displays unsupported tool warning for both prompts | Pass |
| Solver correctness | Enumerated three-task problem agrees with HiGHS objective | Pass |
| Strict quality floor and missing model evidence | Unit model fixture rejects low robust bound and unrated candidate | Pass |
| CSV import and feedback entry | Browser uploads a synthetic rating and submits the feedback form | Pass |
| Persisted history and deletion | Browser reload preserves ratings and confirmed deletion restores cold start | Pass |
| API mode cold start and rated candidate | Browser verifies eligibility changes with synthetic rating and subsequent deletion | Pass |
| Desktop and mobile render | Edge desktop and 390 px mobile with screenshots | Pass |
| Browser with no provider credential | Tests ran with the local app and fixture database | Pass |
| Measured gains on real personal history | No real dataset or prospective trial | Pending |
| Live provider and tool use | Outside local MVP | Pending |
| Full 20-case automated coverage from original brief | Standalone brainstorming, writing and provider outage simulations were not separately exercised | Partial |

Run unit tests with `python -m pytest -q`. Browser script targets port 8512 on loopback. Start the app with a disposable `ROUTER_HISTORY_PATH` because the script exercises history deletion. Use `python -m pip install playwright` and either install its Chromium or set `ROUTER_BROWSER_PATH` to an existing Chromium-based executable. Then run `python QA/browser_check.py` from the project root.
