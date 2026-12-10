# 架构（一页）

结构有变化时，在同一个提交里更新这一页。`tests/test_architecture.py` 会检查分层规则、大小上限，以及文末例外表是否和代码一致。

## 四层

| 层 | 位置 | 规则 |
|---|---|---|
| 核心判断 | `src/` 下其余模块，例如 `classifier`、`task_analyzer`、`web_routes`、`entry_recommend`、`quick_recommend`、`pacing`、`access`、`ml/` | 不引用 Streamlit。只通过下一层读数据 |
| 数据读取 | `shared/*.json`、`data/`、`src/catalog/`、`src/collectors/`（`browser_bridge.py` 除外）、`src/benchmarks/`、`src/model_updates/`，以及各模块里写表的函数（如 `entry_feedback`、`web_ratings`、`plan`） | 规则、厂商特例、套餐和价格只放在 `shared/` 或 `data/` 的数据文件里，每条带来源 |
| 界面 | `app.py`、`views/`、`src/ui/`、`src/pages/`、`src/frame.py`、`src/product_ui.py`、`src/i18n.py`、`src/hosting.py`；文案在 `src/strings.json` | 只有这一层能引用 Streamlit。不直接写 SQL（老文件见例外表，只能减少） |
| 外部渠道 | `extensions/chrome/`、`integrations/`（Claude Code、Codex、Gemini CLI 钩子，在 1B 分支）、`src/collectors/browser_bridge.py`（只监听 127.0.0.1 的本机接口） | 不自己写判断逻辑：Python 渠道调用核心判断；插件读 `shared_data.js` |

## 数据怎么流

1. **主程序**：用户输入任务，依次经过：
   - `classifier` / `task_analyzer`：判断任务类型、难度、是否需要联网；
   - `entry_recommend.recommend_entry`：网页端走 `web_routes`，API 走目录价格和评测先验；
   - 排名只有一处：`src/ranking.py` 的 `rank()`（质量下限、预算、按偏好排序、都不满足时说明放宽了哪条）。实验室的 `quick_recommend` 和首页都调用它；`recommend_entry(..., whole_catalog=True)` 用首页同一套估计比较整个目录；
   - `ui/entry_result`：显示结果。
   - 设置存在本机 SQLite（`plan`、`recommend_settings`）。
2. **插件**：
   - `scripts/sync_shared.py` 把 `shared/*.json` 打包成 `extensions/chrome/shared_data.js`（生成文件，不要手改）；
   - `classify.js` 和 `entry_routes.js` 读这份数据。它们是 Python 规则的镜像，`shared/route_cases.json` 里的用例两边都要通过；
   - 配对之后，插件通过 `browser_bridge` 向主程序要推荐，发出去的只有元数据，不含原文。
3. **目录**：
   - `data/catalog/versions/<日期>/catalog.json` 是 API 价格和能力的唯一来源；
   - `src/catalog/shared_files.py` 从目录和评测先验生成 `shared/plan_tiers.json`，再打包 `shared_data.js`；
   - 在设置页或 `run.py catalog apply/rollback` 换目录版本时，这两个文件自动按新版本重写（插件发现文件变了会自己重载）；
   - `scripts/plan_tiers.py` 和 `scripts/sync_shared.py` 只是这两个函数的命令行入口，CI 用 `--check` 确认库里的文件没有过期。
4. **用量**：`src/collectors/*` 读本机日志或导出文件，写进 `usage_events`；`usage_report` 汇总。

## 新功能该加在哪里

- 新的判断规则：先改 `shared/` 或 `data/` 里的数据，再在 `shared/route_cases.json` 加用例，最后改 Python 和 JS 两端。
- 新的厂商或套餐：只改数据文件，并附官方来源。代码里不出现具体型号名（`tests/test_architecture.py` 会把代码里的每个字符串和目录里的型号 ID 对比）。附件计费的算法用 `api_media.json` 的 `method` 选，某个型号的页面特例写在 `sources.json` 对应条目上。
- 新页面：`views/` 放入口，界面代码放 `src/ui/`。文案用 `python scripts/strings.py set` 加。
- 新渠道（钩子、菜单栏、静态页）：调用核心判断，不复制规则。
- 插件改动：提高 `manifest.json` 的版本号，再运行 `python scripts/extension_release.py`。

## 大小上限和例外

上限如下，`tests/test_architecture.py` 会检查：
- 文件不超过 400 行（不含生成文件）；
- Python 函数不超过 60 行；
- 圈复杂度不超过 10。

下表是开始执行上限前就已超标的地方。表里的数字只能变小：
- 代码变大了，测试会失败；
- 代码变小了但表没跟着改，测试也会失败，提示把数字改小；
- 降到上限以内时，删掉这一行。

| 种类 | 位置 | 现在 | 理由 |
|---|---|---|---|
| 文件行数 | run.py | 514 | 安装器只能用标准库，命令都在一个文件里；阶段 3 把子命令拆成模块 |
| 文件行数 | src/pages/settings.py | 571 | 老的设置页，计划按「我的 AI、数据来源、高级」拆成三个文件 |
| 文件行数 | src/ui/recommend.py | 469 | 首页加上 API 结果卡；D3 合并两个推荐引擎时一起拆 |
| 函数行数 | src/catalog/parsers/openai.py parse | 64 | 同上 |
| 函数行数 | src/collectors/base.py database | 77 | 建表语句集中在一处 |
| 函数行数 | src/collectors/browser_bridge.py handler_for | 173 | O13 拆成每个端点一个函数 |
| 函数行数 | src/collectors/browser_bridge.py do_POST | 112 | 同上 |
| 函数行数 | src/entry_recommend.py _api_routes | 102 | D3 合并推荐引擎时拆 |
| 函数行数 | src/optimizer.py solve_assignment | 62 | 线性规划建模 |
| 函数行数 | src/pages/history.py render | 117 | 实验室旧页面 |
| 函数行数 | src/pages/routing.py render | 268 | 实验室旧页面（批量优化） |
| 函数行数 | src/quick_recommend.py recommendation | 82 | D3 |
| 函数行数 | src/ui/entry_result.py render | 84 | 结果卡；拆成标题、费用、备选三段 |
| 函数行数 | src/ui/recommend.py page | 67 | 首页 |
| 函数行数 | run.py run_server | 62 | 见 run.py |
| 圈复杂度 | run.py run_server | 17 | 见 run.py |
| 圈复杂度 | run.py sync | 15 | 见 run.py |
| 圈复杂度 | src/benchmarks/prior.py benchmark_prior | 12 | 多个评测来源的合并 |
| 圈复杂度 | src/catalog/parsers/anthropic.py parse | 12 | 解析官方价格页 |
| 圈复杂度 | src/catalog/parsers/openai.py parse | 13 | 同上 |
| 圈复杂度 | src/catalog/parsers/xai.py parse | 15 | 同上 |
| 圈复杂度 | src/catalog/schema.py validate | 16 | 目录字段校验 |
| 圈复杂度 | src/catalog/store.py diff | 12 | 目录版本比较 |
| 圈复杂度 | src/collectors/browser_bridge.py handler_for | 46 | O13 |
| 圈复杂度 | src/collectors/browser_bridge.py do_POST | 30 | O13 |
| 圈复杂度 | src/collectors/history_import.py records | 17 | 多种导出格式 |
| 圈复杂度 | src/entry_recommend.py _api_routes | 18 | D3 |
| 圈复杂度 | src/instances.py proc_listener | 11 | 跨平台进程查询 |
| 圈复杂度 | src/optimizer.py solve_assignment | 15 | 线性规划建模 |
| 圈复杂度 | src/pages/history.py render | 25 | 实验室旧页面 |
| 圈复杂度 | src/pages/routing.py render | 43 | 实验室旧页面 |
| 圈复杂度 | src/pages/settings.py catalog_version | 12 | 设置页拆分时处理 |
| 圈复杂度 | src/pages/settings.py local_logs | 11 | 同上 |
| 圈复杂度 | src/ui/entry_result.py render | 26 | 结果卡 |
| 圈复杂度 | src/ui/recommend.py page | 17 | 首页 |
| 界面里的 SQL | src/pages/activity.py | 1 | 移到 `usage_report` |
| 界面里的 SQL | src/pages/history.py | 5 | 移到 `decisions` |
| 界面里的 SQL | src/pages/routing.py | 2 | 移到 `decisions` |
| 界面里的 SQL | src/pages/settings.py | 10 | 移到 `collectors.base` |
| 界面里的 SQL | src/ui/recommend.py | 6 | 移到 `decisions` |
