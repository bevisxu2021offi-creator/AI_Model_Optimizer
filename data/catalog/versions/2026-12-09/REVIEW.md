# 目录 2026-12-09：核实结果

快照：`data/catalog/snapshots/2026-12-09/`（53 个官方页面，抓取时间 2026-12-09 04:35 UTC，抓取前逐站检查 robots.txt，全部允许）。
目录：`catalog.json` 共 53 个模型，51 个已核实，2 个待人工核对（不进入"当前"目录）。

## 待人工核对

| 模型 | 原因 |
|---|---|
| Mistral Large 4 | 两个官方页面价格不一致：docs.mistral.ai/inference/pricing 写 $0.7 / $2.1，mistral.ai/pricing 写 "Mistral Large costs $0.5 / $1.5" |
| Mistral Medium 3.5 | 模型列表里有，但定价页没有它的价格 |

## 与提示词候选名单的差异（以官方页面为准）

| 厂商 | 提示词里的候选 | 官方页面实际情况 |
|---|---|---|
| Google | Gemini 4 Argon（"优惠价已到期"） | Argon 已弃用，2026-12-15 起请求自动转到 Gemini 4 Carbon；定价页上没有 Argon 优惠价的记录，只记了现价 $4 / $20 |
| Google | Gemini 3.1 Pro | 只有 `gemini-3.1-pro-preview`（预览版），按 20 万 token 分档 |
| Google | — | 另有 Gemini 4 Carbon / Neon / Hydrogen、3.6 Flash、3.5 Flash-Lite，已收录 |
| DeepSeek | deepseek-v4-flash | 已停用，名字仍可用但由 `deepseek-flash`（V4.1-Flash-1017）响应，记为别名 |
| 阿里通义 | 按输入长度分档 | 三个模型在国际版各只有一档（Qwen 3.7 Plus 上限 256K）；页面上的"限时 8 折"没有结束日期，按原价记录 |
| 阿里通义 | — | 另有 Qwen4 Max，已收录 |
| 智谱 | GLM-5.2 | 已收录；另有更新的 GLM-5.3、GLM-5.4，也已收录 |
| MiniMax | MiniMax-M3.1 系列 | 定价页只有 MiniMax-M4 和 MiniMax-M3.1-Flash，两者都收录，美元和人民币分开记录 |
| Mistral | Large / Medium / Small | 只有 Small 4（和 Magistral Medium）能核实 |

## 留空（页面没写，不猜）

- 阿里通义三个模型、Mistral 两个模型：上下文长度。
- 多数模型：是否开放权重、地区（只有阿里、MiniMax 从页面得到中国大陆可用性）。
- 所有模型：订阅可用性（`consumer_access`，阶段 4 做）、评测分数（`benchmarks`，阶段 3 做）。
- Mistral：API 模型名（定价页不写）。
