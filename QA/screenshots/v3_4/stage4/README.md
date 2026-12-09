# V3.4 阶段 4 前后对比截图

`before/` 是 `v3.3.0` tag 的代码，`after/` 是当前代码。两者用同一个脚本 `QA/v3_4_stage4.py` 在系统 Chrome 里截取，每次都用全新的数据目录。`facts.json` 记录了页面上的原文。

| 问题 | 文件 | 看什么 |
|---|---|---|
| P1 | `p1-models.png` | 模型数量：8 个 → 47 个可推荐（51 个收录） |
| P2 | `p2-p7-card-and-alternatives.png` | 把握"低 / 按价格估" → "中 / 依据 LMArena 编程类评分（2026-11-22）" |
| P3 | `p3-zh-writing.png`、`../p3_cheap_strong.json` | 便宜的强模型在估计里的排名（例：Gemini 3.6 Flash 从第 34 名升到第 12 名；DeepSeek V4 Pro 几乎没变） |
| P6 | `p6-card.png`、`p6-why.png`、`after/p6-installed-offline.png` | 断网、没装模型时：卡片上不再有长段技术说明；"为什么"里写明原因并有一键安装；用离线包安装后可以正常匹配 |
| P7 | `p2-p7-card-and-alternatives.png` | 备选卡："效果 暂无对比 · 花费 −88%" → 两行："效果：相近"、"花费：2.0 倍" |
| P10 | `p10-settings-plan.png`、`after/p10-claude-pro-*.png` | 设置里有"我能用的模型"；只勾选 Claude Pro 后，推荐和备选都是 Claude Opus / Sonnet / Haiku 5.5 |
| 脚本 A | `script-a1-deadlock.png`、`script-a2-proof.png`、`script-a3-polite.png` | 死锁 → Gemini 4 Carbon（强档）；一致连续 → Gemini 4 Carbon（强档）；改礼貌 → Claude Haiku 5.5（轻档） |

P4、P5、P8、P9 的对比在阶段 0 已经截过，见 `../before/` 和 `../after/`。
