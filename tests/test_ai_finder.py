from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from src.ai_finder import history, prompts, recommend, save, score, workflow

CASES = [
    ("海外客户搜索和客户背调", "Apollo"),
    ("PDF 询盘处理及 Excel 报价", "Docling"),
    ("钉钉文件整理与飞书迁移", "Feishu"),
    ("AI 建筑设计与 Revit 工具", "pyRevit"),
    ("AI 视频生成及配音剪辑", "Piper"),
    ("跨 AI 平台记忆迁移", "Mem0"),
    ("个人用户需要写作和翻译", "LanguageTool"),
]


@pytest.mark.parametrize("task,expected", CASES)
def test_scenarios(task, expected):
    topics, apps, errors = recommend(task)
    assert not errors
    assert expected in {a.name for a in apps}
    assert len({a.url for a in apps}) == len(apps)
    assert all(set(a.topics) & set(topics) for a in apps)
    assert all(0 <= score(a, topics)[0] <= 100 for a in apps)
    assert all(a is not None for _, a in workflow(topics, apps))
    for app in apps:
        assert len(prompts(app, task)) == 5
        assert all(app.url in prompt for prompt in prompts(app, task).values())


def test_existing_and_platform():
    _, apps, _ = recommend("PDF 和 Excel 报价", owned="Microsoft Excel")
    assert apps[0].name == "Microsoft Excel"
    _, apps, _ = recommend("Revit", platform="macOS")
    assert not apps


def test_history(tmp_path):
    db = tmp_path / "history.sqlite"
    _, apps, _ = recommend("PDF")
    save(db, "PDF", apps)
    assert history(db)[0][1] == "PDF"


def test_finder_page(monkeypatch, tmp_path):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "history.sqlite"))
    monkeypatch.setenv("ROUTER_HOSTED", "1")
    at = AppTest.from_file(str(Path(__file__).resolve().parents[1] / "app.py"), default_timeout=120)
    at.run()
    at.switch_page("views/finder.py").run()
    assert not at.exception
    at.text_area[0].set_value("PDF Excel quotation")
    next(c for c in at.checkbox if c.label.startswith("Live GitHub")).uncheck().run()
    next(b for b in at.button if b.label == "Find applications").click()
    at.run()
    assert not at.exception
    assert any(m.value == "Docling" for m in at.subheader)


def test_live_mcp_metadata_and_private_input(monkeypatch):
    import src.ai_finder as finder

    queries = []

    class Response:
        def raise_for_status(self):
            pass

        def json(self):
            return {"items": [], "servers": [{
                "server": {"name": "test/revit", "description": "Revit tools",
                           "remotes": [{"type": "streamable-http", "url": "https://example.org/mcp"}]},
                "_meta": {"io.modelcontextprotocol.registry/official": {"status": "active"}}
            }]}

    def get(url, **kwargs):
        queries.append((url, kwargs["params"]))
        return Response()

    monkeypatch.setattr(finder.requests, "get", get)
    _, apps, errors = recommend("Revit confidential customer ABC", live=True)
    assert not errors
    assert any(a.kind == "MCP" and "streamable-http" in a.connection for a in apps)
    assert all("confidential" not in str(query) for query in queries)
