# P5 ①：只数 token、不生成回答的接口（2026-12-09 核对官方文档）

目的：在不花钱、或者花很少钱的前提下，校准附件（尤其是图片和 PDF）那一侧的 token 估计。本次只核对文档，没有调用任何接口：没有 API key，也没有获得调用授权。

| 厂商 | 有没有计数接口 | 收不收费 | 图片 / PDF | 来源 |
|---|---|---|---|---|
| Anthropic | 有：`POST /v1/messages/count_tokens` | 免费，按使用档位限制每分钟请求数（与生成请求的限额分开计算） | 都支持，但只接受 base64，不支持 `url` 或 `file` 来源。返回值官方称为估计值 | https://platform.claude.com/docs/en/build-with-claude/token-counting |
| Google Gemini | 有：`POST /v1beta/models/{model}:countTokens`，只数输入 | 读到的页面没有写明 | 图片、音频、视频都会计数；PDF 没有明确写 | https://aistudio.google.com/docs/tokens 、https://aistudio.google.com/api-reference/tokens |
| OpenAI | 读到的 Responses 参考部分里没有找到；页面太长，没读完 | — | — | https://developers.openai.com/api/reference/resources/responses |
| xAI | 没有，只有每次回答里附带的用量 | — | — | https://docs.grok.com/docs/api-reference |
| DeepSeek | 没有接口，只提供可下载的本地分词器（zip），并说明以接口返回的用量为准 | — | 图片按估计计算 | https://api-docs.deepseek.com/quick_start/token_usage/ |

## 下一步

1. 拿到授权的测试账号后，用 Anthropic 的计数接口对 `tests/fixtures` 里的样例图片和 PDF 计数。该接口免费，但需要 API key。把结果和 `src/tokens.py` 的估计放在一起比较，写进验收记录。见求助清单 H13。
2. Gemini 的计数接口要先确认是否收费，再决定用不用。
3. OpenAI、xAI、DeepSeek 只能靠第 ② 步（每家花 1–2 美元实测）或第 ③ 步（用户本人账单）。第 ② 步要先征得你同意。
