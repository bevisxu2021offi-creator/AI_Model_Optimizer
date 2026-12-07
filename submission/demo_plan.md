# Offline presentation runbook

Install once by double-clicking `Install.command` (or `python3 run.py install`). On presentation day double-click `Demo.command`. The demo uses port 8514 and its own demo.sqlite in the data folder. The model snapshot and numerical results are bundled.

1. **AI Usage.** Expect two synthetic events and 1,274 measured-in-fixture tokens. Click **Run Sample Collectors**. The second import should report zero new records. Explain that the same parsers handle authorized local logs.
2. **New Task.** Select **Coding**, click **Load task preset**, and keep **RouterBench text ML**. Click **Optimize assignments**. Read the predicted quality, cost and selected historical model ID from the running app. The budget and prediction can change the result.
3. **Batch Optimization.** Click **Load batch preset** and optimize the three tasks. Lower the budget to zero and show the infeasibility message. Restore the budget before continuing.
4. **History.** Choose the category and exact historical model shown in the recommendation. Change the rating and press **Save rating**. Repeat the recommendation and point to the additional feedback count or explain why the model did not change.
5. **Research.** Show class prediction metrics and the budget plots. Explain the comparison at floor 0.10 and the matched-batch count.
6. **Reset Demo** restores the two synthetic rows and clears demo feedback, while the main app uses a separate database.

If the app cannot open, use the screenshots in QA/screenshots/v3_1/after (older ones in archive/QA/screenshots/v3) and the rendered slides. If port 8514 is occupied, launch with `ROUTER_PORT=8516 python3 run.py demo`. To stop the process, run `python3 run.py stop --demo`.

## V3.1 presenter update

Start with the **Guided demo** sidebar. Under **Recommend**, load the example and run the actual optimizer. Point out the preview label and cost, then open **View alternatives**. The original batch and held-out research views remain available. Display the offline demo label when discussing usage and feedback.
