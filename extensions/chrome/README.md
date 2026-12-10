# AI Optimizer for Chrome · Manifest V3

## Pair with the app

**Put the folder somewhere permanent first** (for example `~/Applications/AI Optimizer/chrome`), not in Downloads or on a temporary drive. Chrome loads an unpacked extension straight from that folder; if the folder is moved or deleted, Chrome reports it as missing and you have to load it again.

The extension ID is fixed: **`hnhomgmlgdcnbehhmifcoedahhcdgbfa`**. `manifest.json` carries the extension's public key (`"key"`), so Chrome derives the same ID wherever the folder lives, and the pairing survives a reload from a new location.

1. In Chrome, open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select this `chrome` folder. Check that Chrome shows the ID above.
2. Start AI Optimizer (`python run.py start`; keep its page open).
3. Click the extension and **Connect AI Optimizer**. The extension finds the app on this computer, opens it, and the app asks **Allow this browser to connect?** Click **Allow**. The extension now says **Connected**. Nothing is copied or pasted.
4. On a chat site, type your question in the chat box, then click the extension icon. The popup reads the question at that moment and says which model to use, why in one line, and what the suggestion rests on (your ratings and public benchmarks). Nothing appears on the page itself. Off a chat site, or with an empty box, type the question in the popup. Connecting (step 3) is optional: without the app the same rules run in the extension.
5. The next time you open the popup it asks whether the last suggestion worked. Each answer keeps only the day, site, model, task type and good / not good, and later suggestions use it.
6. To record usage on chatgpt.com, claude.ai or gemini.google.com, switch the site on under **Advanced**.

The extension's language follows Chrome's (Chinese or English, from `_locales`). The app runs the local bridge on a port between 8515 and 8524 (8515 unless `ROUTER_BRIDGE_PORT` says otherwise); the extension searches that range itself, and **Advanced** can set the port by hand. When the app is closed the extension says *The app isn't running. Open it* and keeps a queue: *N records will sync when the app opens*. The pairing is kept when the app restarts. To unpair, use **Disconnect** in the extension's Advanced section or in the app's Settings. Plan, free entries and budget are edited only in the app; **Advanced** says so and shows when they last synced, and the next sync replaces the extension's copy. The popup reads the chat box only when you click the icon (Chrome's `activeTab`); it never changes the page, intercepts Enter or sends for you.

## Signing key

The private key that matches `"key"` is `keys/chrome-extension.pem` in the project root. It is only needed to pack a signed `.crx`, never to load or run the extension. It is listed in `.gitignore` and must not be committed or shipped inside this folder. Without it you can still load the folder unpacked; the ID stays the same because Chrome uses the public key in the manifest.

## Privacy

The bridge only listens on 127.0.0.1. It checks the request origin (only this extension's fixed ID) and, after pairing, the token. Before pairing it answers only *hello* and *pair request*; a token is created only after a person clicks **Allow** in the app and is handed over once. It accepts one JSON event per request with a size cap, and has no read endpoint for page scripts. Prompts, replies, cookies and browser history are never queued. Token counts are a UTF-8 byte approximation. Visible model labels do not map to exact API model IDs. Unchecking a site stops capture and removes that site's queued entries. Delete already imported usage in the app's Settings.

## Limitations

Reading the question leaves the text and send controls intact. Attached file bytes and names stay outside the recommendation request. Provider terms apply when you submit or upload on its page.

The selectors depend on each provider's page layout. See the site matrix and measured limits in the [V3.5 report](../../docs/V3_5_REPORT.md). Layout changes, long pauses while a reply streams, regenerations with identical output and ambiguous layouts can cause missed or extra observations. The extension is not published on the Chrome Web Store.

## Advanced: run the bridge by hand

Only use this if you need the bridge without the app, for example for debugging. **Do not run it while the app is open.** Both use port 8515, and whichever starts second will fail to bind.

```bash
.venv/bin/python -m src.collectors.browser_bridge EXTENSION_ID [--port 8515]
```

The command prints a pairing code that lasts for that process; in this mode one-click pairing is not available, so store it with `chrome.storage.local.set({token})` from the extension's console. If you change `--port`, set the same port in the extension's Settings. Stop it with Ctrl-C.

## 中文说明

**先把插件文件夹放到固定位置**（例如 `~/Applications/AI Optimizer/chrome`），不要放在「下载」或临时位置。插件 ID 固定为 **`hnhomgmlgdcnbehhmifcoedahhcdgbfa`**（`manifest.json` 带公钥），换位置重新加载后 ID 不变，仍然保持连接。插件界面跟随 Chrome 的语言显示中文或英文。

**更新**：运行项目里的 `Update.command` / `Update.bat`（或 `python3 run.py update`）。插件文件在原位置更新，下次打开弹窗时插件会发现版本变了并自动重新载入，连接保持。不要移除插件再重新加载：移除会清掉插件保存的连接。

1. 在 Chrome 打开 `chrome://extensions`，开启开发者模式，点「加载已解压的扩展程序」，选择这个 `chrome` 文件夹。
2. 启动 AI Optimizer（`python run.py start`，保持网页打开）。
3. 点插件里的「连接 AI Optimizer」。插件会自己找到本机的应用并打开它，网页弹出「允许这个浏览器连接吗？」，点「允许」，插件显示「已连接」。全程不需要复制粘贴。
4. 在聊天网站的输入框里写好问题，点一下插件图标：插件这时读取输入框里的问题，告诉你「建议用 X」、一句原因和依据（你的评价 + 公开评测）。页面上不会出现任何弹窗或标签。不在聊天网站、或输入框是空的，就在插件里直接写问题。不连接主程序也能用（插件里有同样的规则）；连接后会用主程序里保存的套餐和全部评价。问题只在内存和 127.0.0.1 之间传递，附件只读类型、大小和页数等元数据。
5. 下次打开插件时会问一句「上次建议用 X，好用吗？」。只记日期、网站、模型、任务类型和好 / 不好，之后的建议会参考它。
6. 想记录 chatgpt.com、claude.ai、gemini.google.com 的用量：在「高级」里打开对应网站。

连接状态只有三种说法：「已连接」「应用没有打开，点击打开」「有 N 条记录等待同步，应用打开后会自动补上」。本地桥接端口在 8515–8524 之间，插件自动查找，「高级」里可以手动改。要断开，在插件「高级」或应用「设置」里点「断开连接」。私钥 `keys/chrome-extension.pem` 只在打包 `.crx` 时需要，已写进 `.gitignore`，不能提交。隐私和局限见上面的 [Privacy](#privacy) 和 [Limitations](#limitations)。
