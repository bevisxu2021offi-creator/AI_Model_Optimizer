# stage5/run21：GitHub CI 首次在 Linux 上跑全量（2026-12-09）

PR #1 开启后，GitHub Actions 依次暴露两个问题：

1. **未使用的导入**：`tests/test_v35_regressions.py` 多导入了 `pandas`，ruff F401 失败。这一步在 pytest 之前，所以四个系统组合都没跑到测试。已删除。基线 `144b847` 在 `main` 上的 CI 也停在同一步（原因不同），可见此前 CI 从未在 Linux 上跑到 pytest。
2. **Linux 没有 lsof**：修掉第一个问题后，Ubuntu 上 2 项失败，526 项通过，见 [ci-ubuntu-before.txt](ci-ubuntu-before.txt)。失败的两项都在 V3.3 的 `tests/test_v33_instances.py`，涉及更新后停止旧目录中的进程。原因是 `src/instances.pid_on_port` 只用 `lsof` 查端口进程，而 GitHub 的 Ubuntu 镜像和许多精简 Linux 系统都没装 `lsof`，于是更新后旧版本仍占着端口。V3.5 没有改动这部分代码，这是**基线已存在的问题**，只在 Linux 上出现。

修复：找不到 `lsof` 时，改从 `/proc/net/tcp`、`/proc/net/tcp6` 找处于监听状态的套接字，再从 `/proc/<pid>/fd` 找到持有它的进程。新增一项测试，用假的 `/proc` 目录树在任何系统上都能运行。本机 macOS 测试通过，Linux 结果以 CI 为准。

本机另用 Python 3.12 跑了一次全量：528 通过（当时的测试数）。
