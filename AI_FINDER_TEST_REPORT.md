# Finder 测试报告

2026-12-22，独立开发分支 feat/ai-application-finder。

## 指定场景

实际联网请求 GitHub Search API 和 MCP 官方 Registry API，零付费 API / LLM 调用，只发送公共关键词。完整记录 experiments/finder/live_results.json。

| 场景 | 首选目录结果 | 实测候选数 | MCP 候选 | 响应秒 |
|---|---|---:|---:|---:|
| 海外客户搜索和背调 | Apollo、OpenCorporates | 12 | 5 | 2.24 |
| PDF 询盘及 Excel 报价 | Docling、openpyxl、Microsoft Excel | 19 | 10 | 4.31 |
| 钉钉文件整理及飞书迁移 | DingTalk、Feishu | 6 | 4 | 2.14 |
| 建筑设计及 Revit | pyRevit、Dynamo | 10 | 5 | 2.13 |
| 视频生成、配音剪辑 | Shotcut、ComfyUI、Piper | 23 | 10 | 4.96 |
| 跨 AI 平台记忆迁移 | Mem0、Open WebUI | 12 | 5 | 2.19 |
| 个人写作翻译 | Open WebUI、LanguageTool | 12 | 5 | 2.18 |

- 7/7 场景有预期目录候选，测试断言目录候选主题交集存在、URL 无重复、评分范围合理、每应用五条提示词含真实 URL、工作流节点有工具。
- 这七条是目标场景验收用例，不能当作真实市场推荐准确率。实时候选存在误匹配风险，已降低仅来自搜索元数据的匹配评分，并过滤钉钉/飞书不相关的 GitHub 迁移项目。未建立独立盲评样本，因此准确率和跨名称重复率未知。
- 第一次 GitHub 检索遭遇 HTTP 错误，模拟降级有效。最终实测七场景无请求错误。
- 15 个目录官方文档 GET 返回 200，记录 experiments/finder/link_checks.json。仅证明该 URL 当时可访问，未验证所有实际安装、地区、账号或付款。Apollo 的 API / MCP 官方参考已补充，[API 文档](https://docs.apollo.io/reference/people-api-search) 和 [开发者说明](https://www.apollo.io/developers)。接口授权、成本及真实效果尚未端到端验证。其他 SaaS 产品的实际价格和地区条件多数未知。
- MCP 列表显示 active，能获取远程 transport 或 package metadata；未调用工具。测试模拟注册表和 GitHub，验证业务私密描述未进入检索请求。
- 典型用户步骤为打开 Finder、输入场景、搜索、打开安装与使用、选择应用、复制对应提示词，约 6 次操作（可选条件另计）。未做计时用户研究。

## 运行与安装验证

真实 Chromium 浏览器测试已打开运行中的 Streamlit 服务，输入 PDF Excel 任务、点击搜索、确认出现 Docling，打开安装使用页并验证状态字段。截图 experiments/finder/browser_smoke.png。服务健康检查 HTTP 200，hosted 隔离数据路径 /tmp/ai-finder-preview。未触及个人文件和密钥。

独立 Python 3.12 venv 安装 openpyxl 3.1.5 成功。合成报价工作簿写入品名、数量 4、单价 120、金额公式 =B2*C2，保存并重新读取公式成功，人工预期金额 480。写入与读回 0.0051 秒，零 API 调用；未执行 Excel 计算引擎，未串联 PDF 解析。安装提示词必须引导使用者根据官方说明验证，尚未覆盖所有产品的完整执行。

## 自动化测试

- Finder 11 项及架构测试合计 16 项通过。
- 独立 baseline 非浏览器测试 673 passed、1 failed；开发分支初次 690 passed、1 failed。两者失败同为 test_unconfigured_and_hard_zero_are_distinct，发生于并行测试争用桥端口期间。两者隔离单项重跑通过。
- 原先全浏览器测试耗时超过 9 分钟，完成第一项后手动停止，以避免干扰后续回归。原浏览器全套、Chrome/VS Code 端到端验收仍待补齐。
- 无并发干扰的串行回归完成，691 passed（92.15 秒）。命令 python -m pytest tests --ignore=tests/e2e --ignore=tests/test_extension_e2e.py --ignore=tests/test_v34_browser.py -q。随后 Finder 中文展示及官方 openpyxl 安装信息补充后，Finder 与架构针对性测试 16 passed，重新启动服务后 Chromium 中文结果及安装页烟测通过。
