# AI Optimizer 使用手册（V3.2）

## 安装和启动

需要 Python 3.12 或更高版本，macOS、Windows、Linux 均可。首次在项目目录运行 `Install.command`（Windows 为 `Install.bat`，或命令行 `python3 run.py install`）。以后双击 `Start.command`（Windows 为 `Start.bat`）即可打开正式应用，默认地址是 http://127.0.0.1:8512。用 `python3 run.py stop` 停止。升级时在同一目录重新运行安装命令，SQLite 数据仍保存在原处。

课堂演示双击 `Demo.command`（Windows 为 `Demo.bat`），默认地址是 http://127.0.0.1:8514。首次安装好依赖后，演示可离线运行。它使用数据目录下独立的 `demo.sqlite`（与个人数据库分开）和合成用量记录。左侧 **Reset Demo** 恢复初始示例。停止演示运行 `python3 run.py stop --demo`。

## 数据和授权

- 在 **Settings** 里填写你愿意授权的日志文件或目录。Claude Code 常见位置是 `~/.claude/projects`，Codex 常见位置是 `~/.codex/sessions`。保存后先预览，再手动同步。
- 采集默认只保留元数据。勾选本地任务分析后，可提取类别、难度、长度和工具需求。数据库只保留派生特征。
- 在 **AI Usage** 查看真实日志计数和估算 Token。网页 Token 使用可见文字的字节数估算。缺失字段保持未知。订阅费、账单金额和 API 估算费用是不同的数据。
- 需要定期同步时运行 `python3 run.py sync enable`（目前仅 macOS 支持后台同步）。用 `python3 run.py sync disable` 停止后台同步。每个来源也可以在 Settings 单独暂停。

## Chrome 和 VS Code

在 Chrome 打开 chrome://extensions，开启开发者模式并加载 extensions/chrome。启动主程序，在插件点「连接 AI Optimizer」，回到网页点「允许」。打开聊天站点后，在弹窗分别选择本站建议和用量记录。使用公开样例验证。见[插件说明](../extensions/chrome/README.md)。

VS Code 可以用 `code --extensionDevelopmentPath=插件目录的绝对路径` 在开发宿主中打开 `extensions/vscode`。在命令面板用 **AI Optimizer: Export Usage Entry** 导出，再从 **History** 导入。这个版本需要手工输入型号或类别。

## 在 Claude Code、Codex、Gemini CLI 里看建议

运行 `python3 run.py hooks install claude-code`，程序会先列出要加进 `~/.claude/settings.json` 的内容，你回答 y 才会写入，写入前会备份原文件。之后在 Claude Code 里提问时，如果另一个 Claude 模型更合适，会多出一行建议，例如「建议：这题用 Haiku 就够（现在是 Opus）。输入 /model haiku 切换」。和推荐一致时什么都不显示。

- 建议在你的电脑上算出，不联网，问题原文不保存。
- 它从设置文件读当前模型。用 `/model` 切换会写进设置，能读到；只对当前会话生效的临时切换读不到。
- 移除：`python3 run.py hooks uninstall claude-code`，只删这一条。

Codex 和 Gemini CLI 也有官方的「提问前」钩子，用法相同，不需要包装命令：

- Codex：`python3 run.py hooks install codex`，写进 `~/.codex/hooks.json`。Codex 要求先信任新钩子：在 Codex 里打开 `/hooks` 确认一次，之前它会跳过这个钩子。当前模型从 Codex 传给钩子的信息里直接读到。比较的是 ChatGPT Plus 能选的模型。
- Gemini CLI：`python3 run.py hooks install gemini`，写进 `~/.gemini/settings.json`。当前模型从 `GEMINI_MODEL` 或设置里的 `model.name` 读。比较的是 Google AI Pro 能选的模型。
- 两者都提示「输入 /model 选择它」，因为它们的 `/model` 打开的是选择列表。
- 移除某一个：`python3 run.py hooks uninstall codex`（或 `gemini`）；`run.py uninstall` 会把三个都移除。

## 推荐和反馈

1. 打开 **New Task**，填入任务并核对类别、能力、预算和质量门槛。批量任务使用 **Batch Optimization**。
2. **RouterBench text ML** 适合复现历史研究；**API catalog + personal ratings** 使用当前价格和个人证据。缺乏精确型号表现的候选只供参考。
3. 完成任务后在 **历史记录**（更多工具里）将真实用量关联至任务，并给该执行评分。应用按实际使用的型号更新后续估计，也支持直接提交分类评分。Token 数量不作为质量反馈。
4. **Settings** 可以手动查 OpenAI 价格，或将后台检查设为每日／每周。要让计划生效，需要启用可选后台任务。其他厂商条目由人工核验。
5. **Insights** 显示个人证据量、类别、实际成本和重做记录。样本少的类别还不能下结论。

## 导出、删除和卸载

正式数据库默认在项目外：macOS 为 `~/Library/Application Support/AI Optimizer/personal_history.sqlite`，Windows 为 `%APPDATA%\AI Optimizer\personal_history.sqlite`，Linux 为 `~/.local/share/ai-optimizer/personal_history.sqlite`。可用 `ROUTER_DATA_DIR` 换目录，或用 `ROUTER_HISTORY_PATH` 指定文件。旧的 `data/personal_history.sqlite` 会在首次启动时自动复制过去，原文件保留。首次迁移保留本地 `*.pre-v3.sqlite` 快照，以便回退。Settings 支持导出用量、删除单条或某一来源。已删除的事件 ID 不会在重建游标时重新导入。若要彻底删除，包括既有迁移备份，需要单独清理备份。运行 `python3 run.py uninstall --keep-data` 可卸载并保留数据；`--delete-data` 删除当前主库。

## V3 补全版

- **Gemini CLI**：在 Settings 添加明确授权的项目 `chats` 文件夹，通常位于 `~/.gemini/tmp/<项目标识>/chats/`。当前版本处理 `session-*.jsonl` 会话日志。Token 计数直接来自日志。
- **推荐约束**：API 目录模式可填本批次剩余请求额度、选择具体推理模式并检查历史 p90 调用时间。时限筛选至少需要五条匹配的实测耗时。额度由你填写。
- **公开证据**：Settings 可录入已核查的公开二元通过率证据。填写来源链接、准确版本、环境、类别、通过数和样本数。系统采用 Wilson 下界，历史型号分数不会自动传给当前型号。
- **模型更新**：当前自动检查覆盖 OpenAI、Google、Anthropic 和 DeepSeek 的五个已登记条目。其他条目继续人工核验。
- **日期删除与恢复**：Settings 可按来源和 UTC 日期范围删除用量。要从备份恢复到单独文件，可运行 `.venv/bin/python -m src.privacy path/to/backup.sqlite path/to/new.sqlite`。验证后再用 `ROUTER_HISTORY_PATH` 显式选择恢复出的文件。

## V3.1 日常入口

- [README 中的快速开始](../README.md#快速开始中文)和[Chrome 插件说明](../extensions/chrome/README.md#中文说明)说明一键启动及图形配对。应用打开后，已保存的配对会启动本地桥接。
- Recommend 展示建议的依据、估算费用和可行备选。复杂的上下文、隐私、容量与推理限制仍在 More → Advanced routing 和 Batch Optimization。
- My Usage 按日历时间分组，区分真实计数、估算计数、实付金额与估算费用。可以下载 HTML 或 CSV。
- [离线演示](DEMO_GUIDE.md)继续使用隔离的演示库。

## V3.2 界面变化

- 左侧只有四个主入口：推荐、我的用量、模型、设置；其余工具（高级路由、批量优化、历史记录、洞察、研究结果）收在“更多工具”里。
- 先在设置中选择已订阅与可用的免费入口，确认地区及额外费用选择。推荐页支持纯文本、文字加附件和仅附件。结果里可以改任务类型，输入区可调整难度或更正 PDF 特征。没有可行结果时会显示预算、额度、能力或设置原因。
- 历史基准推荐会标明“历史”，并列出当前目录中可替代的模型；“去设置里补充评测证据”会打开设置 → 模型目录。那里列出每个当前模型的官方模型页和提供商发布评测的官方页面，可以单条录入，也可以下载模板、按 `model, version, environment, category, url, successes, samples` 填好后用 CSV 批量导入；任何一行不合格时整份文件都不会导入。应用不会自动生成分数。
- 设置分为：连接工具、数据管理、模型目录、个性化，以及最下方的危险操作区。
- 界面默认中文，左上角可切换 English。
- 在线试用版（`ROUTER_HOSTED=1`）的数据只保存在本次会话，隐藏本地日志、浏览器连接、后台任务和危险操作。
