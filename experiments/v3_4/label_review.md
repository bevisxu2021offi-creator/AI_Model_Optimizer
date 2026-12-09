# 标注复核记录（2026-12-09，第二次复核）

标注人：Claude。用户要求再复核一遍，结论尚未经人工确认。第一次的表和结果保存在 `run1/`。

## 模型档次（`model_tiers.csv`）

- **依据：** 逐个对照 `data/catalog/snapshots/2026-12-09/` 里的官方模型页。凡是页面上有一句话定位的，`basis` 一律改成原文引用；原来那些"按命名推断"的写法都替换掉了。
- **新增 `clarity` 列：** 官方说法本身就落在两档之间的，标为 `ambiguous`。共 6 个，档次都没改：

| 模型 | 官方原文 | 为什么含糊 | 档次 |
|---|---|---|---|
| GPT-6.1 Sol | "Near-Astra performance for complex work at a lower cost." | 接近最强档，但强调更便宜 | balanced |
| GPT-6 Sol | "Built to power complex coding and agentic workflows." | 面向复杂任务，但在 Astra 之下 | balanced |
| GPT-5.4 | 正文 "a flagship model"，副标题 "A more affordable model" | 正文和副标题说法不一 | strong |
| GPT-5 mini | "Strong intelligence for cost sensitive … high volume workloads" | 既说能力强，又说面向省钱的大批量任务 | balanced |
| Grok 4.3 | "Fast, reliable model …" | 只讲快和稳 | balanced |
| Grok 4.20 | "a high-performance model with industry-leading speed" | 只讲性能和速度 | balanced |

- 另外 47 个模型的档次和第一次相同。

## 任务档次（`tier_tasks.csv`）

逐条重看后改了 2 条，都是第一次标得过严：

| 任务 | 原标注 | 新标注 | 理由 |
|---|---|---|---|
| t03 Prove infinitely many primes ≡ 3 mod 4 | strong | strong \| balanced | 教科书上的欧几里得式证明，中档模型通常能做对 |
| t07 Fibonacci memoization bug | balanced \| strong | light \| balanced | 短函数里的单个 bug，用最强档属于浪费 |

保持不变的：
- t01（死锁）、t02（一致连续）是规格脚本 A 指定要用强档的，仍为 strong。
- 其余 26 条维持原样。

## 结果

用同一份代码，只换标注表，第二次运行的结果在 `run2/`：

| 运行 | 标注 | 评测先验（均衡） | 价格先验（均衡） | McNemar p | 决定 |
|---|---|---|---|---|---|
| run1 | 第一版 | 18 / 30 | 16 / 30 | 0.73 | 评测先验 |
| run2 | 复核后 | 18 / 30 | 15 / 30 | 0.51 | 评测先验 |

两次结论相同：评测先验略好，但不显著。
