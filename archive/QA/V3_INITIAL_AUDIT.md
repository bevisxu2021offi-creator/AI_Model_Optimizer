# V3 baseline audit

Branch created from V2 commit `9a375583eac383a0c0c1f3e0d30c0067f6525077`. The working tree was clean. V1 is preserved under experiments/v1 and the V2 research snapshot under experiments/v2. Git retains original V2 submission files.

| Priority | Problem and V2 file | Expected behavior and implemented change | Verification |
|---|---|---|---|
| P0 | Category means in `src/performance_estimator.py` | Add prompt-only ML comparisons and run predictors through the same IP solver | Prediction metrics, numeric snapshot and held-out routing CSV |
| P0 | V2 robust quality margin selected zero | Retain V2 result and test validation-calibrated cost reserves | Separate calibration/selection partitions and complete test results |
| P0 | Replayed policies saw every outcome | Expose selected outcomes only | Chronological policy-specific replay CSV |
| P0 | Live demo depended on handwritten setup | Add isolated DB, frozen model, presets, source fixtures and reset | Playwright runs documented in final report |
| P0 | Team roster and video pending | Keep visible submission blockers | Rendered first page |
| P1 | Log collector reads changed files from start | Persist cursor, inode, boundary check and parser context | Append, truncate and partial-record tests |
| P1 | Usage and recommendation disconnected | Explicit task/recommendation rows and usage linking | Actual model remains distinct in test |
| P1 | No Chrome extension | Opt-in per-domain candidate implementation with write-only bridge | Fixture and authenticated HTTP tests |
| P1 | Static model registry | Verify exact OpenAI catalog entry and keep last accepted record on failure | Live public fetch and parser fixtures |
| P1 | Deleted events may reappear | Store tombstones on deletion | Tests rebuild cursor without resurrecting old ID |
| P2 | No VS Code adapter | Manual usage metadata export command | Syntax check only; no provider chat interception |
