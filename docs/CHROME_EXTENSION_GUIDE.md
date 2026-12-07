# Chrome 连接与日常使用

1. 在 Chrome 扩展管理页开启开发者模式，点 **Load unpacked**，选择项目的 `extensions/chrome`。
2. 启动 AI Optimizer，在应用 **Settings → Connect Browser** 粘贴插件 **Settings** 里的 Extension ID，生成配对码。
3. 把配对码填到插件 **Settings**，点 **Save pairing**。本地桥接随应用启动，无需第二个终端。配对在应用重启后保留。
4. 在插件 **Recommend** 输入任务，或在 **Usage** 查看今天的本地记录。
5. 如需采集，在插件 **Settings** 单独授权相应站点，并重载已有聊天标签页。取消勾选会取消采集并清理该站点的待同步队列。

应用关闭时插件显示 App not running。启动应用后可以 Retry sync。配对码应保持私密，只有配对的扩展可请求本地推荐和汇总。站点采集默认关闭。Chrome Web Store 尚未发布。
