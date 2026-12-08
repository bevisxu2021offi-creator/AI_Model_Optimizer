# 功能清单与核对

每完成一个阶段都逐项核对。状态一栏写明是否仍然可用，"位置"一栏写当前代码所在文件，"验证"一栏写怎么确认的。
自动化验证中，`tests/test_pages.py` 会用 Streamlit AppTest 打开每个页面（含"更多工具"下的每一页），出现任何异常即失败；它还会走完 Demo 的 6 步引导。

最近一次核对：**V3.2 第二轮（分类泛化、中文补全、第一屏、启动文件、文档合并、冷启动证据）完成后**（之前在阶段 A、C1–C9、B、C10–C11、C12–C13 后各核对过一次）。18 项全部仍然可用，pytest 144 项通过。

第二轮的位置变化（功能都在）：
- 第 1、2 项：推荐页布局改为 引导条与示例 → 结果卡片 → 输入表单。拿到推荐后引导条在本次会话收起、示例折叠进「示例任务」（`quick_collapsed`），Skip / Start using / Try Demo 仍在提示条里。`src/product_ui.py` `recommend_page()`、`_show_result()`。
- 第 5c 项：单条录入不变；新增「去哪里找公开评测」（官方链接）和 CSV 批量导入，同在 设置 → 模型目录，`src/public_evidence.py` `evaluation_guide()`、`import_csv()`。
- 第 6–11 项：界面文字改为 `src/i18n.py`，功能和英文标签不变。Demo 示例任务按界面语言读取 `demo/tasks.json` 或 `demo/tasks.zh.json`（`src/demo.py` `demo_tasks()`）。
- 第 16 项：`run.py install` 新增 `--foreground`。
- 验证：tests/test_pages.py（中文模式各页与 Demo 全部引导步骤无英文句子）、tests/test_recommend_ui.py（结果在表单之前、引导收起）、tests/test_public_evidence_import.py、tests/test_docs.py（坏链）、QA/v3_1_browser_check.py（1280×900 第一屏）。

C10–C11：第 2 项的类别改由 `src/classifier.py` 决定，用户可以修改；历史基准结果额外列出当前目录中的替代模型。第 6、7 项的类别同样改由 `classify()` 决定，三种证据模式、ML 质量与成本估算都不变。

阶段 B 的位置变化（功能都在，只是换了位置）：
- 第 1 项：三步引导改为推荐页顶部可关闭的提示条，按钮为 Start using（开始使用）/ Try Demo（试用 Demo）/ Skip setup（跳过，一次点击即关闭）。代码在 `src/product_ui.py` `onboarding()`。
- 第 2 项：结果卡片的顺序为模型名 → 理由 → 成本与质量 → 去使用 → 好/一般/差（一键保存）。备选、复制 prompt、证据详情都折叠起来；"记录实际结果"（可选别的模型）仍在折叠区里。新增识别类别下拉框和无结果时的重试按钮。
- 第 5 项：设置页分为 连接工具（Chrome、本地日志）/ 数据管理 / 模型目录（检查计划、立即检查、公开评测证据）/ 个性化 四个折叠区，"删除全部用量并暂停所有来源"移到底部的「危险操作」，保留二次确认。
- 第 8 项："删除全部历史"仍在历史记录页底部，放在「危险操作」标题下，保留二次确认。
- 第 12 项：Learning preferences 移到 设置 → 个性化。Demo 模式没有设置页，仍放在侧边栏。
- 导航：侧边栏 4 个主入口 + "更多工具"折叠区（高级路由、批量优化、历史记录、洞察、研究结果、启动离线 Demo）。
- 验证：tests/test_pages.py（中英文下每页都能打开）、tests/test_recommend_ui.py（两次点击拿到推荐、一键评分、重试、修改类别）、QA/v3_1_browser_check.py（真实浏览器，正式版与 Demo 各跑一遍）。

C1–C9 的影响：
- 所有功能在本地模式下不变。
- 托管模式（`ROUTER_HOSTED=1`）下，按设计隐藏 5a、5b 的联网检查、5d、5e 的"删除全部"、第 8 项的"删除全部历史"和 Try Demo。它们在本地模式下仍然可用，见 tests/test_hosted.py 的对照实验。
- 第 1 项的 Try Demo 与"Launch offline Demo"改为 `run.py demo`。不支持的环境会隐藏按钮并说明原因。

| # | 功能 | 状态 | 位置 | 验证 |
|---|---|---|---|---|
| 1 | 首次引导：Start using / Try Demo / Skip setup | 仍然可用 | `src/product_ui.py` `onboarding()`、`onboarding_done()`；Try Demo 调用 `launch_demo()` → `run.py demo` | test_pages（Recommend 页）；`launch_demo` 改为调用 `run.py demo`，见阶段 C5 |
| 2 | 快速推荐：任务、优先级（Balanced / Best Quality / Lowest Cost）、预算、质量门槛、证据来源；推荐模型、理由、成本、质量、证据、打开 AI 提供商、复制 prompt、备选、保存推荐、记录实际结果 | 仍然可用 | `src/product_ui.py` `recommend_page()`；`src/quick_recommend.py` `recommendation()` | tests/test_v31_ux.py；test_pages |
| 3 | My Usage：按时间段统计；按天/模型/任务类型出图；按模型成本；导出 HTML 报告和 CSV | 仍然可用 | `src/product_ui.py` `usage_page()`；`src/usage_report.py` | tests/test_v31_ux.py；test_pages |
| 4 | Models：历史训练统计表、API 模型目录 | 仍然可用 | `src/pages/models.py`；数据来自 `src/state.py` `load_training_stats()`、`load_registry()` | test_pages |
| 5a | Settings · Chrome 配对（生成配对码、断开） | 仍然可用 | `src/pages/settings.py` → `src/product_ui.py` `connect_browser()`；`src/browser_pairing.py` | tests/test_v3.py 配对与桥接；test_pages |
| 5b | Settings · 模型目录检查（Off / Daily / Weekly，立即检查） | 仍然可用 | `src/pages/settings.py`；`src/model_updates/catalog.py` | tests/test_v3_closure.py；test_pages |
| 5c | Settings · 手动录入公开评测证据（Wilson 下界） | 仍然可用 | `src/pages/settings.py`；`src/public_evidence.py` | tests/test_v3.py；test_pages |
| 5d | Settings · 本地日志来源 Claude Code / Codex / Gemini CLI：路径、启用、本地分析任务文本、预览、同步、重建游标 | 仍然可用 | `src/pages/settings.py`；`src/collectors/` | tests/test_usage.py；test_pages |
| 5e | Settings · 导出用量；按来源/事件/日期删除；删除全部用量并暂停所有来源 | 仍然可用 | `src/pages/settings.py`；`src/privacy.py` | tests/test_usage.py、test_v3_closure.py；test_pages |
| 6 | 高级路由（New Task）：三种证据模式；仅本地执行、运行环境、推理模式、p90 延迟、模型配额、输出 token 回归、按模型估算输出、排除不可用配置、保守基准下界、成本不确定性预留、相似历史任务、可行备选 | 仍然可用 | `src/pages/routing.py`（从 app.py 原样搬出）；`src/decision_constraints.py`、`src/token_learning.py`、`src/optimizer.py` | tests/test_v3_closure.py、test_core.py；test_pages |
| 7 | 批量优化：最多 100 个任务共享预算、容量上限 | 仍然可用 | `src/pages/routing.py`（`page == "Batch Optimization"`） | test_core.py；test_pages；Demo 第 4 步 |
| 8 | History：推荐日志、关联用量、给执行打分、评分增删改查与搜索、导入用量 CSV/JSON、导入评分 CSV（幂等）、删除全部历史 | 仍然可用 | `src/pages/history.py`；`src/state.py` `save_ratings()`；`src/collectors/history_import.py` | tests/test_usage.py；test_pages |
| 9 | Insights：个人结果证据、成本与返工证据 | 仍然可用 | `src/pages/insights.py` | test_pages |
| 10 | Research：V3 分类/预测/路由结果和图表、补充消融、V2 对比表和图表 | 仍然可用 | `src/pages/research.py`；V2 数据改读 `experiments/v2/`（顶层重复副本已删除） | test_pages（页面显示 "V2 comparison"） |
| 11 | Demo 模式：独立数据库、合成数据、6 步引导、Reset Demo、Run Sample Collectors、示例任务 | 仍然可用 | `app.py`（引导与 Reset）、`src/demo.py`、`src/pages/activity.py`；Demo 数据库移到 `data_dir()/demo.sqlite` | test_pages `test_demo_guide_walks_all_six_steps` |
| 12 | 侧边栏 Learning preferences：反馈半衰期、基准先验权重 | 仍然可用 | `app.py`；默认值在 `src/config.py` | test_pages |
| 13 | 浏览器桥接接口 /events /status /recommend /usage /feedback（Origin 校验 + Bearer 配对码） | 仍然可用 | `src/collectors/browser_bridge.py` | tests/test_v3.py |
| 14 | Chrome 插件、VS Code 插件 | 仍然可用 | `extensions/chrome`、`extensions/vscode` | QA/chrome_package_check.py、QA/vscode_host_check.cjs |
| 15 | 命令行：`python -m src.collectors`、`python -m src.model_updates`、`python -m src.collectors.browser_bridge` | 仍然可用 | 同名模块；默认数据库改为 `src/paths.py` `history_path()` | 手动运行（见 LIMITATIONS.md C2） |
| 16 | 后台同步 enable/disable、卸载 --keep-data / --delete-data | 仍然可用，入口改为 `python run.py sync enable\|disable`、`python run.py uninstall --keep-data\|--delete-data` | `run.py` | tests/test_run.py |
| 17 | 研究复现：`src/data_processor.py`、`experiments/run_v3.py`、`submission/generate_submission.py`（PDF、PPTX） | 仍然可用；依赖在 `requirements-research.txt` | 同名文件；`experiments/run_experiments.py` 的输出目录改为 `experiments/v2`；提交材料截图改为 `submission/assets/` | tests/test_core.py（data_processor） |
| 18 | 旧数据库自动升级与备份（.pre-v3.sqlite） | 仍然可用 | `src/collectors/base.py` `database()` | tests/test_usage.py |
