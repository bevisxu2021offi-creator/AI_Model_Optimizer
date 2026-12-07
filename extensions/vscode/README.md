# AI Optimizer Local · VS Code development extension

Open this folder in a VS Code extension development host using
`code --extensionDevelopmentPath=/absolute/path/to/extensions/vscode`.
Run **AI Optimizer: Open Local App** from the command palette, or run **AI Optimizer: Record Usage Entry** and import the generated JSON from History.

The app link uses the `aiOptimizer.port` setting (default 8512, the same as `.streamlit/config.toml`). Change it if you start the app with another `ROUTER_PORT`.

This extension exports an explicitly entered category and optional exact model ID. It does not read agent prompts, API keys, provider history or internal token counters. The JavaScript was syntax checked. The extension has not been published or tested in a live extension host.
