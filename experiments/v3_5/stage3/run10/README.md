# stage3/run10：macOS 有界 PDF 解析、页数预填和断网首跑

- `macos-rlimit.txt`：macOS 15 arm64、Python 3.14.7 拒绝 `RLIMIT_AS` 和 `RLIMIT_DATA`。用外部看门狗每 20 ms 检查一次常驻内存，在 384 MiB 上限下，进程分别在 455 MiB 和 387 MiB 才被结束。超限多少取决于时机，只能算软上限，所以不采用。macOS 继续走手工确认路径。
- 折中：`src/attachments.page_hint` 不解压、不调用解析器，只在已读入内存的文件字节（不超过 12 MB）里线性数普通的 Page 对象，结果仅作预填。遇到对象流（`/ObjStm`）或多个 `%%EOF`（增量更新）时返回未知。界面上必须勾选手工确认后才会使用这个页数。`page-hint-before.txt` 是改前失败记录；新增测试见 `tests/test_v35_attachments.py`。
- `offline.txt`：主程序在 `sandbox-exec` 下运行，禁止一切非本机出站连接（探测结果 `PermissionError`）。真实 Chrome 158 中所有非本机请求都被中止。三个附件场景都在本机给出推荐，数据库里没有出现任务原文和文件名。这一轮发现三个场景全部推荐 Opus，不符合需求里「达到门槛的便宜档优先」，修复见 stage4/run24，复测见 stage3/run11。截图在 `QA/screenshots/v3_5/stage3/run10/`。
