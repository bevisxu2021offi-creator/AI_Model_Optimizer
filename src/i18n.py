"""Interface text in Chinese (default) and English.

t("key", **values) returns the string for the language chosen in the sidebar. ROUTER_LANG=en|zh sets
the default. Keys missing from the active language fall back to English, then to the key itself.
"""
import os
import re

LANGUAGES = {"zh": "中文", "en": "English"}
STATE_KEY = "lang"

STRINGS = {
    # ---------------------------------------------------------------- shell & navigation
    "app.title": {"zh": "AI Optimizer", "en": "AI Optimizer"},
    "lang.label": {"zh": "语言 / Language", "en": "Language / 语言"},
    "nav.label": {"zh": "导航", "en": "Navigation"},
    "nav.more": {"zh": "更多工具", "en": "More tools"},
    "page.Recommend": {"zh": "推荐", "en": "Recommend"},
    "page.My Usage": {"zh": "用量", "en": "Usage"},
    "page.Models": {"zh": "模型", "en": "Models"},
    "page.Settings": {"zh": "设置", "en": "Settings"},
    "page.New Task": {"zh": "高级路由", "en": "Advanced routing"},
    "page.Batch Optimization": {"zh": "批量优化", "en": "Batch optimization"},
    "page.History": {"zh": "历史记录", "en": "History"},
    "page.Insights": {"zh": "洞察", "en": "Insights"},
    "page.Research": {"zh": "研究结果", "en": "Research"},
    "page.AI Usage": {"zh": "AI 用量", "en": "AI usage"},
    "page.Lab": {"zh": "实验室", "en": "Lab"},
    "page.Privacy": {"zh": "隐私说明", "en": "Privacy"},
    "nav.lab": {"zh": "实验室", "en": "Lab"},
    "footer.version": {"zh": "版本 {version}", "en": "Version {version}"},
    "lab.intro": {"zh": "高级工具都在这里，日常推荐用不到它们。", "en": "The advanced tools live here. Everyday recommendations don't need them."},
    "lab.New Task": {"zh": "手动设定运行环境、推理强度、截止时间和额度，看单个任务怎么分配。",
                     "en": "Set environments, reasoning effort, deadlines and quotas by hand for one task."},
    "lab.Batch Optimization": {"zh": "一次放入最多 100 个任务，用整数规划在预算内整体分配模型。",
                               "en": "Assign models to up to 100 tasks at once with integer programming, within a budget."},
    "lab.History": {"zh": "每次推荐和实际结果，可以补记或改评价。", "en": "Every recommendation and outcome; add or change ratings."},
    "lab.Insights": {"zh": "按任务类型看哪个模型对你最好用。", "en": "Which model works best for you, by task type."},
    "lab.Research": {"zh": "课程报告里的实验：预测误差、路由对比、稳健性。",
                     "en": "The course report's experiments: prediction error, routing comparisons, robustness."},
    "set.models": {"zh": "模型与价格", "en": "Models and prices"},
    "privacy.stored": {"zh": "**保存了什么**：每次使用的时间、模型、任务类型、token 数、花费和你的评价。",
                       "en": "**What is stored**: time, model, task type, tokens, cost and your rating for each use."},
    "privacy.not_stored": {"zh": "**不保存什么**：提问原文和回答原文。推荐时提问只在本机内存里处理，不写入数据库，也不上传。",
                           "en": "**What is not stored**: the text of prompts and answers. Prompts are processed in memory on this computer, never written to the database or uploaded."},
    "privacy.where": {"zh": "**存在哪里**：本机文件 `{path}`。", "en": "**Where**: the local file `{path}`."},
    "privacy.extension": {"zh": "**浏览器插件**：只发送派生的元数据（模型、时间、估算的 token 数），而且只发给这台电脑上的应用。",
                          "en": "**Browser extension**: sends only derived metadata (model, time, estimated tokens), and only to the app on this computer."},
    "privacy.delete": {"zh": "**删除**：在「设置」最底部可以删除全部数据。", "en": "**Delete**: Settings has a delete-everything option at the bottom."},
    "hosted.banner": {"zh": "这是试用版，数据只保存在本次会话里，请勿输入敏感信息。",
                      "en": "Trial version: your data is kept only for this browser session. Do not enter sensitive information."},
    "migrated": {"zh": "你的历史数据已从 {legacy} 复制到 {target}，旧文件仍保留。",
                 "en": "Your history was copied from {legacy} to {target}. The old file was kept."},
    "bridge.busy": {"zh": "浏览器桥接端口 {port} 已被占用，Chrome 插件暂时无法连接。请关闭单独运行的 "
                          "`python -m src.collectors.browser_bridge` 窗口或另一个 AI Optimizer，然后刷新页面。",
                    "en": "Browser bridge port {port} is already in use, so Chrome cannot connect. Close any "
                          "`python -m src.collectors.browser_bridge` window or other copy of AI Optimizer, then reload."},
    "demo.launch": {"zh": "启动离线 Demo", "en": "Launch offline Demo"},
    "demo.open": {"zh": "打开 Demo", "en": "Open Demo"},
    "demo.unsupported_hosted": {"zh": "离线 Demo 需要在你自己的电脑上运行，请在本地安装后使用。",
                                "en": "The offline demo runs on your own computer. Install the app locally to try it."},
    "demo.unsupported_missing": {"zh": "安装目录中缺少 run.py，无法启动 Demo。",
                                 "en": "run.py is missing from this installation."},
    "demo.symlink": {"zh": "请使用普通的独立 Demo 数据库文件。", "en": "Use a regular, isolated demo database."},

    # ---------------------------------------------------------------- onboarding tip bar
    "onb.title": {"zh": "第一次使用？", "en": "First time here?"},
    "onb.0": {"zh": "直接在下面描述任务就能拿到推荐。也可以花 30 秒了解怎么连接你的 AI 工具。",
              "en": "Describe a task below to get a recommendation right away, or take 30 seconds to see how to connect your AI tools."},
    "onb.1": {"zh": "你平时用哪些 AI 工具？", "en": "Which AI tools do you use?"},
    "onb.2": {"zh": "拿到第一次推荐后，可以在「设置 → 连接工具」里连接浏览器和本地日志。",
              "en": "After your first recommendation, connect your browser and local logs in Settings → Connect tools."},
    "onb.3": {"zh": "任务只在本机处理。在你明确启用某个来源之前，不会采集任何数据。",
              "en": "Your task is processed locally. Collection stays off until you explicitly enable a source."},
    "onb.start": {"zh": "开始使用", "en": "Start using"},
    "onb.next": {"zh": "下一步", "en": "Continue"},
    "onb.finish": {"zh": "完成", "en": "Done"},
    "onb.demo": {"zh": "试用 Demo", "en": "Try Demo"},
    "onb.skip": {"zh": "跳过，不再提示", "en": "Skip setup"},

    # ---------------------------------------------------------------- recommend
    "rec.tagline": {"zh": "描述你要做的事，我们推荐最合适、最省钱的 AI 模型。",
                    "en": "Describe what you want to do and we'll recommend the best-value AI model."},
    "rec.examples": {"zh": "试试这些例子：", "en": "Try an example:"},
    "rec.ex.code": {"zh": "写代码", "en": "Write code"},
    "rec.ex.email": {"zh": "写邮件", "en": "Write an email"},
    "rec.ex.math": {"zh": "解数学题", "en": "Solve a math problem"},
    "rec.ex.code.text": {"zh": "帮我修复这个 Python 函数的 bug，它按月份汇总销售额时结果不对。",
                         "en": "Fix the bug in this Python function that groups sales by month."},
    "rec.ex.email.text": {"zh": "帮我写一封给教授的邮件，请求把作业截止日期延后两天。",
                          "en": "Write an email to my professor asking for a two-day extension on the assignment."},
    "rec.ex.math.text": {"zh": "帮我解一道概率题：掷两颗骰子，点数之和为 7 的概率是多少？",
                         "en": "Solve this probability problem: what is the chance that two dice sum to 7?"},
    "rec.examples.more": {"zh": "示例任务", "en": "Example tasks"},
    "rec.demo_example": {"zh": "载入示例任务", "en": "Load example task"},
    "rec.task": {"zh": "你想完成什么？", "en": "What do you want to accomplish?"},
    "rec.placeholder": {"zh": "例如：帮我检查这份项目计划有哪些风险……",
                        "en": "Help me check this project plan for risks…"},
    "rec.priority": {"zh": "优先考虑", "en": "Priority"},
    "prio.Balanced": {"zh": "均衡", "en": "Balanced"},
    "prio.Best Quality": {"zh": "质量最好", "en": "Best Quality"},
    "prio.Lowest Cost": {"zh": "最便宜", "en": "Lowest Cost"},
    "rec.advanced": {"zh": "高级选项", "en": "Advanced Options"},
    "rec.budget": {"zh": "每个任务的预算上限（美元）", "en": "Maximum budget (USD)"},
    "rec.budget.help": {"zh": "单个任务预估费用的上限。费用按输入长度和 500 个输出 token 估算，不含工具调用和重试。",
                        "en": "Upper limit on one task's estimated cost, using the input length and 500 output tokens. Tool calls and retries are excluded."},
    "rec.budget.explain": {"zh": "预算 = 单个任务的预估费用上限。默认 $0.01；嫌推荐太少时可以调高。",
                           "en": "Budget = the most one task may cost. Default $0.01; raise it if nothing qualifies."},
    "rec.floor": {"zh": "最低质量要求", "en": "Minimum estimated quality"},
    "rec.floor.help": {"zh": "原术语：quality floor。质量分是同类题目中答对的比例（0–1）。",
                       "en": "Also called the quality floor. Quality is the share of similar tasks answered correctly (0–1)."},
    "rec.floor.explain": {"zh": "质量 {floor:.2f} ≈ 历史上同类题目约 {pct:.0%} 能答对的水平。",
                          "en": "Quality {floor:.2f} ≈ models that historically got about {pct:.0%} of similar tasks right."},
    "rec.source": {"zh": "证据来源", "en": "Evidence"},
    "src.Automatic": {"zh": "自动", "en": "Automatic"},
    "src.Current models": {"zh": "仅当前模型", "en": "Current models"},
    "src.Benchmark preview": {"zh": "历史基准数据", "en": "Historical benchmark data"},
    "rec.source.help": {"zh": "「历史基准数据」原术语为 RouterBench replay：用 2023–2024 年的公开基准结果估算，模型可能已下线。",
                        "en": "Historical benchmark data (RouterBench replay) uses 2023–2024 public benchmark results; those models may be retired."},
    "rec.more_constraints": {"zh": "需要容量、推理模式、隐私、工具或批量约束时，请用「更多工具 → 高级路由」。",
                             "en": "For capacity, reasoning, privacy, tools or batch constraints, use More tools → Advanced routing."},
    "rec.submit": {"zh": "推荐", "en": "Recommend"},
    "rec.spinner": {"zh": "正在寻找合适的模型……", "en": "Finding an eligible model…"},
    "rec.category": {"zh": "识别出的任务类型", "en": "Detected task type"},
    "rec.category.help": {"zh": "识别不对？换一个类型会自动重新推荐。", "en": "Wrong? Pick another type and the recommendation updates."},
    "rec.category.unsure": {"zh": "不太确定这是什么类型的任务，先按「通用」处理，请确认或修改。",
                            "en": "Not sure what kind of task this is, so it is treated as General. Please confirm or change it."},
    "cat.math": {"zh": "数学", "en": "Math"},
    "cat.code": {"zh": "编程", "en": "Code"},
    "cat.knowledge": {"zh": "知识问答", "en": "Knowledge"},
    "cat.reasoning": {"zh": "逻辑推理", "en": "Reasoning"},
    "cat.general": {"zh": "通用写作", "en": "General"},
    "rec.badge": {"zh": "推荐", "en": "RECOMMENDATION"},
    "rec.badge_hist": {"zh": "历史基准，非当前可用模型", "en": "HISTORICAL BENCHMARK · NOT A CURRENT MODEL"},
    "rec.why": {"zh": "在你的预算和质量要求内，它在「{priority}」上排名最高。",
                "en": "It fits your limits and ranks highest for {priority}."},
    "rec.cost": {"zh": "预估成本", "en": "Estimated cost"},
    "rec.quality": {"zh": "预估质量", "en": "Estimated quality"},
    "rec.go": {"zh": "去使用", "en": "Open AI provider"},
    "rec.go.help": {"zh": "在提供商页面选择对应的模型（如果有）。", "en": "Choose the exact model on the provider if available."},
    "rec.hist_note": {"zh": "这是 2023–2024 年基准数据里的模型，今天可能已经无法使用。下面是当前目录里可以替代的模型。",
                      "en": "This model comes from 2023–2024 benchmark data and may no longer be available. Current catalog alternatives are listed below."},
    "rec.current_alts": {"zh": "当前目录中的替代模型", "en": "Current catalog alternatives"},
    "rec.current_alts.none": {"zh": "当前目录里暂时没有这一类型的可用模型。", "en": "No current catalog model is listed for this task type."},
    "rec.current_alts.note": {"zh": "这些模型还没有这一类型的评测分数，所以不能正式推荐。补充评测证据后就能参与推荐。",
                              "en": "These models have no scores for this task type yet, so they cannot be recommended formally. Add evidence to include them."},
    "rec.add_evidence": {"zh": "去设置里补充评测证据", "en": "Add evaluation evidence in Settings"},
    "rec.feedback": {"zh": "这次用得怎么样？", "en": "How did it go?"},
    "rate.Good": {"zh": "好", "en": "Good"},
    "rate.Okay": {"zh": "一般", "en": "Okay"},
    "rate.Poor": {"zh": "差", "en": "Poor"},
    "rec.feedback.saved": {"zh": "已保存，之后的推荐会参考这次反馈。", "en": "Result saved. Future recommendations can use this feedback."},
    "rec.details": {"zh": "证据详情", "en": "Evidence details"},
    "rec.details.text": {"zh": "依据：{evidence} · 类型：{category} · 难度：{difficulty}",
                         "en": "Basis: {evidence} · Type: {category} · Difficulty: {difficulty}"},
    "rec.details.count": {"zh": "证据数量：{count}", "en": "Evidence count: {count}"},
    "difficulty.standard": {"zh": "普通", "en": "Standard"},
    "difficulty.complex": {"zh": "复杂", "en": "Complex"},
    "rec.alternatives": {"zh": "备选模型", "en": "View alternatives"},
    "rec.alternatives.none": {"zh": "在当前限制下没有其他模型。", "en": "No other configuration meets the current limits."},
    "col.model": {"zh": "模型", "en": "Model"},
    "col.quality": {"zh": "质量", "en": "Quality"},
    "col.cost": {"zh": "预估成本", "en": "Est. cost"},
    "col.evidence": {"zh": "依据", "en": "Evidence"},
    "col.provider": {"zh": "提供商", "en": "Provider"},
    "rec.copy": {"zh": "复制 prompt", "en": "Copy prompt"},
    "rec.save": {"zh": "保存推荐", "en": "Save recommendation"},
    "rec.saved": {"zh": "推荐已保存到历史记录。", "en": "Recommendation saved to History."},
    "rec.record": {"zh": "记录实际结果（用了别的模型？）", "en": "Record result"},
    "rec.record.caption": {"zh": "给你实际用的模型打分。历史基准模型今天可能已经用不了。",
                           "en": "Rate the model you actually used. Historical previews may not be available today."},
    "rec.record.model": {"zh": "实际使用的模型", "en": "Model used"},
    "rec.record.rating": {"zh": "效果如何？", "en": "How did it go?"},
    "rec.record.save": {"zh": "保存结果", "en": "Save result"},
    "rec.record.missing": {"zh": "请选择你实际使用的模型。", "en": "Choose the model you used."},
    "basis.Your rated outcomes": {"zh": "你的评分记录", "en": "Your rated outcomes"},
    "basis.Reviewed public benchmark": {"zh": "已审核的公开评测", "en": "Reviewed public benchmark"},
    "basis.Historical RouterBench predictions": {"zh": "历史基准预测", "en": "Historical benchmark predictions"},
    "basis.Historical benchmark category averages": {"zh": "历史基准中同类任务的平均表现", "en": "Historical benchmark averages for this task type"},

    # ---------------------------------------------------------------- no result
    "none.budget": {"zh": "预算不够：有模型达到质量要求，但预估费用都超过了你的预算。",
                    "en": "Budget too low: some models meet the quality bar, but all cost more than your budget."},
    "none.quality": {"zh": "质量要求太高：在预算内的模型，预估质量都低于你设的门槛。",
                     "en": "Quality bar too high: the models within budget are all estimated below your minimum quality."},
    "none.budget_and_quality": {"zh": "预算和质量要求同时太严：没有模型既够便宜又够好。",
                                "en": "Budget and quality bar are both too strict: no model is both cheap enough and good enough."},
    "none.no_evidence": {"zh": "缺少当前模型的数据：当前目录里的模型还没有这一类型的评分或评测证据。",
                         "en": "Missing data for current models: no current model has ratings or evaluation evidence for this task type yet."},
    "none.needs_tools": {"zh": "需要联网或文件工具：这个任务需要 {tools}，但没有已验证支持这些工具的模型。",
                         "en": "Needs web or file tools: this task needs {tools}, and no model with verified support for them is available."},
    "none.solver": {"zh": "优化器没能给出可行的模型。", "en": "The optimizer could not return a feasible model."},
    "none.kept": {"zh": "你的限制没有被自动放宽。可以点下面的按钮带着新参数重试。",
                  "en": "Your limits were not relaxed automatically. Use a button below to retry with new settings."},
    "retry.budget": {"zh": "预算提高到 ${value:.2f} 重试", "en": "Raise budget to ${value:.2f} and retry"},
    "retry.quality": {"zh": "质量要求降到 {value:.2f} 重试", "en": "Lower quality bar to {value:.2f} and retry"},
    "retry.benchmark": {"zh": "用历史基准看看", "en": "Try historical benchmark data"},
    "retry.models": {"zh": "到「模型」页查看各模型支持的工具。", "en": "See which tools each model supports on the Models page."},

    # ---------------------------------------------------------------- my usage
    "usage.period": {"zh": "时间段", "en": "Period"},
    "period.Today": {"zh": "今天", "en": "Today"},
    "period.Last 7 days": {"zh": "最近 7 天", "en": "Last 7 days"},
    "period.Last 30 days": {"zh": "最近 30 天", "en": "Last 30 days"},
    "period.All time": {"zh": "全部", "en": "All time"},
    "metric.Recorded activities": {"zh": "记录次数", "en": "Recorded activities"},
    "metric.Measured tokens": {"zh": "实测 token", "en": "Measured tokens"},
    "metric.Estimated tokens": {"zh": "估算 token", "en": "Estimated tokens"},
    "metric.Actual cost": {"zh": "实际费用", "en": "Actual cost"},
    "metric.Estimated cost": {"zh": "估算费用", "en": "Estimated cost"},
    "metric.Unavailable": {"zh": "暂无", "en": "Unavailable"},
    "usage.empty": {"zh": "这个时间段还没有用量记录。下一步可以：", "en": "No activity in this period yet. Next steps:"},
    "usage.empty.connect": {"zh": "去设置连接工具", "en": "Connect a tool in Settings"},
    "usage.empty.recommend": {"zh": "先做一次推荐", "en": "Get a recommendation first"},
    "usage.empty.import": {"zh": "导入用量文件", "en": "Import a usage file"},
    "usage.over_time": {"zh": "每天的使用次数", "en": "Activity over time"},
    "usage.by_model": {"zh": "按模型", "en": "By model"},
    "usage.by_task": {"zh": "按任务类型", "en": "By task"},
    "usage.cost_by_model": {"zh": "按模型统计费用", "en": "Cost by model"},
    "usage.unknown": {"zh": "未知", "en": "Unknown"},
    "usage.uncategorized": {"zh": "未分类", "en": "Uncategorized"},
    "usage.note": {"zh": "实测和估算的数字分开显示；缺失的用量或账单显示为「暂无」。",
                   "en": "Measured and estimated numbers are shown separately. Missing usage or billing is shown as unavailable."},
    "usage.export_html": {"zh": "导出报告（HTML）", "en": "Export report (HTML)"},
    "usage.export_data": {"zh": "导出明细数据", "en": "Export activity data"},
    "usage.download_csv": {"zh": "下载 CSV", "en": "Download CSV"},

    # ---------------------------------------------------------------- settings
    "set.connect": {"zh": "连接工具", "en": "Connect tools"},
    "set.chrome": {"zh": "Chrome 插件", "en": "Chrome extension"},
    "set.chrome.saved": {"zh": "Chrome 已配对。本地桥接会随应用一起启动。", "en": "Chrome pairing saved. The local bridge starts with this app."},
    "set.chrome.paste": {"zh": "把这个配对码粘贴到插件的 Settings 里，请勿泄露。", "en": "Paste this code into the extension’s Settings. Keep it private."},
    "set.chrome.disconnect": {"zh": "断开 Chrome", "en": "Disconnect Chrome"},
    "set.chrome.load": {"zh": "把 extensions/chrome 复制到一个固定位置（不要放在「下载」里），再在 Chrome 开发者模式中加载。",
                        "en": "Copy extensions/chrome to a permanent folder (not Downloads), then load it in Chrome Developer mode."},
    "set.chrome.id": {"zh": "插件 ID（Extension ID）", "en": "Extension ID"},
    "set.chrome.id.help": {"zh": "插件的 ID 是固定的，已经填好；和插件 Settings 里显示的一致即可。",
                           "en": "The extension's ID is fixed and already filled in; it matches the ID shown in the extension's Settings."},
    "set.chrome.create": {"zh": "生成配对码", "en": "Create pairing code"},
    "set.logs": {"zh": "本地日志", "en": "Local logs"},
    "set.logs.caption": {"zh": "选择一个具体的 JSONL 文件或专用日志文件夹。只保存元数据。保存来源并同步后才开始采集。",
                         "en": "Select a specific JSONL file or dedicated log folder. Only metadata is stored. Collection starts when you save the source and sync."},
    "set.logs.path": {"zh": "授权的日志路径", "en": "Authorized log path"},
    "set.logs.enable": {"zh": "启用此来源", "en": "Enable source"},
    "set.logs.learn": {"zh": "在本机分析任务文本并保留派生特征", "en": "Analyze task text locally and retain derived features"},
    "set.logs.save": {"zh": "保存来源", "en": "Save source"},
    "set.logs.bad_path": {"zh": "请选择一个已存在的专用日志文件夹或 JSONL 文件。", "en": "Select an existing dedicated log folder or JSONL file."},
    "set.logs.preview": {"zh": "预览已保存的来源", "en": "Preview saved source"},
    "set.logs.preview.empty": {"zh": "第一个日志文件里没有包含用量的记录。", "en": "No usage-bearing records in the first log file."},
    "set.logs.sync": {"zh": "同步已启用的来源", "en": "Sync enabled sources"},
    "set.logs.rebuild": {"zh": "重建已启用来源的游标", "en": "Rebuild enabled source cursors"},
    "set.logs.rebuilt": {"zh": "游标已清空。已删除的事件不会被重新导入。", "en": "Cursors cleared. Deleted event IDs remain blocked."},
    "set.logs.no_background": {"zh": "暂不支持后台同步（`python run.py sync enable` 目前只支持 macOS），可以随时手动点「同步已启用的来源」。",
                               "en": "Background sync (`python run.py sync enable`) is only available on macOS for now. Click Sync enabled sources whenever you want to import new usage."},
    "set.logs.background": {"zh": "需要定时同步时，在项目目录运行 `python run.py sync enable`（macOS）。",
                            "en": "For automatic syncing, run `python run.py sync enable` in the project folder (macOS)."},
    "set.data": {"zh": "数据管理", "en": "Data management"},
    "set.data.export": {"zh": "导出用量元数据", "en": "Export usage metadata"},
    "set.data.empty": {"zh": "还没有用量记录。", "en": "No usage recorded yet."},
    "set.data.source": {"zh": "要删除的用量来源", "en": "Usage source to delete"},
    "set.data.all": {"zh": "全部", "en": "All"},
    "set.data.event": {"zh": "只删除这一条（可选）", "en": "Delete only this event (optional)"},
    "set.data.use_dates": {"zh": "限定 UTC 日期范围", "en": "Restrict to a UTC date range"},
    "set.data.dates": {"zh": "UTC 日期范围（包含两端）", "en": "UTC date range (both endpoints included)"},
    "set.data.confirm": {"zh": "确认删除所选用量", "en": "Confirm deletion of the selected usage"},
    "set.data.delete": {"zh": "删除所选用量", "en": "Delete selected usage"},
    "set.data.both_dates": {"zh": "请选择起止两个日期。", "en": "Select both date endpoints."},
    "set.catalog": {"zh": "模型目录", "en": "Model catalog"},
    "set.catalog.caption": {"zh": "从 OpenAI、Google、Anthropic、DeepSeek 官网核对 5 个条目，其余条目人工维护。",
                            "en": "Checks five entries on official OpenAI, Google, Anthropic and DeepSeek pages. Other entries are maintained manually."},
    "set.catalog.schedule": {"zh": "后台检查频率", "en": "Background catalog check"},
    "sched.Off": {"zh": "关闭", "en": "Off"},
    "sched.Daily": {"zh": "每天", "en": "Daily"},
    "sched.Weekly": {"zh": "每周", "en": "Weekly"},
    "set.catalog.save": {"zh": "保存检查计划", "en": "Save update schedule"},
    "set.catalog.saved_mac": {"zh": "已保存。启用 macOS 后台同步后会按计划检查。", "en": "Saved. Scheduled checks run when the optional macOS background sync is enabled."},
    "set.catalog.saved_other": {"zh": "已保存。这个系统暂不支持后台同步，请用「立即检查」。", "en": "Saved. Background sync is not available on this system yet. Use Check public catalog now."},
    "set.catalog.check": {"zh": "立即检查公开目录", "en": "Check public catalog now"},
    "set.catalog.log": {"zh": "最近的检查记录", "en": "Recent checks"},
    "set.evidence": {"zh": "补充已审核的公开评测证据", "en": "Add reviewed public quality evidence"},
    "set.evidence.caption": {"zh": "填入某个具体配置可比较的二元（通过/失败）评测结果。没有个人证据时，应用使用保守的 Wilson 下界。",
                             "en": "Enter comparable binary pass/fail results for an exact configuration. The app uses a conservative Wilson score when personal evidence is unavailable."},
    "set.evidence.model": {"zh": "模型", "en": "Evidence model"},
    "set.evidence.version": {"zh": "评测中报告的版本", "en": "Version reported in the evaluation"},
    "set.evidence.environment": {"zh": "评测中报告的运行环境", "en": "Environment reported in the evaluation"},
    "set.evidence.category": {"zh": "评测的任务类型", "en": "Evaluated category"},
    "set.evidence.url": {"zh": "公开评测结果链接", "en": "Public benchmark results URL"},
    "set.evidence.samples": {"zh": "二元结果数量", "en": "Binary outcomes"},
    "set.evidence.successes": {"zh": "成功数量", "en": "Successful outcomes"},
    "set.evidence.reviewed": {"zh": "我已核对来源、具体配置和结果定义", "en": "I checked the source, exact configuration and outcome definition"},
    "set.guide": {"zh": "去哪里找公开评测", "en": "Where to find public evaluations"},
    "set.guide.caption": {"zh": "下面是每个当前模型的官方模型页，以及提供商发布模型卡 / 系统卡评测结果的官方页面。"
                                "应用不会自动读取或编造分数：请自己查阅，只录入版本和运行环境都一致的通过/失败计数。",
                          "en": "Each current model's official page and where its provider publishes model or system "
                                "cards with evaluation results. The app never reads or invents scores: check them "
                                "yourself and record pass/fail counts only for the exact version and environment."},
    "col.model_page": {"zh": "官方模型页", "en": "Model page"},
    "col.evaluations": {"zh": "官方评测发布处", "en": "Published evaluations"},
    "col.version": {"zh": "版本", "en": "Version"},
    "col.environment": {"zh": "运行环境", "en": "Environment"},
    "set.bulk": {"zh": "用 CSV 批量导入已复核的评测", "en": "Import reviewed evaluations from CSV"},
    "set.bulk.caption": {"zh": "列：`model`, `version`, `environment`, `category`, `url`, `successes`, `samples`（与单条录入相同）。"
                               "`category` 取 `math` / `code` / `knowledge` / `reasoning` / `general`，`url` 必须是 https，"
                               "`samples` 至少 10。任何一行不合格时整份文件都不会导入。重复导入同一文件不会产生重复记录。",
                         "en": "Columns: `model`, `version`, `environment`, `category`, `url`, `successes`, `samples` (the same "
                               "fields as a single entry). `category` is `math` / `code` / `knowledge` / `reasoning` / `general`, "
                               "`url` must be https and `samples` at least 10. If any row fails, nothing is imported. "
                               "Importing the same file again adds no duplicates."},
    "set.bulk.template": {"zh": "下载模板（已填好当前模型的版本和运行环境，不含分数）",
                          "en": "Download template (current models' versions and environments, no scores)"},
    "set.bulk.file": {"zh": "评测 CSV 文件", "en": "Evaluation CSV"},
    "set.bulk.reviewed": {"zh": "文件中的每一行我都已核对来源、具体配置和结果定义",
                          "en": "I checked the source, exact configuration and outcome definition of every row"},
    "set.bulk.import": {"zh": "导入评测", "en": "Import evaluations"},
    "set.bulk.done": {"zh": "已导入 {n} 条评测证据。", "en": "Imported {n} evaluation rows."},
    "set.bulk.failed": {"zh": "没有导入任何内容。请修正下面的行后重试：", "en": "Nothing was imported. Fix these rows and try again:"},
    "set.bulk.row": {"zh": "第 {line} 行：{message}", "en": "Line {line}: {message}"},
    "set.evidence.save": {"zh": "保存证据", "en": "Save reviewed evidence"},
    "set.personal": {"zh": "个性化", "en": "Personalization"},
    "set.personal.caption": {"zh": "控制你的评分对推荐的影响有多大。", "en": "Control how much your own ratings affect recommendations."},
    "prefs.title": {"zh": "学习偏好", "en": "Learning preferences"},
    "prefs.half_life": {"zh": "反馈半衰期（天）", "en": "Feedback half-life (days)"},
    "prefs.half_life.help": {"zh": "越早的评分权重越低；过了这么多天，权重减半。", "en": "Older ratings count less; after this many days a rating counts half."},
    "prefs.prior": {"zh": "基准先验权重", "en": "Benchmark prior weight"},
    "prefs.prior.help": {"zh": "相当于多少条个人评分的基准数据。数值越大，个人评分影响越小。", "en": "How many personal ratings the benchmark is worth. Higher means your ratings move estimates less."},
    "set.danger": {"zh": "危险操作", "en": "Danger zone"},
    "set.danger.confirm": {"zh": "确认删除全部用量并暂停所有来源", "en": "Confirm deletion and pause of all usage sources"},
    "set.danger.delete": {"zh": "删除全部用量元数据", "en": "Delete usage metadata"},
    "set.demo": {"zh": "Demo 模式下不能使用实时日志来源。", "en": "Live log sources are disabled in Demo Mode."},

    # ---------------------------------------------------------------- advanced routing terms (B5)
    "route.mode": {"zh": "用哪种数据估算", "en": "Evidence used for estimates"},
    "route.mode.help": {"zh": "原术语：RouterBench text ML（按任务文本预测）、RouterBench replay（历史基准数据）、"
                              "API catalog + personal ratings（当前模型目录 + 个人评分）。",
                        "en": "Original terms: RouterBench text ML, RouterBench replay, API catalog + personal ratings."},
    "route.replay.info": {"zh": "历史基准数据：用 11 个历史模型配置在基准题上的实际表现和费用来估算。",
                          "en": "Historical benchmark data: estimates use how 11 historical model configurations performed, and what they cost, on benchmark tasks."},
    "route.catalog.info": {"zh": "正式分配只使用具体模型的个人评分，或已审核的公开二元评测证据。",
                           "en": "Formal assignments use exact-model personal ratings or reviewed public binary outcome evidence."},
    "route.deadline": {"zh": "大多数请求的耗时上限（秒，0 = 不限）", "en": "Time limit for most requests (seconds, 0 = no limit)"},
    "route.deadline.help": {"zh": "原术语：p90 call duration，即 90% 的调用能在这个时间内完成。",
                            "en": "Original term: p90 call duration, the time within which 90% of calls finish."},
    "route.score": {"zh": "达标分数", "en": "Qualifying score"},
    "route.score.help": {"zh": "「达标分数」原术语为 Eligibility score：用于判断是否达到质量门槛的分数（启用保守下界时为下界）。",
                         "en": "Qualifying score (originally Eligibility score): the score compared with the quality floor; the lower bound when conservative bounds are on."},

    # ---------------------------------------------------------------- other pages: empty states
    "history.empty": {"zh": "还没有个人评分。下一步可以：", "en": "Cold start · No personal ratings recorded. Next steps:"},
    "insights.empty": {"zh": "还没有足够的反馈来比较模型。下一步可以：", "en": "Record explicit outcomes to compare models within a category. Next steps:"},
    "goto.history": {"zh": "去历史记录打分", "en": "Rate results in History"},
    # Models
    "models.training": {"zh": "历史训练估计", "en": "Historical training estimates"},
    "models.catalog": {"zh": "API 模型目录", "en": "API model catalog"},
    "models.catalog.help": {"zh": "目录中的模型需要有匹配的结果数据，才能参与推荐。",
                            "en": "Catalog entries require matching outcome data before they can enter the router."},
    # Research
    "research.heldout": {"zh": "留出集研究结果", "en": "Held-out research results"},
    "research.ablation": {"zh": "补充：部分反馈消融实验", "en": "Supplementary partial-feedback ablation"},
    "research.v2": {"zh": "V2 对比", "en": "V2 comparison"},
    # Insights
    "insights.outcomes": {"zh": "个人结果证据", "en": "Personal outcome evidence"},
    "insights.range": {"zh": "反馈日期范围 {start} 至 {end}。分数只使用同一模型、同一类别且带日期的反馈。"
                                "非正式评分和样本过少都会限制比较。",
                       "en": "Feedback date range {start} to {end}. Scores use dated feedback for the exact model and "
                             "category. Informal ratings and sparse samples limit comparisons."},
    "insights.sparse": {"zh": "样本少", "en": "Sparse"},
    "insights.descriptive": {"zh": "描述性", "en": "Descriptive"},
    "insights.cost": {"zh": "成本与返工证据", "en": "Cost and rework evidence"},
    "insights.cost.help": {"zh": "计数表示每项指标的覆盖量。上报的重试次数反映返工，和质量分开衡量。",
                           "en": "Counts show coverage for each metric. Reported retries measure rework activity "
                                 "separately from quality."},
    # Demo AI Usage
    "act.run": {"zh": "运行示例采集器", "en": "Run Sample Collectors"},
    "act.imported": {"zh": "导入了 {n} 条新的示例事件。", "en": "Imported {n} new sample events."},
    "act.range": {"zh": "时间范围", "en": "Time range"},
    "act.days": {"zh": "最近 {n} 天", "en": "{n}"},
    "act.all": {"zh": "全部时间", "en": "All time"},
    "act.empty": {"zh": "这个时间段没有用量。可以在设置里连接本地来源，或在历史记录里导入元数据。",
                  "en": "No usage in this time range. Connect a local source in Settings or import metadata in History."},
    "act.events": {"zh": "用量事件", "en": "Usage events"},
    "act.reported_tokens": {"zh": "上报的总 Token", "en": "Reported total tokens"},
    "act.estimated_tokens": {"zh": "估算 Token", "en": "Estimated tokens"},
    "act.actual_cost": {"zh": "实际费用", "en": "Actual cost"},
    "act.estimated_cost": {"zh": "估算费用", "en": "Estimated cost"},
    "act.unknown": {"zh": "未知", "en": "Unknown"},
    # History
    "hist.title": {"zh": "个人历史", "en": "Personal History"},
    "hist.link.task": {"zh": "要关联的任务", "en": "Task to link"},
    "hist.link.event": {"zh": "要关联的用量事件", "en": "Usage event to link"},
    "hist.link.submit": {"zh": "关联实际用量", "en": "Link observed usage"},
    "hist.score.select": {"zh": "给已关联的执行打分", "en": "Score a linked execution"},
    "hist.score.slider": {"zh": "执行质量评分", "en": "Execution quality rating"},
    "hist.score.submit": {"zh": "保存执行反馈", "en": "Save execution feedback"},
    "hist.search": {"zh": "按类别或模型搜索评分", "en": "Search ratings by category or model"},
    "hist.import": {"zh": "导入用量元数据", "en": "Import usage metadata"},
    "hist.import.file": {"zh": "用量 CSV 或 JSON 文件", "en": "Usage CSV or JSON"},
    "hist.import.button": {"zh": "导入用量", "en": "Import usage"},
    "hist.imported": {"zh": "已导入 {n} 条事件。", "en": "Imported {n} events."},
    "hist.edit.select": {"zh": "选择要修改或删除的评分", "en": "Select a rating to edit or delete"},
    "hist.edit.slider": {"zh": "修改后的质量评分", "en": "Revised quality rating"},
    "hist.edit.update": {"zh": "更新所选评分", "en": "Update selected rating"},
    "hist.edit.delete": {"zh": "删除所选评分", "en": "Delete selected rating"},
    "hist.fb.category": {"zh": "反馈类别", "en": "Feedback category"},
    "hist.fb.model": {"zh": "实际使用的模型", "en": "Exact model used"},
    "hist.fb.score": {"zh": "个人质量评分", "en": "Personal quality rating"},
    "hist.fb.save": {"zh": "保存评分", "en": "Save rating"},
    "hist.csv.help": {"zh": "CSV 列：task_category、model_used、quality_score。",
                      "en": "CSV columns: task_category, model_used, quality_score."},
    "hist.csv.file": {"zh": "导入个人评分", "en": "Import personal ratings"},
    "hist.csv.button": {"zh": "导入 CSV", "en": "Import CSV"},
    "hist.delete.confirm": {"zh": "确认删除全部本地评分", "en": "Confirm deletion of all local ratings"},
    "hist.delete.button": {"zh": "删除全部个人历史", "en": "Delete all personal history"},
    # Advanced routing and batch optimisation
    "route.load_batch": {"zh": "载入批量示例", "en": "Load batch preset"},
    "route.demo_task": {"zh": "演示任务", "en": "Demo task"},
    "route.load_task": {"zh": "载入任务示例", "en": "Load task preset"},
    "route.tasks": {"zh": "任务（每行一个）", "en": "Tasks, one per line"},
    "route.task": {"zh": "任务", "en": "Task"},
    "route.default_task": {"zh": "帮我解一道概率题。", "en": "Help me solve a probability problem."},
    "route.local_only": {"zh": "只推荐在本地执行的配置", "en": "Only recommend configurations that execute locally"},
    "route.envs": {"zh": "允许的 API 环境", "en": "Allowed API environments"},
    "route.reasoning_required": {"zh": "要求有文档说明的推理模式", "en": "Require a documented reasoning mode"},
    "route.effort": {"zh": "指定推理模式", "en": "Required exact reasoning mode"},
    "route.any": {"zh": "不限", "en": "Any"},
    "route.quotas": {"zh": "本批次的模型请求额度", "en": "Model request quotas for this batch"},
    "route.quota_models": {"zh": "为这些具体配置设置剩余请求数",
                           "en": "Set remaining requests for these exact configurations"},
    "route.quota_one": {"zh": "剩余请求数 · {model}", "en": "Remaining requests · {model}"},
    "route.local_note": {"zh": "API 目录中的所有配置都在提供商的服务器上运行。",
                         "en": "All configurations in the API catalog execute on provider infrastructure."},
    "route.regression": {"zh": "使用已验证的输出 Token 回归（基于已关联的本地记录）",
                         "en": "Use validated output-token regression from linked local records"},
    "route.regression.item": {"zh": "{model}：{point} tokens，验证 MAE {mae:.0f}，中位数基线 {baseline:.0f}"
                                    "（训练 {n_train} / 验证 {n_val} 个任务）",
                              "en": "{model}: {point} tokens, validation MAE {mae:.0f} vs median {baseline:.0f} "
                                    "({n_train} training / {n_val} validation tasks)"},
    "route.regression.none": {"zh": "没有哪个模型的输出回归既有足够的实测记录、验证误差又低于中位数。",
                              "en": "No output regression has enough measured history and a lower validation "
                                    "error than its median."},
    "route.model_history": {"zh": "有五次实测调用时，按模型估算输出 Token",
                            "en": "Use model-specific output estimates when supported by five measured calls"},
    "route.tokens_in": {"zh": "每个任务的输入 Token", "en": "Input tokens per task"},
    "route.tokens_out": {"zh": "每个任务计费的输出 Token", "en": "Billed output tokens per task"},
    "route.middle_half": {"zh": "该类别已记录的 {n} 次输出中，中间一半在 {low:,.0f}–{high:,.0f} tokens。",
                          "en": "Middle half of {n} recorded category outputs: {low:,.0f}–{high:,.0f} tokens."},
    "route.token_note": {"zh": "输入按 UTF-8 字节粗略估算；输出用该类别的历史中位数，没有记录时按 500 tokens 规划。",
                         "en": "Input uses a rough UTF-8 bytes estimate. Output uses the category history median "
                               "or a 500-token planning assumption."},
    "route.missing_limit": {"zh": "缺少已核实的输出上限", "en": "Missing verified output limit"},
    "route.missing_evidence": {"zh": "缺少结果证据", "en": "Missing outcome evidence"},
    "route.unverified": {"zh": "未经验证的候选", "en": "Unverified candidates"},
    "route.cost_note": {"zh": "估算只针对一次未缓存的文本请求，不含账户、工具和重试费用。",
                        "en": "Estimates apply to one uncached text request and exclude account, tool and retry charges."},
    "route.difficulty": {"zh": "估计难度：{value}", "en": "Estimated difficulty: {value}"},
    "diff.standard": {"zh": "一般", "en": "standard"},
    "diff.complex": {"zh": "复杂", "en": "complex"},
    "route.task_category": {"zh": "任务 {i} 类别", "en": "Task {i} category"},
    "route.task_tools": {"zh": "任务 {i} 需要的工具", "en": "Task {i} required tools"},
    "tool.web": {"zh": "联网搜索", "en": "web"},
    "tool.file editing": {"zh": "编辑文件", "en": "file editing"},
    "route.budget": {"zh": "总估算预算（美元）", "en": "Total estimated budget (USD)"},
    "route.threshold": {"zh": "每个任务的最低估算质量", "en": "Minimum estimated quality per task"},
    "route.objective": {"zh": "目标", "en": "Objective"},
    "obj.Minimize cost": {"zh": "成本最低", "en": "Minimize cost"},
    "obj.Maximize quality": {"zh": "质量最高", "en": "Maximize quality"},
    "route.capacity": {"zh": "每个模型最多分配的任务数", "en": "Maximum tasks per model"},
    "route.exclude": {"zh": "排除不可用的配置", "en": "Exclude unavailable configurations"},
    "route.robust": {"zh": "使用保守的基准下界（仅公开数据）", "en": "Use conservative benchmark bounds (public data only)"},
    "route.robust_cost": {"zh": "为历史成本的不确定性预留余量", "en": "Reserve for historical cost uncertainty"},
    "route.similar": {"zh": "相似的已完成任务", "en": "Similar completed tasks"},
    "route.similar.help": {"zh": "先按同类别，再按提示长度最接近排序。记录的结果属于实际使用的模型。",
                           "en": "Same category, then closest prompt length. Recorded outcomes belong to the actual model."},
    "route.optimize": {"zh": "优化分配", "en": "Optimize assignments"},
    "route.no_tools": {"zh": "以下任务没有已验证具备所需工具的配置：{tasks}。",
                       "en": "No configurations with verified tool access for task(s) {tasks}."},
    "route.no_config": {"zh": "没有配置同时满足当前的环境、隐私、可用性和 Token 条件。",
                        "en": "No configuration meets the current environment, privacy, availability and token filters."},
    "route.solver": {"zh": "求解状态：{status}。请检查预算、质量门槛和容量。",
                     "en": "Solver status: {status}. Review the budget, quality floor, and capacity."},
    "route.success": {"zh": "最优估算成本 USD {cost:.6f} · 平均质量 {quality:.3f}",
                      "en": "Optimal estimated cost USD {cost:.6f} · Mean quality {quality:.3f}"},
    "route.success.help": {"zh": "列出的每个分配都满足所选的质量门槛、估算预算和容量。分数基于下表中的证据数量。",
                           "en": "Each listed assignment meets the selected quality floor, estimated budget and "
                                 "capacity. Scores use the evidence counts shown below."},
    "route.others": {"zh": "其他可行选择", "en": "Other feasible choices"},
    # Demo shell and guide
    "demo.banner": {"zh": "课堂演示 · 用量和反馈都是合成数据，公开基准的预测在本地运行。",
                    "en": "Classroom demo · Synthetic usage and feedback. Public benchmark predictions run locally."},
    "demo.reset": {"zh": "重置 Demo", "en": "Reset Demo"},
    "demo.guide": {"zh": "引导演示", "en": "Guided demo"},
    "demo.start": {"zh": "开始引导演示", "en": "Start Guided Demo"},
    "demo.step": {"zh": "第 {n} 步，共 {total} 步", "en": "Step {n} of {total}"},
    "demo.previous": {"zh": "上一步", "en": "Previous"},
    "demo.next": {"zh": "下一步", "en": "Next"},
    "demo.restart": {"zh": "重新开始引导", "en": "Restart guide"},
    "demo.step.0": {"zh": "查看合成的用量数据，并运行示例采集器。", "en": "View synthetic usage and run sample collectors."},
    "demo.step.1": {"zh": "载入编程示例，获取推荐。", "en": "Load the coding preset and request a recommendation."},
    "demo.step.2": {"zh": "查看推荐的模型、证据和估算费用。", "en": "Review the model, evidence and estimated cost."},
    "demo.step.3": {"zh": "载入批量示例，在更小的预算下比较结果。",
                    "en": "Load the batch preset and compare the result under a smaller budget."},
    "demo.step.4": {"zh": "展开「记录实际结果」，保存一次模拟的模型评分。",
                    "en": "Open Record result and save a simulated model rating."},
    "preset.Simple Writing": {"zh": "简单写作", "en": "Simple Writing"},
    "preset.Coding": {"zh": "编程", "en": "Coding"},
    "preset.Research": {"zh": "调研", "en": "Research"},
    "preset.Mathematics": {"zh": "数学", "en": "Mathematics"},
    "demo.step.5": {"zh": "查看留出集上的研究结果。", "en": "Review the held-out research results."},
}

# Plain-language names for the routing modes (B5). The original terms stay in the help text.
ROUTING_MODES = {
    "RouterBench text ML": {"zh": "按任务文本预测（历史基准）", "en": "Predict from task text (historical benchmark)"},
    "RouterBench replay": {"zh": "历史基准数据", "en": "Historical benchmark data"},
    "API catalog + personal ratings": {"zh": "当前模型目录 + 个人评分", "en": "Current catalog + your ratings"},
}

# English messages raised by the core modules, shown translated in the interface.
ERRORS_ZH = {
    "Enter one task, up to 6,000 characters.": "请输入一个任务，最多 6000 个字符。",
    "Choose an available recommendation option.": "请选择可用的推荐选项。",
    "Paste the 32-letter ID shown by Chrome.": "请粘贴 Chrome 显示的 32 位字母 ID。",
    "Use a public HTTPS evidence URL.": "请使用公开的 HTTPS 评测链接。",
    "Successes and samples must be whole numbers.": "成功数和样本数必须是整数。",
    "No evidence rows found.": "文件里没有找到证据行（模板里留空的行会被跳过）。",
    "CSV columns must be: model, version, environment, category, url, successes, samples.":
        "CSV 的列必须是：`model`, `version`, `environment`, `category`, `url`, `successes`, `samples`。",
    "Evidence must match the exact model, version and execution environment.": "证据必须与具体的模型、版本和运行环境一致。",
    "Provide at least ten labeled binary outcomes for a supported category.": "请为支持的任务类型提供至少 10 个二元结果。",
    "The start date must precede the end date.": "开始日期必须早于结束日期。",
    "Select an existing backup.": "请选择一个已存在的备份。",
    "Recovery requires a new destination. The active database is preserved.": "恢复需要一个新的目标文件，当前数据库保持不变。",
    "The backup failed integrity validation.": "备份没有通过完整性校验。",
    "The selected task does not exist.": "所选任务不存在。",
    "The usage event is missing or already linked.": "该用量记录不存在或已经关联。",
    "Provide a nonempty CSV or a JSON array.": "请提供非空的 CSV 或 JSON 数组。",
    "Every usage event needs an ISO 8601 timestamp with timezone.": "每条用量记录都需要带时区的 ISO 8601 时间戳。",
    "Timestamps need a timezone.": "时间戳需要包含时区。",
    "Metadata labels and identifiers must be strings.": "元数据标签和标识必须是字符串。",
    "Token measurement must be measured or estimated.": "token 计量方式必须是 measured 或 estimated。",
    "Quality must be in [0, 1] and success must be 0 or 1.": "质量必须在 0 到 1 之间，success 必须是 0 或 1。",
    "Mark quality as observed or user_rating.": "请把质量标记为 observed 或 user_rating。",
    "Use known categories, exact model IDs and scores from 0 to 1.": "请使用已知的任务类型、准确的模型 ID 和 0 到 1 之间的分数。",
    "Unknown update schedule.": "未知的检查计划。",
    "Enter 1 to 100 tasks.": "请输入 1 到 100 个任务。",
    "Reset requires the isolated demo database.": "重置只能用于独立的 Demo 数据库。",
}
ERROR_PATTERNS_ZH = [
    (re.compile(r"^(\w+) must be a nonnegative integer\.$"), "{0} 必须是非负整数。"),
    (re.compile(r"^(\w+) must be finite and nonnegative\.$"), "{0} 必须是有限的非负数。"),
]


def _session():
    try:
        import streamlit as st
        return st.session_state
    except Exception:  # pragma: no cover - outside Streamlit
        return {}


def default_language(locale=None):
    """ROUTER_LANG if set; otherwise the browser's language (zh-* → Chinese, anything else → English);
    Chinese when the browser does not say."""
    value = os.environ.get("ROUTER_LANG", "").lower()
    if value in LANGUAGES:
        return value
    if locale:
        return "zh" if str(locale).lower().startswith("zh") else "en"
    return "zh"


def browser_locale():
    try:
        import streamlit as st
        return st.context.locale
    except Exception:
        return None


def lang():
    try:
        value = _session().get(STATE_KEY)
    except Exception:
        value = None
    return value if value in LANGUAGES else default_language()


def t(key, **values):
    entry = STRINGS.get(key)
    text = key if entry is None else entry.get(lang()) or entry.get("en") or key
    return text.format(**values) if values else text


def label(prefix, value):
    """Translate an option value such as a page key, priority or category; unknown values pass through."""
    key = f"{prefix}.{value}"
    return t(key) if key in STRINGS else str(value)


def routing_mode(value):
    entry = ROUTING_MODES.get(value)
    return entry.get(lang(), value) if entry else value


def error(message):
    """Translate an error raised by the core modules."""
    message = str(message)
    if lang() != "zh":
        return message
    if message in ERRORS_ZH:
        return ERRORS_ZH[message]
    for pattern, template in ERROR_PATTERNS_ZH:
        match = pattern.match(message)
        if match:
            return template.format(*match.groups())
    return message
