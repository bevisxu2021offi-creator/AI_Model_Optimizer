# AI Optimizer V3.1 交付报告

V3.1 在本地分支 `v3.1-ux-release` 上实现日常推荐、隐私优先的浏览器连接、个人报告和课堂演示。研究求解器、模型、实验、数据与现有 PDF/PPT 文件继续使用 V3 版本。课程材料的更新集中于演示计划。

## 使用方式

macOS 上先双击 `Install_AI_Optimizer.command`，之后双击 `Launch_AI_Optimizer.command`。完成引导或跳过后输入任务，选择适合的质量与成本优先级。也可以在结果中复制提示词、查看估算依据、比较替代选项以及记录实际结果。只有历史基准证据时，应用明确标明状态，并限制外部模型入口。

在 Chrome 打开扩展管理页，开启开发者模式并加载 `extensions/chrome`。把扩展 ID 填入应用 Settings 的 Connect Browser，再把配对码填回扩展。配对后可在弹窗直接求解、查看今日使用量，以及为具体站点选择是否开启自动记录。自动捕获依赖站点授权和页面提供的可识别信息，估计值和可观测值分开显示。首次安装后，这些操作可在图形界面完成。

My Usage 按日期、模型和任务类别提供用量分布、可观测与估计成本、近期推荐，并导出本地 HTML 或 CSV。VS Code 提供 Recommend 命令，可选择复制选区后去本地应用推荐。

课堂演示用 `Launch_Demo.command` 启动。Guided demo 从合成用量走到单任务、批量求解、反馈和研究结果。Reset Demo 使用独立数据库。

## 验收边界

Chrome 扩展按开发者模式交付，尚未提交 Chrome Web Store。真实登录的 ChatGPT、Claude、Gemini 及个人 CLI 日志未经验证。没有招募新用户，也没有做完整的无障碍验收。常驻后台采集仍沿用已有同步工具和手动配置。macOS 的全新机器下载、Finder 双击和系统权限对话框需在目标机器实测。VS Code 在真实扩展宿主中验证激活和命令注册，选区与系统剪贴板的完整手动操作仍须验收。

[快速开始](../docs/QUICK_START.md) · [Chrome 指南](../docs/CHROME_EXTENSION_GUIDE.md) · [课堂演示指南](../docs/DEMO_GUIDE.md) · [操作对比](../archive/QA/V3_1_USABILITY_COMPARISON.md) · [实测结果](../archive/QA/V3_1_TEST_RESULTS.md) · [截图](screenshots/v3_1/after/)
