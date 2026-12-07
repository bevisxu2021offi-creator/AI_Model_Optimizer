# Demo runbook

1. Start the app with a dedicated SQLite path, for example `ROUTER_HISTORY_PATH=/tmp/ieor240-demo.sqlite ./start_mac.command`. Leave background sync disabled for the recording.
2. Open **New Task**, keep RouterBench replay, and optimize the default math task. Show the estimate and evidence count.
3. Open **Batch Optimization**. Enter the following two lines, set the estimated budget to $0.05 and click **Optimize assignments**.

   ```text
   Help me solve a probability problem.
   Debug a complex Python script.
   ```

4. Set the budget to zero and click again. Show the infeasibility message.
5. Save the following as `demo-usage.csv`. Import it in **History**, open **AI Usage**, and select **All time**. This row is synthetic.

   ```csv
   timestamp,source_event_id,model_id,task_category,total_tokens,token_measurement
   2026-12-07T12:00:00Z,demo-1,demo-model,code,321,measured
   ```

6. Open **Settings** to show source authorization and pause controls. Keep personal log directories disconnected during recording.
7. Open **Research** and point to the feasible budget frontier. Explain that the API models on **Models** are separate from historical benchmark models.
