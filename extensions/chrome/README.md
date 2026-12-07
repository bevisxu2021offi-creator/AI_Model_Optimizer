# AI Optimizer Usage · Manifest V3

1. In Chrome, open chrome://extensions, enable Developer mode, choose **Load unpacked**, and select this folder.
2. Copy the extension's ID. From the project root run `.venv/bin/python -m src.collectors.browser_bridge EXTENSION_ID`. The bridge starts on port 8515 and prints a one-time-per-process pairing secret.
3. Open the extension, paste the secret, save the pairing, and enable specific sites. Reload an enabled chat tab so the content script attaches.
4. Keep the bridge open while collecting. The queue retries when the loopback service is available. Stop the bridge with Ctrl-C. Uncheck a site to stop capture and remove that site's queued entries. Delete already imported usage under the app's Settings.

The approved hosts are chatgpt.com, claude.ai and gemini.google.com. The local bridge checks origin and pairing. It accepts one JSON event per request, with a size cap, and has no read endpoint. Page scripts cannot access the app's SQLite database. Browser token counts use a UTF-8 bytes approximation. Visible model labels do not resolve to exact API model IDs. No prompts, replies, cookies or browser history enter the queue. Stable local hashes are used to avoid duplicate observations.

Selectors are prospective, DOM-specific, and tested with fixtures. Provider UI changes, long pauses during streaming, regenerations with identical visible output and ambiguous message layout can lead to missed or extra observations. The package was loaded in Chromium and paired end-to-end with a routed synthetic ChatGPT page. Live permission prompts and provider accounts were not tested. No browser-store publication was performed.
