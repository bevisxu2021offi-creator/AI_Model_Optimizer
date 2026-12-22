"""Application Finder pages within the existing Streamlit navigation."""
import streamlit as st

from src import frame
from src.ai_finder import WEIGHTS, TOPICS, history, prompts, recommend, save, score, workflow
from src.i18n import lang

ctx = frame.enter("Application Finder")
zh = lang() == "zh"


def tr(chinese, english):
    return chinese if zh else english


search, compare, install, mine = st.tabs([
    tr("应用搜索", "Search"), tr("应用对比", "Compare"),
    tr("安装与使用", "Install & use"), tr("我的应用", "My applications")])
with search:
    task = st.text_area(tr("描述业务需求或工作流程", "Describe your business task or workflow"))
    mode = st.radio(tr("搜索模式", "Search mode"), [tr("单项任务", "Single task"), tr("完整工作流", "Workflow")])
    owned = st.text_input(tr("已有软件（逗号分隔）", "Existing software (comma separated)"))
    with st.expander(tr("筛选条件", "Search constraints")):
        platform = st.selectbox(tr("操作系统", "Operating system"), ["", "Windows", "macOS", "Linux"])
        region = st.text_input(tr("使用地区", "Region"))
        budget = st.text_input(tr("预算", "Budget"))
        privacy = st.text_input(tr("隐私及权限要求", "Privacy and permissions"))
        enterprise = st.checkbox(tr("企业场景", "Business use"))
        topics = st.multiselect(tr("任务类别（可修改）", "Task categories (optional override)"), [topic for topic in TOPICS if topic != "custom"])
    live = st.checkbox(tr("实时搜索 GitHub 与 MCP（仅发送公开任务类别）", "Live GitHub and MCP search (public topic keywords only)"), value=True)
    public_query = st.text_input(tr("可选公开搜索关键词（勿填写公司机密）", "Optional public search keywords (exclude confidential details)"), disabled=not live)
    if st.button(tr("搜索应用", "Find applications"), type="primary", disabled=not task.strip()):
        weights = dict(WEIGHTS)
        if enterprise:
            weights.update(privacy=10, compatibility=15, cost=10, effect=15)
        with st.spinner(tr("搜索中…", "Searching…")):
            detected, results, errors = recommend(task, owned, live, topics or None, weights, platform, public_query)
        st.session_state.finder_result = (task, detected, results, errors, weights, mode, region, budget, f"{privacy} | OS: {platform} | Existing tools: {owned}")
        if results:
            save(ctx["db_path"], task, results)
    result = st.session_state.get("finder_result")
    if result:
        task_, detected, results, errors, weights, mode_, region_, budget_, privacy_ = result
        st.caption(tr("评分是匹配度与中性估计；实际效果、价格、地区、权限未核实。",
                      "Scores use topical match and neutral estimates. Effectiveness, pricing, region and permissions require verification."))
        if not detected:
            st.info(tr("请选择任务类别或填写公开搜索关键词后重试。", "Select a task category or enter public search keywords."))
        if errors:
            st.warning(tr("实时搜索失败或受限：", "Live search unavailable: ") + ", ".join(errors))
        if detected and not results:
            st.info(tr("没有找到兼容候选。", "No compatible candidates found."))
        if mode_ == tr("完整工作流", "Workflow"):
            for step, app in workflow(detected, results):
                st.write(f"{step} → {app.name if app else '待核实 / unverified'} → {tr('人工确认输出', 'Review output')}")
        show_all = st.checkbox(tr("显示所有候选", "Show all candidates"))
        curated = [app for app in results if not app.evidence.startswith(("GitHub search", "MCP registry"))]
        for app in results if show_all else (curated or results)[:4]:
            with st.container(border=True):
                st.subheader(app.name)
                st.metric(tr("初步评分", "Preliminary score"), score(app, detected, weights)[0])
                if app.existing:
                    st.success(tr("已有软件，优先评估", "Existing software: evaluate first"))
                st.write(app.purpose_zh if zh and app.purpose_zh else app.purpose)
                st.write(f"{app.kind} · {app.platforms} · {app.cost}")
                st.caption(f"{app.evidence} | {app.updated} | {app.license}")
                if app.evidence.startswith(("GitHub search", "MCP registry")):
                    st.caption(tr("待核实：仅检索元数据，实际功能、兼容性、运行及费用仍需验证。", "Unverified: search metadata only; confirm fit, compatibility, operation and pricing."))
                st.link_button(tr("官方入口", "Official site"), app.url)
                st.link_button(tr("官方资料", "Documentation"), app.docs)

with compare:
    if result and results:
        st.dataframe([{"App": a.name, "Score": score(a, detected, weights)[0],
                       **score(a, detected, weights)[1], "Cost": a.cost, "Platform": a.platforms,
                       "Evidence": a.evidence} for a in results], hide_index=True)
        st.caption(tr("50 表示未知维度的中性估计，非实测结果。", "50 is a neutral estimate for unknown dimensions."))
    else:
        st.info(tr("请先搜索应用。", "Search for applications first."))

with install:
    if result and results:
        selected = st.selectbox(tr("选择应用", "Choose application"), results, format_func=lambda app: app.name)
        st.link_button(tr("官方资料", "Official documentation"), selected.docs)
        st.write(selected.connection)
        st.caption(tr("连接状态：未执行验证", "Connection status: untested"))
        constraints = f"\nRegion: {region_}\nBudget: {budget_}\nPrivacy/permissions: {privacy_}"
        for label, prompt in prompts(selected, task_ + constraints).items():
            st.write(label)
            st.code(prompt, language=None)
        if mode_ == tr("完整工作流", "Workflow"):
            stages = "\n".join(f"{step}: {app.name} ({app.docs})" for step, app in workflow(detected, results) if app)
            st.code(f"Task: {task_}\n{stages}\nFor each stage verify official documentation and compatible input/output formats. Use synthetic samples, review outputs manually, and confirm before uploading private data or incurring costs.", language=None)
    else:
        st.info(tr("请先搜索应用。", "Search for applications first."))

with mine:
    st.subheader(tr("历史搜索", "Search history"))
    st.caption(tr("搜索描述保存在当前应用数据库。", "Search descriptions are stored in the current application database."))
    st.dataframe([{"Time": created, "Task": task, "Applications": apps}
                  for created, task, apps in history(ctx["db_path"])], hide_index=True)
