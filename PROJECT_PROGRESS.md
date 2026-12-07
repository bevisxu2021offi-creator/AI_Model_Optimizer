# Project progress

- V1 and V2 research results are preserved in experiments/v1 and experiments/v2.
- V3 extends V2 on the local v3-final-release branch. It adds prompt-level prediction, constrained held-out routing and validation-calibrated cost reserves, plus the isolated classroom mode.
- User-facing operation is described in docs/USER_GUIDE.md. Research methods are in research/methodology_v3.md. Limitations and tests are in archive/QA/V3_FINAL_REPORT.md.
- Course status is **Ready for Team Completion**. The PDF still requires the confirmed team roster and real accessible video link. Ask course staff to confirm the outside-class extension.
- Release plan: review the local diff against 9a37558, verify that raw data, SQLite and runtime files are excluded, then publish a branch and review a PR into main only after the owner authorizes it.
