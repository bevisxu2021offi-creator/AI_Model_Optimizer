# AI Optimizer for Chrome · Manifest V3

## Pair with the app (V3.1)

1. In Chrome, open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select this `extensions/chrome` folder.
2. Open the extension's **Settings** and copy its **Extension ID**.
3. Start AI Optimizer and go to **Settings → Connect Browser**. Paste the Extension ID and click **Create pairing code**.
4. Copy the pairing code that the app shows, paste it into the extension's **Settings** and click **Save pairing**.
5. Optionally allow individual sites (chatgpt.com, claude.ai, gemini.google.com) in the extension, then reload any open chat tabs.

The app runs the local bridge on port 8515 itself, so you do not need a second terminal. If you started the app on another port (`ROUTER_PORT`), set **App port** in the extension's Settings so the *Open AI Optimizer* link points to it. If the app shows *Browser bridge port 8515 is already in use*, another copy of the app or a hand-started bridge is holding the port. Close it and reload the app. The pairing is kept when the app restarts. To unpair, click **Disconnect Chrome** in the app. When the app is closed the extension shows *App not running* and keeps a queue. Click **Retry sync** after you start the app again. Keep the pairing code private.

## Privacy

The bridge only listens on 127.0.0.1. It checks the request origin and the pairing code, accepts one JSON event per request with a size cap, and has no read endpoint for page scripts. Prompts, replies, cookies and browser history are never queued. Token counts are a UTF-8 byte approximation. Visible model labels do not map to exact API model IDs. Unchecking a site stops capture and removes that site's queued entries. Delete already imported usage in the app's Settings.

## Limitations

The selectors depend on each provider's page layout and are tested with fixtures. Layout changes, long pauses while a reply streams, regenerations with identical output and ambiguous layouts can cause missed or extra observations. The extension is not published on the Chrome Web Store.

## Advanced: run the bridge by hand

Only use this if you need the bridge without the app, for example for debugging. **Do not run it while the app is open.** Both use port 8515, and whichever starts second will fail to bind.

```bash
.venv/bin/python -m src.collectors.browser_bridge EXTENSION_ID [--port 8515]
```

The command prints a pairing code that lasts for that process. Paste it into the extension. If you change `--port`, set the same port in the extension's Settings. Stop it with Ctrl-C.

## 中文说明

（原 `docs/CHROME_EXTENSION_GUIDE.md`，已合并到这里。插件界面是英文，下面的粗体英文是插件里的按钮名。）

1. 在 Chrome 打开 `chrome://extensions`，开启开发者模式，点 **Load unpacked**，选择项目里的 `extensions/chrome` 文件夹。
2. 打开插件的 **Settings**，复制 **Extension ID**。
3. 启动 AI Optimizer，进入「设置 → 连接工具 → Chrome 插件」，把插件 ID 粘贴到「插件 ID（Extension ID）」，点「生成配对码」。
4. 把应用显示的配对码粘贴到插件 **Settings**，点 **Save pairing**。本地桥接随应用一起启动（端口 8515），不需要再开一个终端；应用重启后配对仍然有效。应用不在 8512 端口时，在插件 Settings 里把 **App port** 改成实际端口。
5. 在插件的 **Recommend** 里输入任务，或在 **Usage** 查看今天的本地记录。
6. 需要采集网页用量时，在插件 **Settings** 里单独勾选站点（chatgpt.com、claude.ai、gemini.google.com），然后刷新已打开的聊天页。取消勾选会停止采集，并清除该站点待同步的记录。

应用关闭时插件显示 *App not running* 并保留队列，启动应用后点 **Retry sync**。要解除配对，在应用里点「断开 Chrome」。配对码请勿泄露，只有配对过的插件能请求本地推荐和汇总。站点采集默认关闭，插件尚未在 Chrome Web Store 发布。隐私和局限说明见上面的 [Privacy](#privacy) 和 [Limitations](#limitations)。
