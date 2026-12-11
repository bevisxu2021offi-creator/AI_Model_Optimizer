# V3.5 开发交付与验收记录

2026-12-09，本地分支 `v3.5`。开工时工作树干净，`main`、`v3.4.0` 和原分支同为 `144b847663d659ee00fea0f2d0128f848a37a4ae`，采用该提交为基线。基线全量 **460 通过**。分支和扩展均为本地开发成果，未推送、发布或创建真实仓库 issue。[基线核对](../experiments/v3_5/stage0/baseline.md) · [原始测试输出](../experiments/v3_5/stage0/run1/baseline-pytest.txt)

**交付状态**　可运行开发版。新独立盲测、完整实站矩阵、真实账单校准和实际样本效果验收仍待完成。阶段 5 保留冻结及统计协议，留出集未运行。

## 安装和演示

- 在本地项目根目录运行 `python3 run.py install`。已有安装在同一目录运行 `python3 run.py start`。打开 [本机应用](http://127.0.0.1:8512)。安装命令会建立 Python 环境。旧配置继续从原数据库读取。
- 在「设置 → 方案与预算」选择地区、已有订阅和允许的免费入口。额外费用默认为关闭。开启 API 时选择已具备权限的厂商，填写月上限、可选单次上限及当天核对的已发生费用。
- 在「推荐」输入任务或上传自制 PNG、JPEG 和 PDF。PDF 页数和可读文字层未知时，展开手工确认。费用卡区分套餐、免费额度和 API 单次区间。
- 在 Chrome 打开扩展管理页，启用开发者模式，加载 `extensions/chrome`。原用户在同一加载目录重新加载扩展，固定 ID 是 `hnhomgmlgdcnbehhmifcoedahhcdgbfa`。在聊天站点的弹窗开启本站建议。配对、已配对本机增强和用量记录分别控制。插件不能编辑方案，只保存主程序发来的只读快照；弹窗「高级」里注明设置以主程序为准，并显示上次同步日期。扩展版本为 0.6.12。[扩展说明](../extensions/chrome/README.md)
- 运行 `python3 run.py demo`，打开 [离线演示](http://127.0.0.1:8514)。本机临时演示也在 [8654 端口](http://127.0.0.1:8654) 运行，使用独立数据目录。从「推荐 → 内置附件示例」选择报错截图、函数图、3 页文字 PDF 或 40 页扫描件并点「运行这个附件示例」。同样的自制附件可下载到普通推荐页。用量演示仍读取自己的合成数据。[自制示例目录](../demo/fixtures/v3_5/)
- 可选 PDF 依赖通过项目虚拟环境执行 `python -m pip install -r requirements-pdf.txt`。解析需要系统能为子进程施加内存与 CPU 限额。本次 macOS 拒绝 `RLIMIT_AS` 和 `RLIMIT_DATA`；外部看门狗只能做到软上限（在 384 MiB 上限下实测超出到 387–455 MiB 才结束进程），所以不启用。macOS 上会先不解压地按文件结构粗数页数作为预填，用户勾选确认后才使用。[复现](../experiments/v3_5/stage3/run10/README.md)首次干净安装、启动和离线演示在真实 Chrome 验证，安装使用本机已有的 V3.4 离线匹配模型包。[安装日志](../experiments/v3_5/stage5/run1/clean-install.txt) · [演示截图](../QA/screenshots/v3_5/stage3/run5/offline-demo.png) · [本机运行记录](../experiments/v3_5/stage5/run3/demo-url.txt)

## C1–C12

| 项目 | V3.4 行为 | V3.5 实现与缺口 |
|---|---|---|
| C1 费用 | 500 输出 token 和实测 reserve，附件未计 | OpenAI Responses 文本和已核实模型的 PNG/JPEG 按图块计价。Gemini 4 Interactions 支持图像与 PDF 页面图像情景。推理包含在总输出上限内。三轮显式回放、OpenAI 默认缓存写入费及条件命中分开说明。OpenAI PDF、Gemini 文字层计费、更多厂商与真实账单待验证。 |
| C2 附件能力 | 目录 modalities 有空值与模糊写法，建议不筛附件 | API 目录校验枚举并保留未知，模糊的 Documents 不推断为具体能力。网页入口单独保存来源与限额。PNG/JPEG、文字 PDF、视觉 PDF 和多附件按可核实的入口筛选。网页账户专有限额仍可能未知。 |
| C3 共用规则 | 旧正则分类与共享分类同时存在 | 删除无人使用的旧类别输出。分类、token、难度、工具和 PDF 意图规则数据供 Python 与 JavaScript 共用，站点硬筛选有跨端测试。 |
| C4 难度 | 关键词和长度 | 加公式、推导、步骤、代码行和长扫描特征，支持难度改选。套餐内按难度分档：难档用最强模型；普通和简单档在达到门槛（0.55 / 0.3）的模型里选最轻的，以节省额度。依据是公开评测先验和 API 价格档次，Python 与扩展共用 `shared/plan_tiers.json`。难度效果尚无独立开发集校准。 |
| C5 评估 | 多次打开旧留出集，标签非独立 | 已写隔离、双标、第三人裁定、κ 及预注册统计协议。新文本 40 条、附件开发 30 条与盲测 20 条的团队标注和冻结尚未完成。 |
| C6 区间 | 差值 0.03 判相近 | 可比较信号缺失时显示暂无对比。区间重叠显示差异不确定，区间分离才显示估计方向。网页套餐评测证据目前不足，区间规则仅用于匹配评估。 |
| C7 原地建议 | 单独弹窗重输，站点采集在回复之后 | 按站授权的发送前标签，约一秒停输后触发。编辑、导航、关闭和授权撤回可使旧结果失效。当前入口一般安静显示，已知 PDF 视觉能力缺口有单次提示。夹具对照显示，开关提示两种情况下站点的发送次数相同（回车、输入法组合期间回车、双击发送），草稿也未被改动。发送前确认不开放，保留非阻塞提示。型号强弱判断仍待实站验证。 |
| C8 站点与附件 | 三站采集，无草稿附件判断 | 三站夹具覆盖草稿、可见元数据、切页和撤权。Grok 补公开免费文字入口。其余扩展站有适配候选，实测状态见下表。插件只读可见元数据，可手工填写单附件特征。站点改版与模型标签覆盖仍有限。 |
| C9 定时核验 | 每周拉取目录供人工应用 | `catalog update --check` 使用临时目录，保留现有 apply/rollback。GitHub Actions 连续两次发现同一问题后使用稳定标识去重。网页部分检查来源可达性、时效及公开页面上选定的套餐和上传说明。信号缺失进入人工复核。用本地快照演练，GitHub 实际调度与 issue 路径待验证。 |
| C10 文档平台 | 配对说明曾混用旧手工码，Windows/Linux 无实机 | 更新中英文安装、升级、授权和隐私说明。真实 Mac 验证，Windows 脚本 A、Linux 实机及 Docker 尚无本轮实测。 |
| C11 采纳效果 | 原模型评分，缺少推荐采纳 | 本地推荐 ID 与入口匹配，幂等记录有用、采纳自报、效果评级和重做。可手动关联具有明确事件 ID 与会话的真实用量，拒绝不匹配入口、聚合账单或重复关联。月度明确区分自报与已关联记录，满 20 才显示相应比例。用量页新增请求次数、可执行入口数、本机中位耗时和中位操作次数；「这个入口用不了」反馈用于计算入口实际可用率；同时显示重做率。开销对照只统计用户手动关联的记录，按类别、附件、入口和计费口径分组，实测、估算和套餐内分开。暂无真实使用样本。 |
| C12 范围与预算 | 未配置允许全目录，预算兜底放宽，订阅显示 API 参考价 | 可执行推荐先筛授权入口、地区、必要能力、额度与费用。零有效，API 预算未知时关闭付费结果。没有可用网页入口时列出 API；有套餐内入口时，只有难档任务、且 API 模型的区间下界高于套餐里最强模型的区间上界时，才单独显示「API 选项」。按现有公开评测（半宽 0.187）不会触发，需要足够多的本机评分。月度订阅建议只按已核实的升级路径给出（Claude 免费版 → Pro $20，Pro → Max $100），列出天数、任务数、覆盖假设、来源与不确定性；ChatGPT 和 Google 的价格或额度差异无法核实，不收录。V3.4 的月度进度提示对 API 候选恢复生效。全目录研究比较保留。 |

## 浏览器和站点

| 站点 | 网页证据 | 原地与附件实测 |
|---|---|---|
| ChatGPT | 官方免费和套餐文档。无头模式 403 质询页；有界面 Chromium 未登录页 200，原输入框选择器匹配不到（页面改为 `textarea[name=prompt]`），已修复，复测匹配 1 个。 | Chrome for Testing 夹具通过草稿、附件元数据、防过期覆盖和撤销。配对夹具通过 loopback 检查。真实登录、上传和型号切换待验证。 |
| Claude | 官方套餐和 PDF 文档。无头模式 403 质询页；有界面 Chromium 未登录时跳转 `/login`，没有输入框。 | Chrome for Testing 夹具通过。真实登录、扫描件上传和型号切换待验证。 |
| Gemini | 真实 Chrome 公共页面 200，识别编辑器。 | 夹具通过。Chrome for Testing 公共页面发现两个编辑器，修正后在当前聚焦的编辑器旁出现标签。真实登录和上传待验证。 |
| Grok | 真实 Chrome 公共页面 200，有官方免费层来源。 | Chrome for Testing 公共页面断开外部请求后显示原地标签，清空后消失。真实附件与型号切换待验证。 |
| DeepSeek | 无头模式 403；有界面模式停在人机验证页。 | 起草选择器和独立可选权限。实际输入、套餐与附件待验证。 |
| Mistral | 无头模式 403；有界面模式跳转 `/work`，输入框为 `div.ProseMirror`，原选择器匹配不到，已修复，复测匹配 1 个。 | 起草选择器和独立可选权限。实际输入、套餐与附件待验证。 |
| Qwen、Kimi | 真实 Chrome 公共页面 200，预选选择器找到输入区。 | 套餐、地区、页面流程和附件待进一步核对，暂未加入可执行推荐。 |

现有站点夹具还是厂商页面分开记录。品牌版 Chrome 158 忽略命令行加载扩展。从扩展管理页点「加载已解压的扩展程序」打开了原生选择窗口，自动化未取得该窗口的文件选择接口。插件夹具使用 Chrome for Testing 或 Playwright Chromium。公开厂商页面仅用合成草稿，实际厂商账号、上传、发送、录屏/GIF 与重试矩阵待补。[品牌版 Chrome 尝试](../experiments/v3_5/stage3/run6/branded-extension.txt) · [实站探测](../experiments/v3_5/stage4/run2/vendor-pages.txt) · [扩展夹具复跑](../experiments/v3_5/stage5/run6/extension.txt) · [Gemini 与 Grok 实站复测](../experiments/v3_5/stage5/run8/live.txt) · [八站公开页面实测](../experiments/v3_5/stage4/run25/README.md) · [选择器修复与复测](../experiments/v3_5/stage4/run26/README.md)

## 兼容性与回归

| 既有功能 | 基线行为 | V3.5 结果 | 验证证据 |
|---|---|---|---|
| 普通推荐、样例、类型纠正、比较和复制打开 | 未设置可直接用全目录 | 初次需要选择范围，配置后保留样例、类型纠正、备选切换与复制打开。交接时漏掉的月度进度提示已恢复，优先级对 API 候选仍有效 | 脚本 A、推荐页测试、`test_v35_regressions`、真实 Chrome 清洁场景 |
| 高级和批量、离线回放 | 实验室有成本、证据、容量与求解 | 原入口保留，全目录结果明确为比较。托管走固定样例 | `test_pages`、`test_v3_closure`、`test_hosted` |
| 旧纯文本桥接、Chrome 配对与采集 | 旧 JSON、固定 ID、一键授权、队列 | 原请求形状仍接受，结果遵守新范围。独立扩展授权，原配对与用量仍可用 | 脚本 B、扩展端到端、V3.5 桥接测试 |
| 历史、评分、反馈、隐私删除 | 原历史表、模型评估、用量源清理 | 原表可读，新增入口反馈单独记录。旧 API 与公开证据不借用网页系列标签 | 历史、设置、迁移、V3.5 反馈测试 |
| 用量、导入导出与 CLI | 厂商导入、本机 CLI、报告 | 旧路径和数据口径保留，增加自报计数。未用真实用户日志 | 脚本 C、`test_usage`、`test_v33_sources` |
| VS Code、安装、更新与目录应用 | 旧入口和目录回滚可用 | 启动、模型目录检查/应用/回滚及更新自动化通过。VS Code 独立宿主确认可激活且注册三个命令 | `test_run`、`test_v33_update`、`test_v34_catalog_update`、[VS Code 宿主](../experiments/v3_5/stage5/run7/vscode.txt) |
| 托管与离线 Demo、中英文 | 托管独立会话，Demo 合成数据 | 托管用内置任务和手工特征。Demo 可运行四个附件样例。原有双语入口保留 | `test_hosted`、`test_pages`、真实 Chrome 清洁安装 Demo |
| 旧数据升级 | 保留历史、用量、配对和方案 | 用 V3.4 代码自己写出的数据目录升级：15 张旧表两次打开后不变，只新增 6 张表，V3.4 之后仍能读取。真实个人数据库和 Windows/Linux 的升级链未使用 | [升级记录](../experiments/v3_5/stage5/run18/README.md)、`test_v35_entrypoints` |

## 证据与未完成验收

- 全量回归历史保存了失败和重跑。首次切换推荐页后 20 项失败，包括旧的全目录/放宽预算断言和真实功能回归。后续恢复了配对、复制、结果布局、反馈和提示的覆盖，并把预期改变的旧断言改为新范围、费用和预算约束。历史全量重跑为 **474 通过**。续验后的开发版全量为 **488 通过，0 跳过**，macOS arm64、Python 3.14.7，网页测试使用品牌版 Chrome 158，扩展自动化使用 Playwright Chromium，另有 Chrome for Testing 160 的独立证据。[失败记录](../experiments/v3_5/stage3/run1/pytest.txt) · [回归重跑](../experiments/v3_5/stage4/run5/pytest.txt) · [续验前 480 通过](../experiments/v3_5/stage5/run5/pytest.txt) · [最终 488 通过](../experiments/v3_5/stage5/run12/pytest.txt) · [A–C 最终截图](../QA/screenshots/v3_5/stage5/run12/)。第二轮续验后全量为 **526 通过，0 跳过**。[第二轮全量](../experiments/v3_5/stage5/run20/pytest.txt)
- 脚本 F 部分实测。真实 Chrome 的干净设置、PNG 路由和反馈通过，页面无远端请求。Chrome for Testing 配对夹具仅向 loopback 发合成草稿、附件类型和大小。持久化检查涵盖夹具 SQLite 与 Chrome 本地存储。厂商上传没有作为优化器流量统计，完整 F、OCR、本机解析断网实机和实际账单仍待验证。[真实 Chrome 截图](../QA/screenshots/v3_5/stage3/run5/app-03-image-result.png) · [Loopback 证据](../experiments/v3_5/stage5/run6/bridge.txt) · [校准协议](../experiments/v3_5/stage2/billing-protocol.md)
- 只读目录快照复跑标出基线就存在的两条 Mistral API 核对项，测试确认不生成待应用版本。扩展携带公开 API 目录摘要，配对时同步主程序已应用版本、能力、价格和公开评测映射。失败时保留旧快照。离线付费候选仍需已连接主程序核对预算。更多厂商的附件计费和全球地区表待补。[只读报告](../experiments/v3_5/stage4/run6/catalog-check.json)
- 盲测待真实双人标注、裁定和外部隔离。未打开或重复运行新留出集，没有 κ、质量区间覆盖或真实节省结论。可用公开模板开始独立标注和登记冻结哈希。[留出集协议](../experiments/v3_5/stage0/holdout-protocol.md) · [附件开发状态](../experiments/v3_5/stage2/attachment-protocol.md) · [独立标注模板](../experiments/v3_5/stage0/independent-labels-template.csv) · [冻结模板](../experiments/v3_5/stage0/freeze-manifest-template.csv)
- 厂商事实以官方页面为基础。ChatGPT 免费公开说明与目录快照的默认型号不一致，所以本版使用入口级判断。[OpenAI 免费版](https://help.openai.com/en/articles/9275245-chatgpt-free-tier-faq) · [Claude 附件](https://support.claude.com/en/articles/8241126-upload-files-to-claude) · [Gemini 上传](https://support.google.com/gemini/answer/14903178) · [Grok 套餐](https://x.ai/pricing) · [OpenAI 推理计费](https://developers.openai.com/api/docs/guides/reasoning?api-mode=responses)

## 续验记录

- 两条失败测试先确认图片与扫描 PDF 的 API 路径缺失。补充后覆盖图块、页数、多个附件、未知尺寸、能力、缓存写入和零预算。规则只读取元数据，计费参数由用户在 API 客户端手动设置。真实 Chrome 已用自制 40 页扫描件验证页数手工确认、费用卡和本机网络范围。[附件 API 测试前](../experiments/v3_5/stage2/run2/media-before.txt) · [首轮测试后](../experiments/v3_5/stage2/run3/media-after.txt) · [真实 Chrome 截图](../QA/screenshots/v3_5/stage3/run9/scan-api-cost.png) · [OpenAI 图片](https://developers.openai.com/api/docs/guides/images-vision?api-mode=responses) · [OpenAI 缓存](https://developers.openai.com/api/docs/guides/prompt-caching) · [Gemini 文档](https://aistudio.google.com/docs/document-processing) · [Gemini 媒体上限](https://aistudio.google.com/docs/media-resolution)
- 「用量 → 把推荐与实际用量关联」由用户选定记录，程序再核对入口。原始聊天文本、标题和附件名不参与匹配。当前没有真实样本可计算实际效果。[续验前失败记录](../experiments/v3_5/stage4/run13/usage-before.txt)
- 扩展的高级页显示已应用 API 目录及记录数，API 入口支持打开相关厂商文档。目录摘要只包含公开目录字段。0.6.8 配对夹具再次验证附件只传类型和大小。[配对复跑](../experiments/v3_5/stage5/run11/bridge.txt)

- 公开来源检查覆盖免费层、套餐名称、上传限制和所实现的 API 媒体计价规则，页面结构变化会进入复核。使用假站点内容验证可发现缺失声明。[目录巡检复测](../experiments/v3_5/stage4/run14/watch-after.txt)
- 续验第一次全量与计费浏览器实验并行，脚本 B 配对到了另一份合成配置，导致结果断言失败。浏览器计费实验随后改用独立桥接端口，套件顺序重跑通过。[首次回归](../experiments/v3_5/stage5/run9/pytest.txt) · [顺序重跑](../experiments/v3_5/stage5/run10/pytest.txt)

## 第二轮续验（2026-12-09，Claude Code）

按完整需求复核交接后，补做了下列各项。状态含义：**实现完成**，代码和单元测试已有；**合成验证**，用合成数据或站点夹具在浏览器里走通；**实站验证**，在厂商真实公开页面上验证过；**待验收**，需要账号、授权、设备或人工标注才能完成。

| 项目 | 状态 | 说明与证据 |
|---|---|---|
| 月度进度提示回归 | 实现完成 | 交接时删掉的旧断言掩盖了回归：新推荐流程不返回 `pacing`。已恢复，并补了回归测试。[stage5/run15](../experiments/v3_5/stage5/run15/README.md) |
| 插件设置来源说明 | 合成验证 | 弹窗「高级」注明设置以主程序为准，并显示同步日期。同时修复已有扩展测试的时序缺陷：Playwright 的 `wait_for_function` 不等待 Promise，这是测试缺陷，不是产品回归。[stage1/run2](../experiments/v3_5/stage1/run2/README.md) |
| 套餐内 API 选项 | 合成验证 | 只在难档任务上判定，且 API 模型的区间下界必须高于套餐最强模型的上界。按现有公开评测不会触发。[stage1/run3](../experiments/v3_5/stage1/run3/) · [stage4/run23](../experiments/v3_5/stage4/run23/README.md) |
| 订阅升级建议 | 实现完成 | 只收录厂商页面写明价格和额度的路径。[stage4/run22](../experiments/v3_5/stage4/run22/README.md) |
| 用量页结果指标 | 合成验证 | 记录请求数、可执行入口、中位耗时和操作次数，不存原文。可用率和重做率满 20 条才显示。[stage4/run23](../experiments/v3_5/stage4/run23/README.md) |
| macOS PDF 页数预填 | 合成验证 | macOS 拒绝 `RLIMIT_AS` 和 `RLIMIT_DATA`，所以解析层不开启。改为在 12 MB 以内的字节里数 Page 对象，作为预填，由用户确认。[stage3/run10](../experiments/v3_5/stage3/run10/README.md) |
| 断网首跑 | 合成验证 | 在 `sandbox-exec` 断网下运行。首跑发现套餐内一律推荐最强模型；按难度分档修复后复测通过。断网下的解析层留待 Linux。[stage3/run10](../experiments/v3_5/stage3/run10/README.md) · [stage3/run11](../experiments/v3_5/stage3/run11/README.md) |
| 套餐内按难度分档 | 实现完成 | `shared/plan_tiers.json` 由 `scripts/plan_tiers.py` 从打包目录生成，Python 与扩展共用。**更新目录后需重新生成**，然后运行 `scripts/sync_shared.py`。`scripts/plan_tiers.py --check` 可检查是否过期。[stage4/run24](../experiments/v3_5/stage4/run24/README.md) |
| 发送不受干扰 | 合成验证 | 用三站夹具录屏，比较扩展开、关时的回车、输入法组合和双击发送。「发送前确认」不开放。[stage3/run12](../experiments/v3_5/stage3/run12/README.md) |
| V3.4 数据原地升级与退回 | 合成验证 | 用 V3.4 代码写出数据，再由 V3.5 打开：旧表不变，迁移可重复执行，V3.4 之后仍可读取。没有用真实个人数据库，也没有在 Windows 或 Linux 上做。[stage5/run18](../experiments/v3_5/stage5/run18/README.md) |
| RapidOCR | 仅调研 | 已核对许可（Apache-2.0）和体积。因为 macOS 无法给解析进程设内存上限，暂不接入。[stage3/run13](../experiments/v3_5/stage3/run13/README.md) |
| 站点输入框适配 | 实站验证（仅未登录公开页面） | 八站有界面实测发现 ChatGPT、Mistral 的选择器失效。先写失败测试，再修复（插件 0.6.12），复测两站各匹配 1 个输入框。[stage4/run25](../experiments/v3_5/stage4/run25/README.md) · [stage4/run26](../experiments/v3_5/stage4/run26/README.md) |

基线已存在的问题，均由 GitHub CI 首次跑到 pytest 时发现：（1）Linux 上没有 `lsof` 时，更新后无法找到并停止旧目录中仍占用端口的进程，现在先从 `/proc` 查找；（2）启动本机桥接时，标准库会反查 127.0.0.1 的主机名，DNS 慢的机器上首页会停住（GitHub 的 macOS 机器上出现），现在不再反查。[stage5/run21](../experiments/v3_5/stage5/run21/README.md)

本轮仍待验收：

- 登录后的 ChatGPT、Claude，以及 DeepSeek（停在人机验证页）的输入、附件卡片和型号切换。需要用户本人登录或另行授权。
- Windows 上的脚本 A；Linux 实机，包括断网下的本机解析层。
- 真实账单校准。需要单独授权的测试账号和预算。
- 人工双人标注、裁定和冻结哈希。盲测集未打开。
- 更多厂商和地区的文本层 PDF API 计费。只收录可核实的来源。

## 复现命令

```bash
python3 run.py install --no-start
.venv/bin/python -m pip install -r requirements-dev.txt
.venv/bin/python -m playwright install chromium
.venv/bin/python -m pytest -q
python3 run.py catalog update --check --from-snapshot data/catalog/snapshots/2026-12-09 --no-aggregators --on 2026-12-09
.venv/bin/python QA/v3_5_browser.py app --chrome '/path/to/Google Chrome' --out /tmp/optimizer-app
.venv/bin/python QA/v3_5_browser.py extension --chrome '/path/to/Google Chrome for Testing' --out /tmp/optimizer-extension
.venv/bin/python QA/v3_5_browser.py billing --chrome '/path/to/Google Chrome' --out /tmp/optimizer-billing
.venv/bin/python QA/v3_5_browser.py bridge --chrome '/path/to/Google Chrome for Testing' --out /tmp/optimizer-bridge
```
