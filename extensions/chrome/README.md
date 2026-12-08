# AI Optimizer for Chrome · Manifest V3

## Pair with the app

**Put the folder somewhere permanent first** (for example `~/Applications/AI Optimizer/chrome`), not in Downloads or on a temporary drive. Chrome loads an unpacked extension straight from that folder; if the folder is moved or deleted, Chrome reports it as missing and you have to load it again.

The extension ID is fixed: **`hnhomgmlgdcnbehhmifcoedahhcdgbfa`**. `manifest.json` carries the extension's public key (`"key"`), so Chrome derives the same ID wherever the folder lives, and the pairing survives a reload from a new location.

1. In Chrome, open `chrome://extensions`, turn on **Developer mode**, click **Load unpacked** and select this `chrome` folder.
2. Check that the ID Chrome shows is `hnhomgmlgdcnbehhmifcoedahhcdgbfa` (the extension's **Settings** shows it too).
3. Start AI Optimizer and go to **Settings → Connect tools**. The Extension ID is already filled in; click **Create pairing code**.
4. Copy the pairing code that the app shows, paste it into the extension's **Settings** and click **Save pairing**.
5. Optionally allow individual sites (chatgpt.com, claude.ai, gemini.google.com) in the extension, then reload any open chat tabs.

The app runs the local bridge on port 8515 itself, so you do not need a second terminal. If you started the app on another port (`ROUTER_PORT`), set **App port** in the extension's Settings so the *Open AI Optimizer* link points to it. If the app shows *Browser bridge port 8515 is already in use*, another copy of the app or a hand-started bridge is holding the port. Close it and reload the app. The pairing is kept when the app restarts. To unpair, click **Disconnect Chrome** in the app. When the app is closed the extension shows *App not running* and keeps a queue. Click **Retry sync** after you start the app again. Keep the pairing code private.

## Signing key

The private key that matches `"key"` is `keys/chrome-extension.pem` in the project root. It is only needed to pack a signed `.crx`, never to load or run the extension. It is listed in `.gitignore` and must not be committed or shipped inside this folder. Without it you can still load the folder unpacked; the ID stays the same because Chrome uses the public key in the manifest.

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

**先把插件文件夹放到固定位置**（例如 `~/Applications/AI Optimizer/chrome`），不要放在「下载」文件夹或临时位置。Chrome 直接从这个文件夹加载插件，文件夹被移动或删除后，Chrome 会提示找不到插件，需要重新加载。

插件 ID 是固定的：**`hnhomgmlgdcnbehhmifcoedahhcdgbfa`**。`manifest.json` 里带有插件的公钥（`"key"`），所以无论文件夹放在哪里，Chrome 算出的 ID 都一样，换位置重新加载后配对也不会失效。

1. 在 Chrome 打开 `chrome://extensions`，开启开发者模式，点 **Load unpacked**，选择这个 `chrome` 文件夹。
2. 确认 Chrome 显示的 ID 是 `hnhomgmlgdcnbehhmifcoedahhcdgbfa`（插件的 **Settings** 里也会显示）。
3. 启动 AI Optimizer，进入「设置 → 连接工具 → Chrome 插件」。插件 ID 已经填好，直接点「生成配对码」。
4. 把应用显示的配对码粘贴到插件 **Settings**，点 **Save pairing**。本地桥接随应用一起启动（端口 8515），不需要再开一个终端；应用重启后配对仍然有效。应用不在 8512 端口时，在插件 Settings 里把 **App port** 改成实际端口。
5. 在插件的 **Recommend** 里输入任务，或在 **Usage** 查看今天的本地记录。
6. 需要采集网页用量时，在插件 **Settings** 里单独勾选站点（chatgpt.com、claude.ai、gemini.google.com），然后刷新已打开的聊天页。取消勾选会停止采集，并清除该站点待同步的记录。

应用关闭时插件显示 *App not running* 并保留队列，启动应用后点 **Retry sync**。要解除配对，在应用里点「断开 Chrome」。配对码请勿泄露，只有配对过的插件能请求本地推荐和汇总。站点采集默认关闭，插件尚未在 Chrome Web Store 发布。与公钥对应的私钥在项目根目录的 `keys/chrome-extension.pem`，只在打包签名的 `.crx` 时用到，加载和使用插件都不需要；它已写进 `.gitignore`，不能提交，也不要放进这个文件夹。隐私和局限说明见上面的 [Privacy](#privacy) 和 [Limitations](#limitations)。
