# 提交与合并规则（V3.6 起）

V3.5 的第一个提交一次改了 404 个文件，没法审查，也没法只撤回其中一部分。从 V3.6 起按下面的规则提交。

## 分支与版本

- `main`：只接受审核过的 PR。12 月 16 日交作业之前，V3.6 不合进 `main`。
- `v3.5-demo`（tag）：交作业的演示和录屏固定用这个版本。修它之前，先在真实 Chrome 里重跑脚本 A。
- `v3.6`：V3.6 的开发分支，所有改动通过 PR 进入。

## 每个提交

1. **只做一件事。** 同一个阶段至少拆成「数据」「逻辑」「界面」「文档」四类提交，不混在一起。
2. **改动不超过约 400 行。** 生成文件（`extensions/chrome/shared_data.js`、`extensions/chrome/release.json`）、测试素材（`demo/fixtures/`、`tests/fixtures/`）和实验记录（`experiments/`、`QA/screenshots/`）不计入。
3. **测试先行。** 修问题时，先提交或至少先跑出一个会失败的测试，把失败输出存进 `experiments/v3_6/` 对应阶段。
4. **说明写清楚。** 第一行写改了什么；正文写为什么改，并写上问题编号（如 `U10`、`D4`）。
5. **先删后加。** 动一个模块之前，先删掉其中重复、没人用或过时的代码，单独提交。

## 每个 PR

按「问题 → 做法 → 证据」三段写（模板见 `.github/pull_request_template.md`），并附上 `python scripts/health.py` 的结果，和上一阶段对比。以下两项只许下降：重复代码比例、超标文件数。

## 每个阶段结束

- 运行 `python scripts/health.py`，结果存进 `experiments/v3_6/stageN/`。
- 在真实 Chrome 里重跑脚本 G（`QA/v3_6_first_use.py`）。阶段 1 之后加脚本 H。
- 汇报用两张表：三级处理表（问题编号｜处理级别｜结果｜证据）和健康检查表。
