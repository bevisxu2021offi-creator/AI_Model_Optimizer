# 架构和运行

- 复用 Streamlit 页面导航 src/frame.py、中文英文语言选择与当前会话数据库。
- views/finder.py 包含搜索、对比、安装使用、我的应用四个标签页。
- src/ai_finder.py 提供任务识别、公开检索、候选去重、权重评分、平台过滤、组合提示词、历史。
- src/finder_catalog.json 内置官方来源目录，GitHub 搜索和 MCP registry 返回外部候选元数据，可选手工输入公开关键词以支持目录外任务，均有超时和降级。MCP active 状态过滤，注册信息只用于展示和指导，不执行代码。
- 九项权重为需求 25、效果 20、成本 15、自动化 10、兼容 10、易用 5、隐私 5、地区 5、成熟 5。企业模式调整隐私和兼容性，未知为 50 中性估计，实时元数据命中的匹配得分打折。市场赞助未纳入。
- 数据库新增 finder_history 表，沿用现有路径、Hosted 会话隔离。只写 Finder 历史。
- 没有新增运行依赖或付费搜索调用。

启动方式：进入 AI_Model_Optimizer-finder，使用 Python 3.12+ 执行 python3 run.py install，之后 python3 run.py start。也可复用已安装的 Python 环境，执行 python -m streamlit run app.py。导航选择 AI 应用搜索。测试 python -m pytest tests/test_ai_finder.py -q。

后续可增加搜索 Provider（应用市场、国内公开软件目录、插件市场），建立结构化官方接口证据和有效期；对未知项维持未验证状态。
