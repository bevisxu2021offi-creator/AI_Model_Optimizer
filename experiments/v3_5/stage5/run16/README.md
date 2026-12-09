# stage5/run16：全量检查点

500 通过、1 失败：`test_extension_version_moves_with_its_files`。原因是扩展文件变了但版本号没升，属于预期的提醒。升到 0.6.10 并重新记录哈希后通过，复跑见 run17。
