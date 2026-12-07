# V2 audit

Starting branch `v2/local-upgrade`, commit `70cec294c6f2d634305f3f6adff9c35802d2cb2c`. Development is on `v2-course-product`. Existing staged work was preserved, including the V1 snapshot. No remote push was made.

| Severity | Finding and files | Resolution and evidence |
|---|---|---|
| High | `research/course_mapping.md` lacked official requirements | Found and read all three guideline pages. Full syllabus and lecture collection remain unavailable. |
| High | `src/data_processor.py` previously depended on manual pickle verification | The preserved staged change verifies the exact bytes before loading. A test confirms unverified bytes never reach the deserializer. Reprocessed the real release. |
| High | `experiments/run_experiments.py` generated 25 infeasible trials out of 30 | Replaced quantile-derived budgets with a sweep around each exact minimum. Original plots and CSVs remain in `experiments/v1/`. |
| High | Descriptive baselines had different constraint coverage | Added shared-constraint greedy and explicit violations for descriptive policies. Competitively constrained assignment tested by full enumeration. |
| High | Robust margin did not correspond to task-level guarantees | Used disjoint validation to choose a margin and retained the original margin for test. |
| Medium | Fixed prior and no learning experiment | Added explicit-outcome and exact-model/category recency weighting. Ran a separate simulated replay. |
| Medium | `app.py` could not import usage metadata, and all tool-required tasks were rejected | Added opt-in metadata sync, dedicated usage tables, and per-configuration tool filtering. |
| Medium | `submission/generate_submission.py` used stale report and slide numbers | Report and deck summaries now read the experiment CSVs. Team roster and share link remain release blockers. |
