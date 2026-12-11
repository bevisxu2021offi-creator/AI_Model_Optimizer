# stage5/run21：GitHub CI 首次在 Linux 上跑全量（2026-12-09）

PR #1 开启后，GitHub Actions 依次暴露两个问题：

1. **未使用的导入**：`tests/test_v35_regressions.py` 多导入了 `pandas`，ruff F401 失败。这一步在 pytest 之前，所以四个系统组合都没跑到测试。已删除。基线 `144b847` 在 `main` 上的 CI 也停在同一步（原因不同），可见此前 CI 从未在 Linux 上跑到 pytest。
2. **Linux 没有 lsof**：修掉第一个问题后，Ubuntu 上 2 项失败，526 项通过，见 [ci-ubuntu-before.txt](ci-ubuntu-before.txt)。失败的两项都在 V3.3 的 `tests/test_v33_instances.py`，涉及更新后停止旧目录中的进程。原因是 `src/instances.pid_on_port` 只用 `lsof` 查端口进程，而 GitHub 的 Ubuntu 镜像和许多精简 Linux 系统都没装 `lsof`，于是更新后旧版本仍占着端口。V3.5 没有改动这部分代码，这是**基线已存在的问题**，只在 Linux 上出现。

修复：找不到 `lsof` 时，改从 `/proc/net/tcp`、`/proc/net/tcp6` 找处于监听状态的套接字，再从 `/proc/<pid>/fd` 找到持有它的进程。新增一项测试，用假的 `/proc` 目录树在任何系统上都能运行。本机 macOS 测试通过，Linux 结果以 CI 为准。

本机另用 Python 3.12 跑了一次全量：528 通过（当时的测试数）。

## 续：macOS CI 首页停住（基线已存在）

GitHub 的 macOS 机器上，5 项浏览器端到端测试失败，页面只显示语言选择框。在 Ubuntu 和本机都无法复现。为此让 e2e 测试保留应用服务器的输出，并在 CI 上结束时由 faulthandler 打印各线程的调用栈。拿到的调用栈显示，页面脚本停在 `src/browser_pairing.py` 启动本机桥接时：标准库 `http.server` 绑定端口后调用 `socket.getfqdn()` 反查 127.0.0.1 的主机名，在 DNS 较慢或异常的机器上会长时间阻塞。这段代码 V3.3 就有，V3.5 没有改动。真实用户的 DNS 异常时，首页也会同样停住。

修复：两个本机服务器（`ThreadingLoopbackServer`、`LoopbackServer`）绑定后不再反查主机名。新增测试在主机名查询会报错的情况下启动桥接：修复前失败（[fqdn-before.txt](fqdn-before.txt)），修复后通过（[fqdn-after.txt](fqdn-after.txt)）。

Linux：第一次修复只在找不到 `lsof` 时才改用 `/proc`，CI 仍有两项失败。现在 Linux 先查 `/proc`，再试 `lsof`。两项测试在失败时会附上检测到的 PID、`/proc` 结果和命令行，方便确认原因。

本机全量：[531 通过](pytest-local.txt)。

## 续二：第三轮 CI（`4522888`）

- macOS 首页不再停住，5 项失败降到 2 项。
- Ubuntu 的诊断信息显示，`/proc` 已经找到正确的进程，但 Linux 的 `ps` 在没有终端时把命令行截断到 80 个字符，旧目录路径因此丢失。改为 `ps -ww`，macOS 和 Linux 都支持。
- macOS 脚本 B：GitHub 的 macOS 机器系统语言是英文，Chrome 在 macOS 上不认 `--lang`，所以插件弹窗显示英文，而测试写死了中文。测试改为先读弹窗实际使用的语言，再从插件自己的翻译文件里取预期文字。
- macOS 脚本 A：「首屏 1 秒内出现」这项在 CI 机器上是 2.11 秒。共享的 CI 机器比用户的电脑慢很多，而且每次不同。这一项仍在本机检查，CI 上只记录数值、不判定。

## 续三：第四轮 CI（`79e95c6`）

Ubuntu 两个版本全部通过。macOS 还剩两项：

- 脚本 B：GitHub 的 macOS 机器上，`chrome.i18n.getUILanguage()` 返回中文，弹窗却显示英文，所以上一轮按语言选翻译文件的做法仍然不对。改为直接问插件 `chrome.i18n.getMessage()` 得到的文字。
- V3.4 页脚对齐：四个元素的纵向中心相差 5–9 像素，两次运行的差值不同。原因是测试滚动页面后逐个测量位置，慢机器上测量时页面还在滚动。改为一次读取四个元素的位置。本机两项都通过。
