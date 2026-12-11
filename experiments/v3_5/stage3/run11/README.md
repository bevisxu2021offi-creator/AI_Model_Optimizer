# stage3/run11：分档修复后的断网复测

条件与 run10 相同（`sandbox-exec` 断网，真实 Chrome 158，用户已订阅 Claude Pro、勾选 ChatGPT 免费版）。结果：报错截图 → Claude Pro · Sonnet（普通档）；40 页扫描件 → Opus（难档，需要视觉 PDF 能力）；3 页文字 PDF 总结 → Sonnet（普通档门槛 0.55，Haiku 的先验 0.44 未达标）。卡片上注明了较轻档的依据。截图在 `QA/screenshots/v3_5/stage3/run11/`。

本机解析层在 macOS 上关闭，断网下的解析层验收留待 Linux（RLIMIT_AS 可用）实机。
