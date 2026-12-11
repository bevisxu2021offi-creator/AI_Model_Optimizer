# V3.6 阶段 0：打 tag、固定演示版、提交规则、健康基线（2026-12-09）

## 版本

| 名称 | 指向 | 说明 |
|---|---|---|
| tag `v3.5-dev` | `cc69581` | 按提示词第 0 节，打在 `origin/v3.5` 的 `cc69581` 上，已推送 |
| tag `v3.5-demo` | `4522888` | `v3.5` 当前最新提交，比 `cc69581` 多三个修复：测试多余导入、Linux 找不到旧进程、启动本机桥接时反查主机名导致首页停住（DNS 慢时出现）。演示用的 Mac 上，真实 Chrome（`/Applications/applications/Google Chrome.app`）跑脚本 A 2 项通过。已推送 |
| 分支 `v3.6` | 从 `4522888` 开出 | V3.6 开发分支 |

脚本 A 的记录：[demo-script-a.txt](demo-script-a.txt)。

## 提交规则

[docs/CONTRIBUTING.md](../../../docs/CONTRIBUTING.md) 和 [PR 模板](../../../.github/pull_request_template.md)。每个阶段结束用 `scripts/health.py` 量代码健康，用 `QA/v3_6_first_use.py` 在真实 Chrome 里跑脚本 G。

## 健康基线（`4522888` + 本阶段工具）

来源：[health-baseline.json](health-baseline.json)，由 `python scripts/health.py --json` 生成。

| 指标 | 数值 |
|---|---|
| 产品代码行数（不含生成文件） | 13088 |
| 测试代码行数 | 6694 |
| 超过 400 行的文件 | 4：`src/i18n.py` 1056、`src/pages/settings.py` 608、`run.py` 522、`src/ui/recommend.py` 485 |
| 超过 60 行的 Python 函数 | 14，最长的是 `src/pages/routing.py` 的 `render`（268 行）和 `src/collectors/browser_bridge.py` 的 `handler_for`（178 行） |
| 圈复杂度超过 10 的函数 | 21 |
| 重复代码比例（jscpd 4.3.0） | 0.24% |
| 测试数量 | 531 |
| 一级导航 | 4（推荐、用量、设置、实验室） |
| 首屏可点控件 | 21（上限 8） |
| 脚本 G | **失败**：60 秒内没有推荐，点「推荐模型」后被带到设置页 |

脚本 G 记录：[QA/screenshots/v3_6/stage0/run1](../../../QA/screenshots/v3_6/stage0/run1/)。条件是全新数据目录、真实 Chrome 和中文界面，浏览器没有发出任何外网请求。

## 和提示词描述不一致的地方

- 提示词说 `entry_recommend.py` 和 `draft.js` 已超标，实际是 377 行和 321 行，没有超过 400 行。超标的是上表那四个文件。
- jscpd 只能在同一种语言内部找重复，所以 Python 和 JS 各写一份的推荐逻辑（D2）不计入 0.24%。D2 是否改好，要看 `shared/route_cases.json` 的覆盖情况。
- 提示词记录的是「518 通过、7 跳过」；本机 macOS 全量为 531 通过、0 跳过。跳过的数量随环境变化（例如有没有浏览器），D11 会把每个跳过的原因列出来。

## 阶段 0 中新发现的问题（排进后续阶段）

- 脚本 A 默认把截图写进版本库里的 `QA/screenshots/v3_5/regression/`，每跑一次本机测试，都会覆盖已经提交的证据。应改为默认写进临时目录。
- 设置页会列出本机 AI 工具的日志目录，其中带有用户主目录路径。界面在本机显示没有问题，但截图和录屏时容易带出个人信息，演示前要注意。
- `src/instances.py` 的 `pid_on_port` 在加入 Linux `/proc` 查找后，圈复杂度超过 10（计入上面的 21 个）。阶段 3 处理 D 类问题时拆分。
