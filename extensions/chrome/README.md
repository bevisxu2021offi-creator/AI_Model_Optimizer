# AI Optimizer for Chrome · Manifest V3

## Pair with the app

**Put the folder somewhere permanent first** (for example `~/Applications/AI Optimizer/chrome`), not in Downloads or on a temporary drive. Chrome loads an unpacked extension straight from that folder; if the folder is moved or deleted, Chrome reports it as missing and you have to load it again.

The extension ID is fixed: **`hnhomgmlgdcnbehhmifcoedahhcdgbfa`**. `manifest.json` carries the extension's public key (`"key"`), so Chrome derives the same ID wherever the folder lives, and the pairing survives a reload from a new location.

1. In Chrome, open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select this `chrome` folder. Check that Chrome shows the ID above.
2. Start AI Optimizer (`python run.py start`; keep its page open).
3. Click the extension and **Connect AI Optimizer**. The extension finds the app on this computer, opens it, and the app asks **Allow this browser to connect?** Click **Allow**. The extension now says **Connected**. Nothing is copied or pasted.
4. Click the extension icon: it opens in Chrome's side panel (Chrome 114 or newer) and stays open as you switch tabs. On chatgpt.com, claude.ai or gemini.google.com the panel asks once per site for permission to read the chat box (**Allow reading this site's chat box**). After that, as you type (once you pause), attach a file or send, the panel's first line says whether the model selected on the page fits: *X, the model you have open, fits* (quiet), or *Switch to Y* (prominent) with how to switch. Below it are one line of reasons and what the suggestion rests on (your ratings and public benchmarks). After you send, the suggestion stays, marked *The question you just sent*, until you start the next one. Nothing appears on the page itself. Off a chat site, type the question in the panel. Connecting (step 3) is optional: without the app the same rules run in the extension, and when the app answers its result replaces the extension's.
5. Once you have sent a question, the panel asks, while you write the next one or the next time you open it, whether the last suggestion worked. Each answer keeps only the day, site, model, task type and good / not good, and later suggestions use it.
6. To record usage on chatgpt.com, claude.ai or gemini.google.com, switch the site on under **Advanced**.

The extension's language follows Chrome's (Chinese or English, from `_locales`). The app runs the local bridge on a port between 8515 and 8524 (8515 unless `ROUTER_BRIDGE_PORT` says otherwise); the extension searches that range itself, and **Advanced** can set the port by hand. When the app is closed the extension says *The app isn't running. Open it* and keeps a queue: *N records will sync when the app opens*. The pairing is kept when the app restarts. To unpair, use **Disconnect** in the extension's Advanced section or in the app's Settings. Plan, free entries and budget are edited only in the app; **Advanced** says so and shows when they last synced, and the next sync replaces the extension's copy. The side panel reads the chat box only while it is open and only on sites you allowed; closing it stops reading. It never changes the page, intercepts Enter or sends for you.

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

**更新**：运行项目里的 `Update.command` / `Update.bat`（或 `python3 run.py update`）。插件文件在原位置更新，下次打开侧边栏时插件会发现版本变了并自动重新载入，连接保持。不要移除插件再重新加载：移除会清掉插件保存的连接。

1. 在 Chrome 打开 `chrome://extensions`，开启开发者模式，点「加载已解压的扩展程序」，选择这个 `chrome` 文件夹。
2. 启动 AI Optimizer（`python run.py start`，保持网页打开）。
3. 点插件里的「连接 AI Optimizer」。插件会自己找到本机的应用并打开它，网页弹出「允许这个浏览器连接吗？」，点「允许」，插件显示「已连接」。全程不需要复制粘贴。
4. 点插件图标，插件在 Chrome 右侧的侧边栏打开（需要 Chrome 114 或更新版本），换标签页也一直开着。第一次在 chatgpt.com、claude.ai、gemini.google.com 使用时，侧边栏会请你授权读取这个网站的输入框（「允许读取这个网站的聊天框」），每个网站只需一次。之后你打字停下、上传附件或发送时，侧边栏第一行直接回答当前页面选的模型合不合适：合适就安静地写「当前的 X 就合适」；不合适就醒目地写「建议换成 Y」，并写怎么换。下面是一句原因和依据（你的评价 + 公开评测）。发送后建议保留，标着「刚才发送的问题」，直到你开始写下一个问题。页面上不会出现任何弹窗或标签。不在聊天网站时，就在侧边栏里直接写问题。不连接主程序也能用（插件里有同样的规则）；连接后主程序的结果会替换插件的判断，用主程序里保存的套餐和全部评价。侧边栏关掉就不再读取，未授权的网站不读取。问题只在内存和 127.0.0.1 之间传递，附件只读类型、大小和页数等元数据。
5. 发送过问题后，在你写下一个问题时或下次打开侧边栏时，会问一句「上次建议用 X，好用吗？」。只记日期、网站、模型、任务类型和好 / 不好，之后的建议会参考它。
6. 想记录 chatgpt.com、claude.ai、gemini.google.com 的用量：在「高级」里打开对应网站。

连接状态只有三种说法：「已连接」「应用没有打开，点击打开」「有 N 条记录等待同步，应用打开后会自动补上」。本地桥接端口在 8515–8524 之间，插件自动查找，「高级」里可以手动改。要断开，在插件「高级」或应用「设置」里点「断开连接」。私钥 `keys/chrome-extension.pem` 只在打包 `.crx` 时需要，已写进 `.gitignore`，不能提交。隐私和局限见上面的 [Privacy](#privacy) 和 [Limitations](#limitations)。
