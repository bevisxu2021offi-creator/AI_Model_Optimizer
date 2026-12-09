# 数据来源（V3.4）

本文列出 AI Optimizer 用到的每一个外部数据来源，并逐个写明：用途、许可或条款、更新方式、署名要求、存放位置。

所有网页抓取前都会检查 `robots.txt`，不允许就不取（`src/catalog/fetch.py`），使用的 User-Agent 是 `AI-Optimizer-catalog-check/0.1`。
写"未核实"的地方，表示我们没有读到能确认这一点的原文。

快照日期：模型目录 2026-12-09，LMArena 2026-11-22，订阅套餐 2026-12-09。Artificial Analysis 的数据不随项目附带（见 3.2）。

---

## 1. 价格、上下文长度、下线日期：各厂商官方页面（唯一依据）

| 厂商 | 页面 |
|---|---|
| OpenAI | developers.openai.com/api/docs/pricing.md、deprecations.md，以及每个模型的页面 |
| Anthropic | platform.claude.com/docs/en/about-claude/pricing.md、models/overview.md、model-deprecations.md |
| Google | aistudio.google.com/docs/pricing.md、models.md、deprecations.md，以及每个模型的页面 |
| DeepSeek | api-docs.deepseek.com/quick_start/pricing.md |
| 阿里云百炼 | alibabacloud.com/help/en/model-studio/model-pricing.md、models.md |
| Moonshot（Kimi） | platform.kimi.ai/docs/pricing/chat、models.md |
| 智谱（Z.AI） | docs.z.ai/guides/overview/pricing.md，以及每个模型的页面 |
| MiniMax | platform.minimax.io（国际）与 platform.minimaxi.com（国内）定价页、models-intro.md |
| xAI | docs.grok.com/developers/models.md，以及每个模型的页面 |
| Mistral | docs.mistral.ai/inference/pricing、mistral.ai/pricing |

完整清单在 `data/catalog/sources.json`。

- **用途**：模型目录里的价格（含按输入长度分档、优惠价及其生效日期）、上下文长度、最大输出长度、下线日期。
- **规则**：
  - 每条记录都存 `source_url` 和 `checked_on`。
  - 解析不出来的标为"待人工核对"，不进入推荐。目前有 2 条：Mistral Large 4（两个官方页面价格不一致）和 Mistral Medium 3.5（文档价格表里没有）。
  - 官方页面上找不到的模型不收录。
- **许可**：各厂商公开文档。我们只摘取事实（价格、日期、长度），页面原文的快照留作核对依据。
- **更新**：
  - 默认每周检查一次，可在「设置 → 模型与价格」关掉或点"立即检查"；也可以运行 `python run.py catalog update`。
  - 检查结果先进入"待应用"，附差异报告（新增、涨价降价、下线、和聚合来源的冲突）。用户点"应用"后才生效，可以回滚。
- **存放**：
  - 页面快照：`data/catalog/snapshots/<日期>/`（含每页的 SHA-256）。
  - 随附目录：`data/catalog/versions/<日期>/catalog.json`。

## 2. 发现新模型、对照价格：聚合列表（不作为价格依据）

| 来源 | 地址 | 许可 / 条款 |
|---|---|---|
| OpenRouter | `GET https://openrouter.ai/api/v1/models` | 公开接口；数据许可未核实 |
| LiteLLM | GitHub BerriAI/litellm 仓库的 `model_prices_and_context_window.json` | GitHub 显示为 NOASSERTION（仓库主体为 MIT，另含企业版目录）；这个文件的具体许可未核实 |

- **用途**：
  - 发现"官方目录里可能出现了新模型"（OpenRouter 上 120 天内的新模型）。
  - 价格交叉核对，容差 2%。
  - 和官方页面不一致时，以官方为准，并在差异报告里列出。
- **规则**：这两份数据不写进目录，也不随仓库发布。只在本机比对，结果只出现在差异报告里。
- **更新**：和官方页面一起检查。

## 3. 效果先验：公开评测

### 3.1 LMArena 排行榜数据集

- **地址**：https://huggingface.co/datasets/lmarena-ai/leaderboard-dataset（`text/latest`，以及 RouterBench 验证用的 `text/full`）
- **许可**：**CC-BY-4.0**，可以再分发，但必须署名。
- **署名**：每个页面底部都写着"效果评估数据来源：LMArena（lmarena.ai，CC-BY-4.0）"。推荐卡片和"为什么这样推荐"里也会写明用了哪项评分、哪天的数据。
- **用途**：
  - 用总评分、编程类、数学类、中文提问评分等项，在当前目录里排名次，再换算到 RouterBench 的得分范围，作为初始效果估计。
  - 方法见 `src/benchmarks/prior.py`；任务类型和评测项的对应关系见 `shared/category_benchmarks.json`。
- **存放**：`data/benchmarks/lmarena/2026-11-22.json`；RouterBench 验证用的 `data/benchmarks/lmarena_routerbench_2026-10-15.json`。
- **更新**：在「设置 → 模型与价格 → 效果评估数据」里点"刷新"，下载最新一期。

### 3.2 Artificial Analysis 免费数据接口

- **地址**：`GET https://artificialanalysis.ai/api/v2/language/models/free`。需要注册拿 API key，每天限 100 次请求。
- **条款**：
  - 接口文档原文："Attribution is required for all use of our free API."（免费接口的一切使用都必须署名）。
  - 接口的使用还受其 Terms of Use 和 Data Platform Terms 约束。
  - 网站条款禁止抓取网页，所以数据只从接口取。
- **署名**：本机有 Artificial Analysis 数据时，页面底部写"Artificial Analysis（artificialanalysis.ai）"，卡片上写明"Artificial Analysis 综合指数（日期）"；没有时页面只署名 LMArena。
- **用途**：免费档只有综合指数（Intelligence Index v5）和 6 个能力分项，没有编程或数学的单项分。它作为 LMArena 之外的第二个来源。
- **key**：
  - 只存在系统钥匙串里（服务名 `ai-optimizer-artificial-analysis`），不写进数据库、日志或仓库。
  - 测试 `test_no_key_is_committed_anywhere` 会检查这一点。
- **不随项目附带。**
  - Data Platform Terms 是否允许把接口数据随仓库再发布，我们没有核实。所以 2026-12-09 的快照已从仓库删除（合并 main 之前），`.gitignore` 排除了 `data/benchmarks/artificial_analysis/`。
  - 用户在设置里填自己的 key 后点"更新评测数据"，数据存进本机的用户数据文件夹（`<用户数据目录>/benchmarks/artificial_analysis/`），只在这台电脑上使用。
  - 没有这份数据时，效果估计只用 LMArena；只有 Artificial Analysis 收录的模型（例如 Qwen4 Max）回到按价格档次估计。
  - 阶段 3–4 的实验（run 1–6、holdout、holdout_run5/6）用过这份快照，结果文件保留不改；run 7 和 holdout_run7 是删除后只用 LMArena 的重跑，见 `experiments/v3_4/prior_compare.md`。
- **更新**：保存 key 之后，在设置里点"更新评测数据"。

### 3.3 RouterBench

- **地址**：Hugging Face 数据集 withmartian/routerbench（`routerbench_0shot.pkl`）
- **许可**：
  - 代码仓库 GitHub withmartian/routerbench 为 MIT。
  - Hugging Face 数据集页面没有标注许可，数据本身的许可未核实。
- **用途**：
  - v3.3 的价格先验和得分范围。
  - V3.4 用它的 11 个模型、5 类任务，把评测名次换算成效果分，并做留出验证。
- **存放**：
  - 原始数据 `data/raw/routerbench_0shot.pkl`，下载到本机，不入库。
  - 汇总后的 `data/processed/training_category_statistics.csv` 入库。

## 4. "我能用的模型"：各家订阅套餐页（2026-12-09）

| 套餐 | 页面 | 方式 |
|---|---|---|
| ChatGPT 免费版 / Go / Plus / Pro | https://chatgpt.com/pricing | 直接读取 |
| Claude 免费版 / Pro / Max / Ultra | https://claude.com/pricing | 直接读取 |
| Google AI 免费版 / Plus / Pro / Ultra | https://gemini.google/us/subscriptions/（美国页面） | 直接读取 |
| Kimi Plus / Pro / Max / Ultra | https://www.kimi.com/membership/pricing | 浏览器渲染后读取 |
| 千问（通义）App | https://www.qianwen.com/（tongyi.aliyun.com 会跳到这里） | 浏览器渲染后读取 |

- **用途**：确定每个订阅包含目录里的哪些模型。
- **规则**：
  - 订阅只解锁官方页面点名的模型。每条对应都附页面原文，测试会核对原文确实在快照里。
  - Claude 页面只写系列名（Opus / Sonnet / Haiku），对应到同一页面 API 价格表里该系列的最新型号，标为 `family`。
  - 页面没写明模型的套餐（Gemini 免费版、Kimi Plus、千问 App）不解锁任何模型，设置里会说明原因。
- **许可**：厂商公开页面，只摘取事实。
- **存放**：
  - 对应表：`data/catalog/subscriptions.json`。
  - 页面快照：`data/catalog/snapshots/subscriptions-2026-12-09/`（含 SHA-256）。
- **更新**：目前手动更新，没有接入每周检查。这是已知局限。

## 5. 本机多语言匹配模型

- **模型**：Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q
  - 这是 sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2 的 ONNX 量化版。
  - 版本固定在 `faf4aa4225822f3bc6376869cb1164e8e3feedd0`，5 个文件都按 SHA-256 固定。
- **许可**：**Apache-2.0**，允许再分发，但要附许可声明。安装目录和离线包里都有 `NOTICE.txt`（来源与版本）和 `LICENSE.txt`（Apache-2.0 全文，`data/licenses/Apache-2.0.txt`）。
- **下载来源**：
  - Hugging Face，或 `HF_ENDPOINT` 指定的镜像。
  - ModelScope：同名仓库，2026-12-09 核对过，每个文件的 SHA-256 都和 Hugging Face 一致。
  - hf-mirror.com：社区镜像。
  - 任何来源的文件，SHA-256 对不上就不用。
- **离线包**：
  - `python run.py embeddings pack` 生成 `embedding-model.zip`，约 250 MB。
  - 作为发布页附件发布：https://github.com/bevisxu2021offi-creator/AI_Model_Optimizer/releases/tag/v3.4.0；不进仓库（`.gitignore` 已排除）。
- **用途**：提问在本机转成向量，判断它和公开测试题、和你过去的提问像不像。提问原文不离开本机。

## 6. 不使用的来源

- 不抓取禁止自动访问的网站。Artificial Analysis 的网页只走接口。
- 不读取桌面 App 的本地存储，不"读屏"。
- 第三方评测数据展示时一定署名；没有署名条件的数据不展示。
