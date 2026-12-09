# stage1/run2：设置来源说明与扩展测试时序缺陷

日期 2026-12-09，在 Claude Code 中运行。环境：macOS arm64、Python 3.14、Playwright Chromium 1255。

## 设置来源（需求 2.1）

插件不能编辑方案，只保存主程序 `/entry-settings` 返回的只读快照，所以不会出现两端各自修改的冲突。本轮在弹窗「高级」里加了一行说明：设置以主程序保存的为准，后面附上次同步日期，并说明下次同步会替换插件副本；尚未同步时也会说明。每次同步成功会写入 `entrySyncedAt`，断开配对时一并清除。

- 改前：`settings-source-before.txt`，新测试失败，弹窗中没有该元素。
- 改后：`settings-source-after.txt`，`tests/test_extension_e2e.py` 与 `tests/test_v33_extension_text.py` 共 12 项通过。

## 已有测试的时序缺陷（不是产品回归）

`test_captured_chat_uses_the_shared_rules_and_token_estimate` 本轮稳定失败。把本轮对扩展的全部改动撤回后，失败仍在；把 V3.5 扩展目录换进 V3.4 基线 worktree 后也失败；基线自己的扩展则通过。

插桩后发现，测试在后台的 `configure` 开始执行之前，就认为 `enabled` 已经是 true。原因是 Playwright 的 `wait_for_function` 不会 await Promise，Promise 对象本身被当作真值，所以立即返回。已用 `wait_for_function("Promise.resolve(false)")` 复现：调用立即返回，没有等待。V3.5 打开弹窗时会先排队两次设置同步，内容脚本的注册因此推迟约 0.3 秒，测试打开页面时注册还没完成。

修复：测试改为通过 `_until` 轮询，三处同类写法都已替换。检查条件没有放宽。
