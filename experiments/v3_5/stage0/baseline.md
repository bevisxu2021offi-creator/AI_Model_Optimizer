# V3.5 基线

2026-12-09，`main`、`v3.4.0^{commit}`、原工作树 `v3.4` 均为 `144b847663d659ee00fea0f2d0128f848a37a4ae`。工作树干净，标签与 main 无差异。从 main 创建本地 v3.5，未发布。原始套件见 run1。

| 问题 | V3.4 源码记录 |
|---|---|
| C1 | quick_recommend._eligible 固定 500 输出 token，只从文字计算输入，另有本机实测 reserve |
| C2 | quick_recommend._eligible 无附件过滤，订阅映射只列模型 |
| C3 | task_analyzer.analyze 返回旧正则分类，但调用者使用 classifier 的分类、只取工具 |
| C4 | task_analyzer.demand 短数学题含数字即可能被判为简单，推导反例见 run1 |
| C5 | V3_4_REPORT.md 第 3 节记录重复留出实验及独立标注缺口 |
| C6 | quick_recommend.compare 使用固定 .03 差值，反例见 run1 |
| C7 | popup.js 手输后 /recommend；content.js 采集已发送消息 |
| C8 | adapters.js 三个厂商，无原输入附件适配 |
| C9 | catalog/update.py 有每周待应用检查，无只读 CI 与套餐核验 |
| C10 | README 配对流程混用配对码和一键授权，Windows/Linux 真机缺口已有记录 |
| C11 | quick_recommend/decisions 和 browser_feedback 无码合并和实际采纳统计 |
| C12 | access.usable 空配置放行全目录；quick_recommend 回退预算；套餐复用 API 单价 |

## 与需求方记录的对照（2026-12-09 补记）

需求方记录的基线为「450 通过、5 跳过」，合计 455 项。本机在 `144b847` 上收集到 460 项，全部通过，0 跳过（run1）。基线套件里有 6 处跳过条件，都依赖本机环境：Playwright 未安装、Node.js 缺失，或扩展/浏览器无法启动（`tests/test_extension_e2e.py`、`tests/test_shared_rules.py`、`tests/e2e/conftest.py`、`tests/e2e/test_script_b.py`）。本机这些依赖齐全，所以没有跳过。合计数相差 5 项，用现有材料无法确定原因：可能是对方记录时的提交不同，也可能是参数化收集数量不同。以本机 run1 的 460 项为基线。
