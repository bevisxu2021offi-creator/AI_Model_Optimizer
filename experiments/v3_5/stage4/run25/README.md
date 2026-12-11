# stage4/run25：目标站点公开页面实测（2026-12-09）

只打开公开页面：不登录、不输入、不上传、不发送，使用全新临时浏览器配置（不是用户自己的配置）。
脚本：`QA/v3_5_browser.py probe` / `probe-headed`。截图见 [QA/screenshots/v3_5/stage4/run25](../../../../QA/screenshots/v3_5/stage4/run25/)。

记录项：HTTP 状态、最终地址、标题、插件适配器的输入框选择器匹配到几个可见元素、页面上的文件输入框数量。

## 无头模式（[probe-headless.txt](probe-headless.txt)，Chromium 158.0.8127.108）

ChatGPT、Claude、Mistral 返回 Cloudflare 403 质询页，DeepSeek 返回 CloudFront 403。Gemini、Kimi 两次都遇到 `ERR_NETWORK_CHANGED`。只有 Qwen 和 Grok 能加载并匹配到输入框。结论：无头模式无法代表真实用户，因此改用有界面模式。

## 有界面模式（[probe-headed.txt](probe-headed.txt)）

| 站点 | 结果 |
|---|---|
| gemini.google.com、chat.qwen.ai、www.kimi.com、grok.com | 页面正常，选择器匹配 1 个可见输入框 |
| chatgpt.com | 页面正常，但选择器匹配 **0** 个：未登录页使用 `textarea#mobile-composer-prompt[name=prompt]`，不是 `#prompt-textarea` |
| chat.mistral.ai | 跳转到 `/work`，选择器匹配 **0** 个：输入框是不带 `role=textbox` 的 `div.ProseMirror[contenteditable=true]` |
| chat.deepseek.com | 202「Let's confirm you are human」人机验证，未继续 |
| claude.ai | 探测期间页面被关闭（TargetClosedError），本轮没有结果 |

ChatGPT 和 Mistral 的选择器在 [run26](../run26/README.md) 中修复。
