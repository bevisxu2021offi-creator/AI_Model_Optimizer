# stage4/run26：站点适配器选择器修复（2026-12-09）

起因：[run25](../run25/README.md) 的有界面实测中，ChatGPT 和 Mistral 的输入框选择器在真实页面上匹配不到元素。

1. 先写测试：`tests/test_v35_sites.py` 使用 run25 实际看到的标签结构（ChatGPT 的 `textarea#mobile-composer-prompt[name=prompt]`、Mistral 的 `div.ProseMirror[contenteditable=true]`、Claude 的 ProseMirror + `role=textbox`），由 Node 加载 `draft_sites.js` 后逐站检查。修复前失败：[selectors-before.txt](selectors-before.txt)（`chatgpt.com`，`0 == 1`）。
2. 修改 `extensions/chrome/draft_sites.js`：
   - chatgpt.com 输入框：`#prompt-textarea, textarea[name="prompt"]`
   - chat.mistral.ai 输入框：增加 `div.ProseMirror[contenteditable="true"]`
3. 修复后通过：[selectors-after.txt](selectors-after.txt)。插件版本升至 0.6.12。
4. 有界面实测复跑，同样只读：[probe-headed.txt](probe-headed.txt)，截图见 [QA/screenshots/v3_5/stage4/run26](../../../../QA/screenshots/v3_5/stage4/run26/)。这次 Playwright 自带的 Chromium 为 159.0.8154.6（run25 为 158）。

| 站点 | run25 | run26 |
|---|---|---|
| chatgpt.com | 0 | **1** |
| chat.mistral.ai（/work） | 0 | **1** |
| gemini、qwen、kimi、grok | 1 | 1 |
| claude.ai | 页面关闭 | 跳转到 `/login`，未登录时没有输入框，属正常 |
| chat.deepseek.com | 人机验证 | 人机验证 |

尚未验证：登录后的 ChatGPT、Claude、DeepSeek 页面，以及这些页面的附件卡片标签结构。验证需要用户本人登录或另行授权，本轮没有进行。全量测试见 [stage5/run20](../../stage5/run20/pytest.txt)：526 项通过。
