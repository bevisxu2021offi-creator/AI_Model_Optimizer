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
