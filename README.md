# AI Optimizer

> **模型目录快照：2026-12-09**（10 家厂商、53 条记录、当天可推荐 47 个模型；价格只来自官方页面）。效果评估数据：LMArena 2026-11-22（Artificial Analysis 的数据不随项目附带，可用自己的 key 在本机下载）。来源与许可见 [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md)。
> **Catalog snapshot: 2026-12-09** (10 vendors, 53 records, 47 models recommendable that day; prices from official pages only). Benchmarks: LMArena 2026-11-22 (Artificial Analysis data is not shipped; download it on your computer with your own key).

Describe a task and AI Optimizer recommends the AI model that best fits your budget and quality bar. It runs from local evidence on your own computer.

- **在线试用**：还没有部署（需要账号），请按下面的步骤在本机运行。
- **Chrome 插件固定 ID**：`hnhomgmlgdcnbehhmifcoedahhcdgbfa`（插件文件夹换位置也不会变）

![首页 / Home](QA/screenshots/v3_6/stage2/script-g/g-01-home.png)

![推荐结果 / Result](QA/screenshots/v3_6/stage2/script-g/g-02-after-recommend.png)

[中文快速开始](#快速开始中文) · [中文使用指南](docs/USER_GUIDE.md) · [Documentation](#documentation) · [Changelog](docs/CHANGELOG.md)

## 快速开始（中文）

1. **安装**：需要 Python 3.12 或更高版本。Mac 双击 `Install.command`，Windows 双击 `Install.bat`，其他系统运行 `python3 run.py install`。首次安装会下载依赖，装好后直接打开应用。
2. **打开**：以后双击 `Start.command` / `Start.bat`，或运行 `python3 run.py start`。浏览器打开 http://127.0.0.1:8512。启动窗口要保持打开，按 Ctrl-C 停止；也可以运行 `python3 run.py stop`。
3. **先选入口**：打开「设置 → 方案与预算」，选已有订阅、愿意使用的免费入口和地区。接受 API 按量付费时，选择已开通的厂商，并填写月上限、可选单次上限与已发生费用。默认仅考虑零增量费用入口。
4. **取得推荐**：回到推荐页，输入任务，也可以添加 PNG、JPEG 或 PDF。PDF 页数或文字层未知时，可手工确认。卡片列出入口、费用口径、依据和排除原因。
5. **在原网站使用**：在 Chrome 加载 `extensions/chrome`，打开受支持的聊天网站，在插件弹窗开启本站发送前建议。停输约一秒，输入区附近会显示入口提示。可选配对同步设置，也可单独授权用量记录。查看[插件说明](extensions/chrome/README.md#中文说明)。
6. **升级**：本地 V3.5 开发版在同一项目目录运行。已加载的插件保持原路径并使用 Chrome 扩展管理页的「重新加载」。旧数据库保留原有配置与历史。详细结果见 [V3.5 报告](docs/V3_5_REPORT.md)。

`python3 run.py demo` 打开 [离线演示](http://127.0.0.1:8514)。在「推荐 → 内置附件示例」可运行四个自制样例。历史证据见 [V3.4 报告](docs/V3_4_REPORT.md)。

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
python -m streamlit run app.py --server.address 127.0.0.1
```

### 3. Docker

```bash
docker build -t ai-optimizer .
docker run --rm -p 127.0.0.1:8512:8512 -v ai-optimizer-data:/data ai-optimizer
```

History is kept in the `ai-optimizer-data` volume. The Chrome extension cannot reach a bridge inside a container, so use options 1 or 2 if you need it.

Every option opens **http://127.0.0.1:8512**.

## Get started in 3 steps

1. **Choose your entries.** In Settings, select existing subscriptions, accepted free entries, and your region. Leave extra spending off for zero-incremental-cost entries.
2. **Describe the task.** Enter text, choose an example, or add local PNG, JPEG, or PDF files. Confirm PDF details manually if needed.
3. **Check the result.** The card identifies the entry and its incremental cost. Rate the recommendation locally, or copy the question and open the provider.

Everything else is one level down: **My Usage** (charts and exports), **Models**, **Settings** (connect Chrome or local logs, data, model catalog, personalization), and **More tools** (advanced routing, batch optimization, history, insights, research). Switch between 中文 and English in the sidebar.

**Offline demo:** double-click `Demo.command` / `Demo.bat`, or run `python3 run.py demo`. It opens http://127.0.0.1:8514 with synthetic data and a 6-step guide, and never touches your history. See [the demo guide](docs/DEMO_GUIDE.md).

**Chrome extension** (fixed ID `hnhomgmlgdcnbehhmifcoedahhcdgbfa`): copy `extensions/chrome` to a permanent folder (not Downloads) and load it in Developer mode. Use **Connect AI Optimizer** in the popup, then approve the request in the local app. Enable draft suggestions separately on each site. Details are in [extensions/chrome/README.md](extensions/chrome/README.md).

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

The folder holds `personal_history.sqlite` (your history) and `demo.sqlite` (the demo). Set `ROUTER_DATA_DIR` to use another folder, or `ROUTER_HISTORY_PATH` for one specific database file. A `data/personal_history.sqlite` from an older version is copied over on first start; the original is kept and the sidebar says so once. `python3 run.py catalog update | apply | rollback | status` checks the official pricing pages and manages catalog versions. `python3 run.py embeddings install [--source auto|huggingface|modelscope|hf-mirror] [--from embedding-model.zip]` installs the multilingual matching model (also done by `install`); `embeddings pack` makes the offline bundle. `python3 run.py uninstall` stops the app, turns off background sync, removes the command-line hooks and `.venv`, asks whether to delete your data folder (and saved API keys), and lists what is left for you to remove by hand, such as the Chrome extension. Scripts pass `--keep-data` or `--delete-data` instead of answering.

## Deploy online (Streamlit Community Cloud)

Hosted mode runs built-in tasks and manually selected attachment features. Each visitor gets a throwaway database for their browser session. Local-only features are hidden: Chrome pairing and the bridge, local log paths and sync, background sync, "delete all", and online catalog checks. A banner says the data lasts only for the session.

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
| [docs/V3_5_REPORT.md](docs/V3_5_REPORT.md) | V3.5 implementation, replayable evidence and open acceptance items |
| [docs/V3_4_REPORT.md](docs/V3_4_REPORT.md) | V3.4：问题 → 做法 → 证据 → 局限（模型目录、评测先验、难度、我能用的模型、中文匹配模型） |
| [docs/DATA_SOURCES.md](docs/DATA_SOURCES.md) | Every external data source: use, license / terms, update cadence, attribution |
| [docs/FEATURES.md](docs/FEATURES.md) | Feature checklist and where each feature lives |
| [docs/LIMITATIONS.md](docs/LIMITATIONS.md) | Known limitations and what each fix changed |
| [docs/CHANGELOG.md](docs/CHANGELOG.md) | Version history |
| [research/](research/), [submission/](submission/) | Research methods, report and slides |
| [archive/](archive/README.md) | Old QA reports, team notes, design notes and project progress (not used by the app) |

## License

[MIT](LICENSE)

## AI Application Finder (development MVP)

在导航中打开 **AI 应用搜索 / AI Application Finder**。输入业务场景后搜索，比较候选、查看工作流，并复制安装、验证、使用、更新和卸载指导。实时搜索仅发送公开任务类别或用户自填的公开关键词，可关闭；搜索历史保存在当前应用数据库。

详见 [Finder architecture](AI_FINDER_ARCHITECTURE.md)、[test report](AI_FINDER_TEST_REPORT.md)、[open-source comparison](OPEN_SOURCE_COMPARISON.md) 和 [roadmap](IMPLEMENTATION_ROADMAP.md)。
