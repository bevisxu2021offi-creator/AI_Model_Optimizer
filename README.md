# AI Optimizer

> **模型目录快照：2026-12-09**（10 家厂商、53 条记录、当天可推荐 47 个模型；价格只来自官方页面）。效果评估数据：LMArena 2026-11-22（Artificial Analysis 的数据不随项目附带，可用自己的 key 在本机下载）。来源与许可见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。
> **Catalog snapshot: 2026-12-09** (10 vendors, 53 records, 47 models recommendable that day; prices from official pages only). Benchmarks: LMArena 2026-11-22 (Artificial Analysis data is not shipped; download it on your computer with your own key).

Describe a task and AI Optimizer recommends the AI model that best fits your budget and quality bar. It runs from local evidence on your own computer.

- **在线试用**：还没有部署（需要账号），请按下面的步骤在本机运行。
- **Chrome 插件固定 ID**：`hnhomgmlgdcnbehhmifcoedahhcdgbfa`（插件文件夹换位置也不会变）

![Recommend page](QA/screenshots/v3_3/after/a-02-result.png)

[中文快速开始](#快速开始中文) · [中文使用指南](docs/USER_GUIDE.md) · [Documentation](#documentation) · [Changelog](docs/CHANGELOG.md)

## 快速开始（中文）

1. **安装**：需要 Python 3.12 或更高版本。Mac 双击 `Install.command`，Windows 双击 `Install.bat`，其他系统运行 `python3 run.py install`。首次安装会下载依赖，装好后直接打开应用。
2. **打开**：以后双击 `Start.command` / `Start.bat`，或运行 `python3 run.py start`。浏览器打开 http://127.0.0.1:8512。启动窗口要保持打开，按 Ctrl-C 停止；也可以运行 `python3 run.py stop`。
3. **推荐**：在首页输入你想让 AI 做的事，或点一个示例，再点「推荐模型」。卡片会显示推荐的模型（都是今天能用的）、一句理由、把握高 / 中 / 低和预计花费。点「复制提问并打开 …」，会复制你的提问并打开对应网站。
4. **反馈**：下次打开时会问上次用得怎么样（好 / 一般 / 不好 / 没用），一次点击；每次评价都会让以后的推荐更准。任务类型不对时，在「为什么这样推荐」里改。
5. **连接与查看**：在 Chrome 里加载 `extensions/chrome`，点插件里的「连接 AI Optimizer」，再在网页上点「允许」即可（见[插件说明](extensions/chrome/README.md#中文说明)）。在「设置 → 连接其他来源」里可以一键启用本机的 Claude Code / Codex / Gemini CLI、导入 ChatGPT / Claude 官方导出、连接 API 用量；在「用量」查看本月花费和月底预测。右上角可以切换中文 / English。
6. **更新**：Mac 双击 `Update.command`，Windows 双击 `Update.bat`，或运行 `python3 run.py update`。它在原文件夹里更新代码，你的数据、已装好的依赖和插件连接都保留；还开着的旧版本会被自动关掉。插件下次打开时会自己载入新版本，**不要移除插件、也不要重新加载另一个文件夹**（移除插件会清掉它保存的连接，需要再点一次「连接」）。

推荐永远来自当前模型目录（默认每周检查官方页面，有变化先给你看差异，点「应用」才生效）。还没有你的评价时，初始估计来自公开评测（LMArena；如果你在设置里用自己的 key 下载了 Artificial Analysis 数据，也会用上），卡片上写明依据和日期；评测里没有的模型才按价格档次估计。难题优先效果，简单题在够用的前提下取最便宜的。在「设置 → 我能用的模型」里勾选你的订阅和 API，推荐只从你能用的模型里挑。任务需要联网或编辑文件时，工具限制不会被放宽。V3.4 的问题、做法、证据与局限见 [docs/V3_4_REPORT.md](docs/V3_4_REPORT.md)，V3.3 见 [docs/V3_3_REPORT.md](docs/V3_3_REPORT.md)，更详细的使用说明见[使用手册](docs/USER_GUIDE.md)。

## Install

You need **Python 3.12 or later** ([python.org](https://www.python.org/downloads/)). Pick one of three ways.

### 1. Mac: double-click

1. Double-click **`Install.command`**. It creates `.venv`, installs the dependencies and opens the app.
2. Next time, double-click **`Start.command`**.

If macOS blocks a `.command` file the first time, right-click it and choose **Open**. Windows users can double-click `Install.bat` and `Start.bat` instead.

### 2. Any system: command line

```bash
python3 run.py install     # Windows: py run.py install
python3 run.py start       # later sessions
python3 run.py stop
```

`run.py` only needs the standard library. It creates `.venv`, installs `requirements.txt` and starts the app with `python -m streamlit`. Prefer plain Streamlit? This works too:

```bash
python3 -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

### 3. Docker

```bash
docker build -t ai-optimizer .
docker run --rm -p 8512:8512 -v ai-optimizer-data:/data ai-optimizer
```

History is kept in the `ai-optimizer-data` volume. The Chrome extension cannot reach a bridge inside a container, so use options 1 or 2 if you need it.

Every option opens **http://127.0.0.1:8512**.

## Get started in 3 steps

1. **Describe the task.** Type it, or click an example (*Write code*, *Write an email*, *Solve a math problem*).
2. **Click Recommend.** You get one model with a one-line reason, its estimated cost and quality, and a button that opens the provider. The detected task type is shown; change it if it is wrong and the recommendation updates.
3. **Say how it went.** Click *Good*, *Okay* or *Poor* once. Future recommendations use your ratings.

Everything else is one level down: **My Usage** (charts and exports), **Models**, **Settings** (connect Chrome or local logs, data, model catalog, personalization), and **More tools** (advanced routing, batch optimization, history, insights, research). Switch between 中文 and English in the sidebar.

**Offline demo:** double-click `Demo.command` / `Demo.bat`, or run `python3 run.py demo`. It opens http://127.0.0.1:8514 with synthetic data and a 6-step guide, and never touches your history. See [the demo guide](docs/DEMO_GUIDE.md).

**Chrome extension** (fixed ID `hnhomgmlgdcnbehhmifcoedahhcdgbfa`): copy `extensions/chrome` to a permanent folder (not Downloads) and load it in Developer mode. In **Settings → Connect tools** the ID is already filled in: create a pairing code and paste it into the extension. Details are in [extensions/chrome/README.md](extensions/chrome/README.md).

## FAQ

**I moved or copied the project folder and it stopped working.**
`.venv` remembers the folder it was created in. `Start.command` / `python3 run.py start` notices this, rebuilds `.venv` and starts the app. If you start Streamlit by hand, delete `.venv` and install again. Your history is not in the project folder, so it is not affected.

**"Port 8512 is in use".**
Another copy of the app, or another program, is using the port. Stop the other copy with `python3 run.py stop`, or choose a free port: `ROUTER_PORT=8520 python3 run.py start` (Windows PowerShell: `$env:ROUTER_PORT=8520; py run.py start`). "Browser bridge port 8515 is already in use" means a hand-started `browser_bridge` or a second copy of the app is running. Close it and reload.

**Which Python version do I need?**
3.12 or later. CI tests 3.12 and 3.14 on Ubuntu and macOS. Check yours with `python3 --version` (Windows: `py --version`). To use a specific interpreter: `ROUTER_PYTHON=/path/to/python3.12 python3 run.py install`.

**Where is my data?**

| System | Folder |
| --- | --- |
| macOS | `~/Library/Application Support/AI Optimizer/` |
| Windows | `%APPDATA%\AI Optimizer\` |
| Linux | `~/.local/share/ai-optimizer/` (or `$XDG_DATA_HOME/ai-optimizer/`) |

The folder holds `personal_history.sqlite` (your history) and `demo.sqlite` (the demo). Set `ROUTER_DATA_DIR` to use another folder, or `ROUTER_HISTORY_PATH` for one specific database file. A `data/personal_history.sqlite` from an older version is copied over on first start; the original is kept and the sidebar says so once. `python3 run.py catalog update | apply | rollback | status` checks the official pricing pages and manages catalog versions. `python3 run.py embeddings install [--source auto|huggingface|modelscope|hf-mirror] [--from embedding-model.zip]` installs the multilingual matching model (also done by `install`); `embeddings pack` makes the offline bundle. `python3 run.py uninstall --keep-data` removes the program and keeps the data. `--delete-data` removes the history database too.

## Deploy online (Streamlit Community Cloud)

Hosted mode lets other people try the app safely. Each visitor gets a throwaway database for their browser session. Local-only features are hidden: Chrome pairing and the bridge, local log paths and sync, background sync, "delete all", and online catalog checks. A banner says the data lasts only for the session.

1. Push this repository to GitHub and sign in at [share.streamlit.io](https://share.streamlit.io).
2. Click **Create app** and choose the repository and **branch** you want to publish.
3. Set **Main file path** to `app.py`.
4. Under **Advanced settings**, choose **Python 3.12** (or later).
5. In **Secrets**, add:

   ```toml
   ROUTER_HOSTED = "1"
   ```

   `hosted = true` also works.
6. Click **Deploy**. Streamlit installs `requirements.txt` automatically.

To try hosted mode locally, run `ROUTER_HOSTED=1 python -m streamlit run app.py` and open two browser windows. Their data stays separate.

## Reproduce the research

The research notes, methodology and course mapping are in [research/](research/). The report, slides and demo plan are in [submission/](submission/).

```bash
python -m pip install -r requirements-research.txt
mkdir -p data/raw
curl --fail --location 'https://huggingface.co/datasets/withmartian/routerbench/resolve/7840214/routerbench_0shot.pkl' -o data/raw/routerbench_0shot.pkl
python src/data_processor.py --raw data/raw/routerbench_0shot.pkl --output data/processed/task_model_performance.csv
python experiments/run_v3.py
python submission/generate_submission.py
```

The data processor checks the snapshot's pinned SHA-256 before opening it. V3 results go to `experiments/v3/`. The archived V1 and V2 results are in `experiments/v1/` and `experiments/v2/`. Start from [research/methodology_v3.md](research/methodology_v3.md) and [submission/submission_checklist.md](submission/submission_checklist.md).

## Development

```bash
python -m pip install -r requirements-dev.txt
python -m pytest -q
```

## Documentation

This README is the entry point. Everything else:

| Document | What it covers |
| --- | --- |
| [docs/USER_GUIDE.md](docs/USER_GUIDE.md) | 详细使用手册（中文）: data sources, recommendations, privacy, export and deletion |
| [docs/DEMO_GUIDE.md](docs/DEMO_GUIDE.md) | Classroom demo walkthrough |
| [extensions/chrome/README.md](extensions/chrome/README.md) | Chrome extension: pairing, privacy, limitations (English and 中文) |
| [extensions/vscode/README.md](extensions/vscode/README.md) | VS Code extension |
| [docs/V3_4_REPORT.md](docs/V3_4_REPORT.md) | V3.4：问题 → 做法 → 证据 → 局限（模型目录、评测先验、难度、我能用的模型、中文匹配模型） |
| [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) | Every external data source: use, license / terms, update cadence, attribution |
| [docs/FEATURES.md](docs/FEATURES.md) | Feature checklist and where each feature lives |
| [docs/LIMITATIONS.md](docs/LIMITATIONS.md) | Known limitations and what each fix changed |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | Version history |
| [research/](research/), [submission/](submission/) | Research methods, report and slides |
| [archive/](archive/README.md) | Old QA reports, team notes, design notes and project progress (not used by the app) |

## License

[MIT](LICENSE)
