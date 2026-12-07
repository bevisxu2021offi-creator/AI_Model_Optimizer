# AI Optimizer

AI Optimizer recommends which AI model to use for a task. It works from local evidence, under a budget and quality bar that you set.

![Recommend page](QA/screenshots/v3_1/after/recommend.png)

[中文使用指南](docs/USER_GUIDE.md) · [Quick start](docs/QUICK_START.md) · [Changelog (V2, V3)](docs/CHANGELOG.md)

## Install on a Mac (one click)

Requirements: macOS 14 or later and Python 3.12 or later from [python.org](https://www.python.org/downloads/).

1. Double-click `Install_AI_Optimizer.command`. It creates `.venv`, installs the dependencies and opens the app.
2. After that, double-click `Launch_AI_Optimizer.command` to start the app. It opens http://127.0.0.1:8512.
3. To stop the app, run `./stop_mac.command`.

If macOS blocks a `.command` file the first time, right-click it and choose **Open**.

## Manual install (macOS, Windows, Linux)

You need Python 3.12 or later. Run these commands from the project folder.

macOS / Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Windows (PowerShell):

```powershell
py -3.12 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

Open http://127.0.0.1:8512. The port comes from `.streamlit/config.toml`.

If PowerShell refuses to run `Activate.ps1`, run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned` once, or skip activation and call `.venv\Scripts\python.exe -m streamlit run app.py` directly.

### Where your data lives

Your history is a SQLite file outside the project folder. Moving or reinstalling the project does not touch it.

| System | Default location |
| --- | --- |
| macOS | `~/Library/Application Support/AI Optimizer/personal_history.sqlite` |
| Windows / Linux | `~/.ai-optimizer/personal_history.sqlite` (on Windows `~` is `C:\Users\<you>`) |

Set `ROUTER_DATA_DIR` to use another folder, or `ROUTER_HISTORY_PATH` to point at one specific database file. An older `data/personal_history.sqlite` inside the project is copied over automatically the first time, and the original is kept.

## Offline demo

The demo uses synthetic data and a bundled model snapshot, so it needs no network after installation. It never touches your own history.

- Mac: double-click `Launch_Demo.command`. It opens http://127.0.0.1:8514. Stop it with `./stop_mac.command --demo`.
- Any system: set `ROUTER_DEMO=1`, then run Streamlit on port 8514:

  ```bash
  ROUTER_DEMO=1 python -m streamlit run app.py --server.port 8514        # macOS / Linux
  ```

  ```powershell
  $env:ROUTER_DEMO="1"; python -m streamlit run app.py --server.port 8514   # Windows
  ```

Click **Reset Demo** in the sidebar to restore the sample data. See [the demo guide](docs/DEMO_GUIDE.md).

## Chrome extension

1. Open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and choose `extensions/chrome`.
2. Copy the **Extension ID** from the extension's Settings.
3. In the app, open **Settings → Connect Browser**, paste the ID and click **Create pairing code**.
4. Paste the code into the extension's Settings and click **Save pairing**.

The app runs the local bridge itself. Full details are in [extensions/chrome/README.md](extensions/chrome/README.md).

## FAQ

**I moved or copied the project folder and it no longer starts.**
`.venv` stores the absolute path of the folder it was created in. On a Mac, `Launch_AI_Optimizer.command` detects this, rebuilds `.venv` and starts the app. With a manual install, delete `.venv` and repeat the manual install steps. Your history is stored outside the project folder, so it is kept either way.

**"Port 8512 is in use".**
Another copy of the app, or another program, is using the port. Stop the other copy (`./stop_mac.command`) or pick a free port:
`ROUTER_PORT=8520 ./Launch_AI_Optimizer.command` on a Mac, or `python -m streamlit run app.py --server.port 8520` anywhere.
"Browser bridge port is busy" means port 8515 is taken, usually by a hand-started `browser_bridge`. Close it and reload the page.

**Which Python version do I need?**
3.12 or later. CI tests 3.12 and 3.14. Check your version with `python3 --version` (on Windows, `py --version`). On a Mac with several versions installed, choose one with `ROUTER_PYTHON=/path/to/python3.12 ./install_mac.sh`.

## Reproducing the research

The research notes, methodology and course mapping are in [research/](research/). The report, slides and demo plan are in [submission/](submission/).

The experiment needs the task-level RouterBench snapshot. The data processor checks its pinned hash.

```bash
python -m pip install -r requirements-dev.txt
mkdir -p data/raw
curl --fail --location 'https://huggingface.co/datasets/withmartian/routerbench/resolve/7840214/routerbench_0shot.pkl' -o data/raw/routerbench_0shot.pkl
python src/data_processor.py --raw data/raw/routerbench_0shot.pkl --output data/processed/task_model_performance.csv
python experiments/run_v3.py
python -m pytest -q
python submission/generate_submission.py
```

Results, baselines and figures are written to `experiments/`. Start from [research/methodology_v3.md](research/methodology_v3.md) and [submission/submission_checklist.md](submission/submission_checklist.md).

## License

[MIT](LICENSE)
