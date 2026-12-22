# 项目基线审查

日期 2026-12-22，远端 main SHA `78c63b20b47688b3357e10cb9085a589a5e4a671`（合并 #2，0.9.1）。开发分支 feat/ai-application-finder，独立工作树。原工作树 feat/side-panel 有两处本地修改（shared/plan_tiers.json、extensions/chrome/shared_data.js），保留原状。

| 模块 | 代码和证据 |
|---|---|
| 产品页面 | app.py、src/frame.py、views；推荐、用量、设置、Lab、历史、研究、隐私 |
| 分类和质量 | src/classifier.py、src/task_analyzer.py、src/ml、src/performance_estimator.py、src/benchmarks；规则、历史基准、个体证据 |
| 推荐和约束 | src/entry_recommend.py、src/quick_recommend.py、src/ranking.py、src/optimizer.py、src/decision_constraints.py；订阅、免费入口、API、质量门槛、预算、批量 |
| 目录 | src/catalog、src/model_updates、data、shared/plan_tiers.json；README 记录 53 条、10 家、47 个可推荐模型 |
| 费用 | src/tokens.py、src/usage_cost.py、src/token_learning.py、src/plan.py；估计和实测口径 |
| Chrome / VS Code | extensions/chrome 和 extensions/vscode 的 README、manifest/package.json；浏览器配对和本地桥 src/collectors/browser_bridge.py |
| 附件 | src/attachments.py、src/pdf_worker.py；PDF、图片元数据、成本估计 |
| 配置 | src/paths.py、src/state.py、src/pages/settings.py；SQLite、用户数据目录、系统钥匙串 |
| 历史和使用 | src/collectors、src/pages/history.py、src/usage_report.py、src/privacy.py |
| 版本和研究 | docs/CHANGELOG.md、docs/V3_3_REPORT.md、V3_4_REPORT.md、V3_5_REPORT.md、experiments/v3_6、QA |
| 测试和限制 | tests、docs/FEATURES.md、docs/LIMITATIONS.md、docs/OPEN_PROBLEMS.md、README |

源码检索未发现已有 AI Application Finder 页面。现有推荐主要面向模型和访问入口。基线独立 detached 工作树非浏览器测试 673 passed、1 failed（test_recommend_ui.py::test_unconfigured_and_hard_zero_are_distinct，推荐有结果但存在 warning）。该项隔离重跑通过，初步失败与同时占用桥接端口一致。初次完整测试包含浏览器实测、首项完成后因长时间运行手动停止，浏览器全套仍待核验。开发分支串行非浏览器回归 691 项通过。测试使用隔离数据环境。没有访问真实用户数据库。
