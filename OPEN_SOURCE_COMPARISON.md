# Optimizer 开源复用研究

日期 2026-12-22。GitHub API 元数据实测见 experiments/finder/repository_metadata.json。正式采用前以所锁定版本的许可证正文及发布说明为准。只有 Semantic Router 做了离线安装、分类对比，其余为官方文档/元数据筛选。

| 项目 | 版本与维护 | 许可 | 接入、工作量和建议 |
|---|---|---|---|
| [LiteLLM](https://github.com/BerriAI/litellm) | v1.114.2，12-22 push | 官方称网关和 SDK MIT，企业版另约 | A SDK 或 B proxy；Python，独立部署可行，API 费用/预算增强；供应商密钥、运行及监控成本。原站订阅不适用，暂待实测。 |
| [RouteLLM](https://github.com/lm-sys/RouteLLM) | 无 latest release，2024-08-10 push | Apache-2.0 | A/B；强弱二模型路由，模型对需校准，真实调用付费；维护停滞，DEFER。 |
| [Semantic Router](https://github.com/aurelio-labs/semantic-router) | v1.4.0，12-08 push | MIT | A Python SDK，3.12 安装成功，3.14 安装失败；本地分类可行，实测较原规则低，保留现有规则。 |
| [promptfoo](https://github.com/promptfoo/promptfoo) | 0.128.0，12-22 push | MIT | C CLI，TypeScript，可独立 CI；评测外部模型需账号或本地模型，集成小至中等。增强离线评测与 prompt 回归，待验证。 |
| [DSPy](https://github.com/stanfordnlp/dspy) | 3.5.1，12-21 push | MIT | A Python SDK；基于数据和指标迭代优化 prompt，多次模型调用和成本；低规模阶段暂缓。 |
| [Docling](https://github.com/docling-project/docling) | v2.159.1，12-22 push | MIT | A Python 或 C CLI；复杂文档结构、OCR、表格提取，模型/算力和依赖开销；可独立运行，增强附件解析，待样本文档实测。 |
| [Mem0](https://github.com/mem0ai/mem0) | ts-v3.3.1，12-16 push（Python 版本另核） | Apache-2.0 | A SDK/B 服务；记忆层需要模型、存储和数据删除策略，跨产品导入权限另验证；组合导出适配器，待实测。 |
| [Open WebUI](https://github.com/open-webui/open-webui) | v0.14.3，12-21 push | 特殊品牌条款 | B 独立服务，前端及服务运维、可能需要商业品牌许可；原产品重点是原站推荐，暂缓复用 UI。 |
| [tiktoken](https://github.com/openai/tiktoken) | 0.14.0，11-08 push | MIT | A Python tokenizer；对支持模型提高精确度，但不同模型编码器、附件和思考 token 不同；保持跨端估计及供应商实测优先，增强可选。 |
| [TGI](https://github.com/huggingface/text-generation-inference) | v3.3.7，已归档 | Apache-2.0 | B 模型推理服务，依赖 GPU/本地模型，产品定位收益低，DEFER。 |

官方依据：
- LiteLLM [费用跟踪](https://github.com/BerriAI/litellm-docs/blob/main/docs/proxy/cost_tracking.md)，[开源与企业版](https://www.litellm.ai/about)。
- Semantic Router [快速开始及版本](https://github.com/aurelio-labs/semantic-router)。
- DSPy [优化器](https://github.com/stanfordnlp/dspy/blob/main/docs/docs/learn/optimization/optimizers.md)。
- Open WebUI [许可](https://github.com/open-webui/docs/blob/main/docs/license.mdx)。

## 同任务离线实验

Python 3.14 venv 安装 semantic-router>=1,<2 无匹配版本。Python 3.12 独立 venv 成功安装 1.4.0（同时安装多个 API SDK；调用全部未开启）。使用已有 category_cases.csv 建 5 类索引，category_blind.csv 50 条测试（中英）。自定义轻量字符 bigram 本地编码器，没有下载模型。实验可运行 `PYTHONPATH=. python experiments/finder/compare_router.py`，结果见 experiments/finder/router_results.json。

| 方案 | 正确数 | 50 條推理耗时 |
|---|---:|---:|
| 原规则层 | 35/50 | 0.0019 s |
| Semantic Router + 字符编码 | 20/50 | 0.0151 s |
| 原规则明确命中 + Semantic Router 回退 | 36/50 | 0.0081 s |

索引初始化 4.83 ms。全部零付费 API 调用、零 LLM token。结果只验证此编码器与规则层，未包含现有完整 ML 回退或官方语义模型，不能推断全部场景质量。额外依赖和有限收益支持暂保留现有分类器；后续仅在 multilingual embedding 兼容实验通过后考虑增强。未修改 Optimizer 核心。
