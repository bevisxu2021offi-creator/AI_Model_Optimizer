# 运行限制：原问题 → 改法 → 怎么验证

V3.2 修复的"只能在作者电脑上、只能在固定文件夹里运行"一类问题。最后一节列出仍未解决的事项。

## C1 文件夹移动后无法运行

- **原问题**：`.venv` 里的脚本（如 `.venv/bin/streamlit`）把创建时的绝对路径写进了 shebang。项目移动或复制后，启动脚本直接报错。
- **改法**：`run.py start`/`demo` 先用 `.venv` 的 Python 执行 `import streamlit`。失败就删除 `.venv`、按 `install` 流程重建，再继续启动。所有启动方式都改用 `python -m streamlit`，不再调用 venv 里的 streamlit 脚本。
- **验证**：`tests/test_run.py::test_broken_venv_is_detected`。手工验证：把项目复制到另一个目录，把 `.venv/bin/python` 换成悬空链接，运行 `python3 run.py start`，环境自动重建并在 8512 打开（见最终验收记录）。

## C2 用户数据存在项目文件夹里

- **原问题**：`data/personal_history.sqlite` 和 `.runtime/demo.sqlite` 都在项目目录里，删除或移动项目就会丢数据。
- **改法**：新增 `src/paths.py`。`data_dir()` 优先读 `ROUTER_DATA_DIR`，否则按系统选择：macOS 为 `~/Library/Application Support/AI Optimizer`，Windows 为 `%APPDATA%\AI Optimizer`，Linux 为 `$XDG_DATA_HOME/ai-optimizer`（默认 `~/.local/share/ai-optimizer`）。`ROUTER_HISTORY_PATH` 仍然优先。首次启动时，如果新位置还没有数据库而旧的 `data/personal_history.sqlite` 存在，就用 SQLite backup API 复制过去（包括 WAL 中已提交的数据），旧文件保留，侧边栏提示一次。复制先写临时文件，再用 `os.link` 原子落位，多个会话同时启动也只复制一次。Demo 数据库改为 `data_dir()/demo.sqlite`；它是合成数据，不需要迁移。
- **验证**：`tests/test_paths.py`（平台默认目录、环境变量优先级、只复制一次、旧文件保留、提示只出现一次、并发迁移）。手工：在复制出的项目里启动，侧边栏出现提示，新位置的 `history` 行数与旧库一致。

## C3 只支持 macOS 14+ 和 Python 3.14

- **原问题**：`install_mac.sh` 用 `uname`、`sw_vers` 拒绝非 macOS 系统，并要求 Python 版本恰好是 3.14。启动脚本依赖 `lsof`、`open`、`ps` 等 macOS 命令。
- **改法**：`run.py` 只用标准库，可以在任何 Python 3.9+ 下运行。它会挑选 3.12 及以上的解释器建环境（`ROUTER_PYTHON`、当前解释器、PATH 上的 `python3.14/3.13/3.12`）。端口检测改用 `socket`，打开浏览器改用 `webbrowser.open`，健康检查改用 `urllib`。进程识别在 Windows 用 PowerShell `Get-CimInstance`，其他系统用 `ps`；结束进程在 Windows 用 `taskkill`。
- **验证**：`tests/test_run.py`（端口探测、只依赖标准库）。全部测试在 Python 3.12 和 3.14 下通过。CI 在 Ubuntu 和 macOS 上运行（C12）。

## C4 端口混乱

- **原问题**：README 写 8501，脚本用 8512，Demo 用 8514，桥接用 8515。Chrome 插件和 VS Code 插件把 8512 写死。
- **改法**：端口统一定义在 `src/config.py`（`APP_PORT=8512`、`DEMO_PORT=8514`、`BRIDGE_PORT=8515`），`.streamlit/config.toml` 设 `port = 8512`。Chrome 插件 Settings 新增 **App port**，"Open AI Optimizer"链接按它生成。VS Code 插件新增 `aiOptimizer.port` 设置。
- **验证**：`tests/test_paths.py::test_ports_are_centralised`；`git grep -E "85(01|12|14|15)" -- '*.py'` 除 `src/config.py` 和断言端口值的测试外没有结果。

## C5 Try Demo 依赖 .command 文件

- **原问题**：按钮直接执行 `Launch_Demo.command`，在 Windows、Linux 和云端点了没有反应。
- **改法**：改为 `sys.executable run.py demo`，三种系统都能用。托管模式下隐藏按钮，并在侧边栏说明原因（`src/hosting.py` `demo_launch_supported()`）。
- **验证**：`tests/test_hosted.py::test_hosted_hides_local_machine_features`。

## C6 后台同步只能在 Mac 上用，而且写死项目路径

- **原问题**：LaunchAgent 里的 Python 和项目路径是固定的，项目移动后静默失效。其他系统没有任何说明。
- **改法**：`run.py sync enable` 写入当前 `.venv` 的 Python、当前项目目录和 `history_path()`（即 `data_dir()` 下的数据库）。`run.py start` 检查 plist 里的路径；路径不存在或指向别的项目目录时，提示重新运行 `python run.py sync enable`。非 macOS 系统在 Settings 显示"暂不支持后台同步，可以手动点同步"；`run.py sync enable` 也给出同样的说明。
- **验证**：`tests/test_run.py::test_sync_job_uses_current_paths`、`test_stale_sync_job_is_reported`。

## C7 不能安全地给别人在线用

- **原问题**：所有访客共用一个数据库，能看到配对码、删除全部数据，还能让服务器读取任意路径。
- **改法**：设置 `ROUTER_HOSTED=1`，或在 `st.secrets` 中设 `hosted = true`，即进入托管模式（`src/hosting.py`）。每个浏览器会话用自己的 `data_dir()/sessions/<随机id>.sqlite`，id 只存在 `st.session_state` 里，超过 24 小时未使用的会话库会被清理。托管模式下：
  - 不启动 Chrome 桥接（不占用 8515）；
  - 隐藏 Chrome 配对、模型目录联网检查与计划、本地日志路径与同步、"删除全部用量"、"删除全部历史"、Demo 启动按钮；
  - 不迁移项目里的旧数据库；
  - 页面顶部提示"试用版，数据只保存在本次会话"。
- **验证**：`tests/test_hosted.py`。其中包括对照实验（本地模式会启动桥接，托管模式不会），以及两个会话的数据互不可见。

## C8 别人很难装上

- **原问题**：只有 macOS 双击安装一种方式。
- **改法**：新增 `Dockerfile`（`python:3.12-slim`，非 root 用户，暴露 8512，`/data` 挂载为 volume，`ROUTER_DATA_DIR=/data`，带健康检查）和 `.dockerignore`（不打包 `.venv`、个人数据库和原始数据）。README 提供三种安装方式：Mac 双击 / 命令行 / Docker。
- **验证**：本机没有 Docker，因此 CI 增加 `docker` 任务：构建镜像、启动容器、请求 `/_stcore/health`（C12）。

## C9 Chrome 配对文档过时，端口冲突时没有明确提示

- **原问题**：插件 README 还写着"手动运行 browser_bridge"，而这样做会和应用抢 8515 端口。冲突时界面只显示一句含糊的警告。
- **改法**：`extensions/chrome/README.md` 只介绍在 Settings → Connect Browser 配对的流程。手动方式放进"高级"小节，并写明不要和应用同时运行。端口被占用时，侧边栏和配对表单都显示同一条明确提示：8515 端口被占用、可能的原因、怎么处理（`src/product_ui.py` `BRIDGE_BUSY`）。
- **验证**：test_pages；人工阅读 README。

## C10 任务分类不准

- **原问题**：类别由 RouterBench 基准题训练的分类头决定。实测 14 条日常任务只分对 3 条；中文几乎都被判成 reasoning，"Write an email to my professor" 和 "Solve x^2-5x+6=0" 被判成 code。中文任务即使类别正确，ML 给出的质量也只有 0.16–0.28，低于 0.55 的门槛，所以"帮我写一封给教授的邮件"拿不到任何推荐。
- **改法**：
  - 新增 `src/classifier.py`，`classify(text) -> (category, confidence, method)` 分三层：①中英文关键词与正则规则（代码块、语言名、报错 → code；数学符号、方程、计算/求解/积分/概率 → math；写邮件/写信/润色/总结/翻译 → general；是什么/谁/哪里/解释 → knowledge；推理/逻辑/如果…那么 → reasoning），按权重打分，同分时按 code > math > reasoning > general > knowledge 取更具体的一类；②规则没命中、且文本主要是 ASCII 时，才用现有 PromptPredictor 的分类头，概率 ≥ 0.85 才采纳（它对日常英文同样过度自信，例如把 "Tell me a joke" 以 0.7 判成 code）；③其余情况返回 general、置信度 0.3，界面提示用户确认。
  - 推荐、高级路由、批量优化、本地日志派生特征里的类别都改由 `classify()` 决定。ML 模型只用于估算质量和成本。
  - 推荐页显示识别出的类别，用户可以用下拉框修改，修改后自动重新推荐（`recommendation(..., category=...)`）。
  - 中文等主要不是 ASCII 的任务，ML 的逐条质量估计没有意义。历史基准回退改用该类别在训练数据中的实测平均质量和成本，也就是 V3 研究中的 "Category mean" 基线，标注为"历史基准中同类任务的平均表现"。没有编造任何分数。
- **验证**：`tests/fixtures/category_cases.csv`（70 条，中英各 35 条，五类各 14 条）。`tests/test_classification.py`：整体准确率 ≥ 85%（实测 98.6%，69/70），中文 ≥ 80%（实测 97.1%），四条报告过的误判全部修正，"帮我写一封给教授的邮件"、"帮我解一道概率题"等都能拿到推荐。`tests/test_recommend_ui.py::test_chinese_examples_get_recommendations` 在中文界面下点示例 → 推荐，三类都出结果。唯一的误判是"三个盒子标签全错"这道题：它没有推理关键词，被判为 general 并提示用户确认。

## C11 冷启动时只能推荐历史模型

- **原问题**：没有个人评分或公开评测证据时，只能从 2023–2024 年的 RouterBench 模型（gpt-3.5-turbo、claude-instant-v1 等）里推荐。卡片上只有一行小字，用户不知道该用什么当前模型。
- **改法**：卡片顶部标注"历史基准，非当前可用模型"。卡片里列出"当前目录中的替代模型"：当前目录里满足工具和上下文要求、但缺少该类型证据的模型，按与历史模型同一提供商优先（gpt → OpenAI，claude → Anthropic，mistralai → Mistral）、再按费用排序。表里只给名称、提供商和按价格算出的预估费用，**不给质量分**，并说明"补充评测证据后才能参与推荐"。按钮"去设置里补充评测证据"会直接打开 设置 → 模型目录。
- **验证**：`tests/test_recommend_ui.py::test_historical_card_lists_current_models_without_scores`（替代列表非空，且没有 quality 字段）、`test_add_evidence_button_opens_the_catalog_settings`。

## C12 没有 LICENSE 和 CI

- **原问题**：GitHub 默认分支 main 落后 4 个提交，没有 LICENSE，也没有 CI。
- **改法**：新增 MIT `LICENSE`。`.github/workflows/test.yml` 在 Ubuntu 和 macOS 上用 Python 3.12 和 3.14 运行：安装 `requirements-dev.txt`、ruff F401 检查、`python -I run.py --help`（确认启动器只依赖标准库）、pytest；另有 `docker` 任务构建镜像、启动容器并请求 `/_stcore/health`。**合并到 main 留给维护者决定，本次没有合并。**
- **验证**：推送分支后看 Actions 的结果。本地已用 Python 3.12（全新虚拟环境，只装 requirements-dev.txt）和 3.14 跑过全部测试。

## C13 README 只适合作者本人

- **原问题**：README 混合了版本历史、研究说明和安装步骤，端口写的是 8501，只讲 macOS 双击启动，没有说明数据存在哪里，也没有部署说明。
- **改法**：README 重写为：安装（Mac 双击 / Windows 双击 / 命令行 `run.py` / Docker）、三步使用、常见问题（移动文件夹、端口被占用、Python 版本、各系统数据位置）、在线部署（Streamlit Community Cloud，Secrets 写 `ROUTER_HOSTED = "1"`）、研究复现、开发、许可证。旧的版本说明移到 `docs/CHANGELOG.md`。`docs/USER_GUIDE.md` 同步更新了数据位置和 V3.2 界面。部署说明里的 `ROUTER_HOSTED` 写在 Secrets 里，`hosting.hosted()` 也认这个键。
- **验证**：README 中出现的端口、命令和路径都已逐项与 `src/config.py`、`run.py`、`src/paths.py` 核对；`tests/test_hosted.py` 覆盖 Secrets 中的 `ROUTER_HOSTED`。

## V3.2 第二轮

### 分类器只在自己的测试集上准确

- **原问题**：`category_cases.csv` 和规则是一起写的，98.6% 不代表新句子。先写的 holdout 集（70 条，中英各半，五类均衡，含指定的 8 句）在改规则前只有 **48.6%**：中文的"多少/在哪/月供/正则/Dockerfile"等全部落到 general。
- **改法**：只加通用词类，不针对单句：技术名词与标识符形态（Docker、正则、SQL、API、camelCase、snake_case、控制台、数据库…）→ code；计算动词、金融词、百分比、函数记号 f(x)=、单位换算 → math；多少/在哪/哪个/有多高、how many/tall… 且不含数字 → knowledge；错在哪、能得出、只能…一次、条件链、亲属关系链、相对位置 → reasoning；创作、规划、推荐、语气 → general。camelCase 单独区分大小写（否则所有英文单词都被当成代码）。
- **结果**：

  | 测试集 | 准确率 | 中文 | 英文 |
  |---|---|---|---|
  | `category_cases.csv`（与规则一起写） | 100%（70/70，原 98.6%） | 100% | 100% |
  | `category_holdout.csv`（改规则前写） | 100%（70/70，原 48.6%） | 100% | 100% |
  | `category_blind.csv`（规则定稿后才写，没用来调规则） | **68%（34/50）** | 64% | 72% |

  holdout 是我看过错例后选的词类，所以 100% 偏乐观；**盲测集的 68% 才是对新句子的真实估计**。盲测分错的 16 句：
  - 推理（9）：甲乙丙谁是小偷（→knowledge）、"我现在说的是假话"、100 个囚犯和盒子、会说法语的人都会说英语、两根绳子量 45 分钟、no doctors are lazy…、17 只羊 all but 9（→math）、两个守卫问一个问题、'most experts agree' 论证、Monday comes two days after… —— 谜题缺少固定词汇，是规则方法的上限。
  - 知识（2）：黑洞是怎么形成的、诺贝尔文学奖 2016 年颁给了谁。
  - 代码（2）：Excel VLOOKUP、Jupyter kernel keeps dying。
  - 数学（1）：Is 221 a prime number?
  - 通用（1）：周末带孩子去哪里玩（"去哪里"→knowledge）。
  - 其余多数落到 general、置信度 0.3，界面会提示"不确定，请确认类型"，用户可以在下拉框里改。
- **验证**：`tests/test_classification.py`：holdout ≥ 80%，原集 ≥ 85%，盲测集 ≥ 65%（只防退化），三个文件都检查中英各半、五类均衡，并检查指定的 8 句都在 holdout 里。

### 中文界面里还有大段英文

- **改法**：模型、研究、高级路由、批量优化、历史、洞察页和 Demo（横幅、6 步引导、AI 用量页、示例任务）的约 120 条文字移入 `src/i18n.py`。
- **验证**：`tests/test_pages.py` 在中文模式下遍历每个页面（高级路由另切到 API 目录模式）和 Demo 全部引导步骤（含运行示例采集器、批量优化），主区域不得出现 6 个及以上连续英文单词；模型 ID（含数字或连字符）和表格内容不算。
- **局限**：只检查空数据库和 Demo 数据能走到的界面；有数据才出现的分支（如关联用量、编辑评分）靠代码检查确认已改用 `t()`。

### 推荐结果要滚动才能看到

- **改法**：结果卡片放到输入表单上方；拿到推荐后收起引导条、示例折叠（`quick_collapsed`）。
- **验证**：浏览器 1280×900 下，新用户 2 次点击后模型名在 y=334（英文）/ y=334（中文，等待重绘结束后）处，无需滚动。Streamlit 重绘的一瞬间旧的示例行还在，模型名会短暂下移到约 y=390，仍在第一屏内。

### Deploy 按钮、启动文件残留

- `.streamlit/config.toml` 增加 `[client] toolbarMode = "minimal"`，浏览器实测 Deploy 与菜单不再出现。
- `Install.command` 的 `"0" == 1` 和 `Start/Demo.command` 的 `"1" == 1` 都是模板残留，已改为 `[[ -t 0 ]]`；`.bat` 没有类似残留，`Install.bat` 补上 `--foreground`。前台提示改为中英双语；在无法显示中文的 Windows 控制台上会退回英文，不会报错。

### 文档分散

- README 作为唯一入口：合并 QUICK_START，增加文档索引；Chrome 中文指南并入插件 README；3 份内部笔记移到 `archive/`。`tests/test_docs.py` 检查所有 Markdown 相对链接和 #锚点，同时修好了阶段 A 搬到 `archive/QA/` 后失效的 4 处链接。

### 冷启动时只能看历史模型

- **改法**：设置 → 模型目录 列出每个当前模型的官方模型页和提供商官方评测发布处（模型卡 / 系统卡；2026-12-07 逐个确认可访问，不含第三方排行榜）。支持 CSV 批量导入复核过的二元评测，字段与单条录入相同，任一行不合格整份不导入。应用不会读取或生成分数。
- **局限**：官方页面通常给的是百分比，用户需要自己换算成"通过数 / 样本数"，并确认评测的版本、运行环境与目录条目一致；链接可能随提供商改版失效，目前没有自动检查。

## 其他"只能在作者电脑上运行"的问题

| 位置 | 问题 | 处理 |
|---|---|---|
| `run.py`（原 `start_mac.command`） | `.runtime/server.pid` 只记录 PID。同一目录同时运行两个实例时，会把别的端口上的服务当成自己的 | pid 文件改为 `PID PORT`，只认同一端口（`tests/test_run.py::test_pid_file_is_tied_to_its_port`） |
| `run.py` | 上次启动崩溃后，`start.lock` 永远残留，再也无法启动 | 超过 5 分钟的锁视为残留并清除 |
| `src/paths.py` 迁移 | 两个浏览器标签同时首次打开时，迁移会互相覆盖临时文件（实测出现 `attempt to write a readonly database`） | 临时文件唯一命名，用 `os.link` 原子落位（`test_concurrent_migrations_leave_one_complete_copy`） |
| `research/course_mapping*.md` | 引用了作者桌面上的课程 PDF 路径 | 只是文档说明，不影响运行，保留 |

## 仍未解决

- Windows 与 Linux 没有在真机上手工测试过。CI 只在 Ubuntu 和 macOS 上运行 pytest，`.bat` 文件没有自动化测试。
- Windows 上暂不支持后台同步（Task Scheduler），需要在 Settings 手动同步。
- Docker 容器里，Chrome 桥接只监听容器内的 127.0.0.1，宿主机上的 Chrome 连不上。需要插件时请用本地安装方式。
- 本机没有 Docker；镜像只在 CI 的 docker 任务里构建和健康检查过。
- 分类器对新句子的真实准确率约 68%（盲测集），逻辑谜题最弱；不确定时会请用户确认类型。
- 中文任务走 RouterBench 文本 ML 模式时（高级路由、Demo 批量优化），质量估计偏低（如 0.199），因为该模型只用英文基准训练；快速推荐页已改用类别平均值，不受影响。
