# stage4/run24：套餐内按难度分档（Python 与扩展共用）

`scripts/plan_tiers.py` 从打包目录生成 `shared/plan_tiers.json`：每个套餐、每类任务下各模型的公开评测先验、API 列表价，以及简单档 0.3、普通档 0.55 两个门槛。规则：难档任务选先验最高的模型；普通和简单档在达到门槛的模型里选价格最低（最轻）的，以节省套餐额度。用户当前在本站使用的模型仍排在第一。Python（`entry_recommend.tier_order`）和扩展（`entry_routes.js tierOrder`）读取同一份数据，`tests/test_v35_tiers.py` 做跨端一致性检查。`pytest.txt` 为当时的全量结果（514 通过）。
