# Quality assurance report · December 7, 2026

## Data and reproducibility

The local RouterBench 0-shot file matched the public upstream SHA-256. A clean rebuild reproduced all model IDs, task IDs, categories, split labels, costs and quality outcomes. There are 36,497 tasks, 401,467 matched outcomes, and 11 historical models. Split sizes are 25,496 / 5,419 / 5,582. See the [data cleaning audit](../../research/data_cleaning_report.md) for data limitations and provenance.

The experiment ran repeatedly on 3,000 held-out tasks. The 30 result rows and five baseline rows reproduced, excluding solver timing. Infeasibility is recorded for 25 rows. Costs used to set budgets come from training outcomes. Held-out outcomes enter evaluation after routing. The Oracle uses held-out outcomes by definition.

## Mathematics and results

Three unit checks passed, including comparison with complete enumeration on a three-task constrained instance. Another test verifies that insufficient budget, a strict robust floor, or missing quality evidence cannot produce an invalid assignment. The quality-floor sweep shows feasible robust optimization at floor 0.50 and no feasible robust result at 0.55. The report distinguishes estimated floors from observed failures.

## Product and visual review

Playwright exercised the browser workflow on Edge using synthetic ratings and an isolated SQLite file. See the [test matrix](test_results.md) and screenshots in this folder. The application has a benchmark cold start and a separate API catalog with two entries. Account availability and personal predictive improvement remain unverified.

The four PDF pages were rendered individually and visually reviewed. The first render exposed a missing combining glyph in equations. The released PDF uses plain math symbols supported by the embedded report font. The eight slides were converted and reviewed as a contact sheet. Their review images are in `QA/screenshots/`.

## Submission gates

Team roster and size, a real video URL, and authoritative course requirements are pending. The report contains explicit fields at the top. Record the video with the actual team, fill those fields, re-render the PDF, and verify how the course asks you to submit it.
