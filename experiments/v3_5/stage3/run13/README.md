# stage3/run13：RapidOCR 核验（仅调研，未安装，未接入）

日期 2026-12-09。只用 `pip download rapidocr --no-deps` 下载 wheel 到临时目录，读取其中的元数据和文件清单，没有安装或运行。

| 项目 | 结果 |
|---|---|
| 包与版本 | `rapidocr` 3.10.1，`py3-none-any` |
| 代码许可 | `License-Expression: Apache-2.0`（wheel 元数据），与 [GitHub 仓库](https://github.com/RapidAI/RapidOCR) 一致 |
| 模型许可 | 随包模型由 PaddleOCR 官方模型转换而来，上游按 Apache-2.0 发布；README 说明转换后的 ONNX 按同一条款再分发，权重版权仍属百度和 PaddleOCR 权利人（[README](https://raw.githubusercontent.com/RapidAI/RapidOCR/main/README.md)） |
| 体积 | wheel 27.3 MB，内含 `PP-OCRv6_det_small.onnx` 9.9 MB、`PP-OCRv6_rec_small.onnx` 21.2 MB、方向分类模型 0.6 MB。推理引擎另需安装（如 onnxruntime），不在其中 |
| 依赖 | opencv-python-headless、shapely、pyclipper、numpy、omegaconf、requests 等。其中 `requests` 说明部分配置可能联网下载额外模型 |

## 结论

V3.5 不接入 OCR，原因如下：

1. 本机 macOS 无法给解析子进程设置内存上限（`RLIMIT_AS`、`RLIMIT_DATA` 均被拒绝，复现见 stage3/run10/README.md）。按需求要求，OCR 必须在同样有上限的子进程里运行，所以在 macOS 上仍只能走手工确认。
2. 离线安装需要锁定模型文件和推理引擎，并禁止运行时下载。这需要固定镜像与哈希，并在 Linux 上验证内存上限，本轮没有 Linux 实机。
3. 规则层在不装 OCR 时可以独立工作（见 stage3/run10、run11 断网验收）。

若以后接入：仅在 `RLIMIT_AS` 可用的平台开放，使用随包模型、禁止网络，并在许可说明中列出 Apache-2.0 全文与模型来源。
