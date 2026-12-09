# V3.5 证据索引

| 阶段 | 基线/开发范围 | 复现与状态 |
|---|---|---|
| 0 | main 和 v3.4.0 同为 144b847；核查推荐、分类、接入、计划和桥接 | [基线清单](stage0/baseline.md)、[全量 460 通过](stage0/run1/baseline-pytest.txt)、[差值和难度反例](stage0/run1/evidence-before.txt)、[修复复跑](stage0/run3/evidence-after.txt)、[留出集协议](stage0/holdout-protocol.md) |
| 1 | plan/recommend_settings、entry_recommend、设置和插件离线入口 | [迁移反例](stage1/run1/before.txt)、[Python/JS 与预算验收](stage4/run8/constraints-privacy.txt) |
| 2 | attachments、pdf_worker、目录和 API 费用区间 | [附件接口反例](stage2/run1/before.txt)、[附件样例状态](stage2/attachment-protocol.md)、[计费校准协议](stage2/billing-protocol.md) |
| 3 | 推荐页上传、站内草稿、桥接、夹具 | [全量原失败](stage3/run1/pytest.txt)、[Chrome for Testing 原地夹具](stage3/run2/chrome-for-testing-extension.txt)、[真实 Chrome 设置到图片](stage3/run5/chrome-app.txt)、[品牌加载尝试](stage3/run6/branded-extension.txt)、[配对元数据](stage3/run7/loopback-metadata.txt) |
| 4 | 目录只读、反馈、站点探测和回归 | [中途回归](stage4/run4/pytest.txt)、[回归修复](stage4/run5/pytest.txt)、[只读快照](stage4/run6/catalog-check.json)、[厂商公开页面](stage4/run2/vendor-pages.txt)、[实站失败及通过记录](stage4/run7/live-inline.txt)、[Gemini 改前诊断](stage4/run10/gemini-debug.txt)、[Gemini 修复复跑](stage4/run11/gemini-debug.txt) |
| 5 | 干净安装、离线演示、最终回归与报告。新盲测尚无冻结材料 | [清洁安装与演示](stage5/run1/clean-install.txt)、[全量复测](stage5/run5/pytest.txt) · [Chrome for Testing](stage5/run6/extension.txt) · [实站复测](stage5/run8/live.txt)、[中文验收报告](../../docs/V3_5_REPORT.md) |

续验增加 [附件 API 失败与修复](stage2/run2/media-before.txt)、[首轮修复测试](stage2/run3/media-after.txt)、[关联用量失败记录](stage4/run13/usage-before.txt) 与 [续验首轮失败](stage5/run9/pytest.txt)、[续验全量通过](stage5/run12/pytest.txt)。

截图存放在 [QA/screenshots/v3_5](../../QA/screenshots/v3_5/)。目录日期及软件版本以各次运行记录为准。

## 第二轮续验（2026-12-09，Claude Code）

先复核交接：run14 为 488 通过，复跑结果相同。随后对照完整需求补做了下列各项。

| 运行 | 内容 |
|---|---|
| [stage0 基线补记](stage0/baseline.md) | 本机 460 项与需求方记录的「450 通过、5 跳过」的差异说明 |
| [stage1/run2](stage1/run2/README.md) | 插件注明设置以主程序为准并显示同步日期；查明并修复已有扩展测试的时序缺陷（Playwright 不等待 Promise） |
| [stage1/run3](stage1/run3/) | 只有证据明确时才在套餐内入口旁显示 API 选项 |
| [stage3/run10](stage3/run10/README.md) | macOS 内存上限复现、PDF 页数预填、断网首跑（发现全部推荐 Opus） |
| [stage3/run11](stage3/run11/README.md) | 分档修复后的断网复测 |
| [stage3/run12](stage3/run12/README.md) | 原地提示不拦截发送，附三站夹具录屏 |
| [stage3/run13](stage3/run13/README.md) | RapidOCR 许可与体积核验（未接入） |
| [stage4/run22](stage4/run22/README.md) | 订阅建议只按已核实的升级路径给出 |
| [stage4/run23](stage4/run23/README.md) | 用量页结果指标、API 选项，真实 Chrome 验证 |
| [stage4/run24](stage4/run24/README.md) | 套餐内按难度分档，Python 与扩展共用同一份数据 |
| [stage4/run25](stage4/run25/README.md) | Playwright 自带 Chromium 中目标站点公开页面复测：无头模式多数站点被质询页拦截；有界面模式发现 ChatGPT、Mistral 的输入框选择器失效 |
| [stage4/run26](stage4/run26/README.md) | 两站选择器修复（先写失败测试），插件 0.6.12，有界面复测均匹配到输入框 |
| [stage5/run15](stage5/run15/README.md) | 月度进度提示回归的复现与修复 |
| [stage5/run16](stage5/run16/README.md)、[run17](stage5/run17/README.md) | 全量检查点 |
| [stage5/run18](stage5/run18/README.md) | 用 V3.4 代码自己写出的数据做原地升级，并验证可退回 V3.4 |
| [stage5/run19](stage5/run19/pytest.txt)、[run20](stage5/run20/pytest.txt) | 全量检查点：525 项通过，选择器修复后 526 项通过 |
| [stage5/run21](stage5/run21/README.md) | GitHub CI 首次在 Linux 跑到 pytest：修复测试里多余的导入，以及两个基线已有问题：Linux 缺少 lsof 时找不到旧进程；DNS 慢时启动桥接卡住首页 |

提交前，日志里的本机绝对路径已替换为占位符：仓库目录写作 `<repo>`，系统临时目录写作 `<tmp>`，用户主目录写作 `~`，用户名写作 `<user>`。其余输出未改动。
