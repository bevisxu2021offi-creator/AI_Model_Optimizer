"""Local application discovery and optional public GitHub search; no model API calls."""
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
import json
import re
import sqlite3
from contextlib import closing
from urllib.parse import quote
from pathlib import Path

import requests

WEIGHTS = dict(match=25, effect=20, cost=15, automation=10, compatibility=10,
               ease=5, privacy=5, region=5, maturity=5)
TOPICS = {
    "sales": ("客户,背调,线索,lead,prospect,customer,company research", "sales intelligence", "Find and research companies"),
    "pdf": ("pdf,文档,询盘,document,ocr", "document parsing", "Extract document data"),
    "excel": ("excel,报价,表格,spreadsheet,quotation", "spreadsheet automation", "Build and check a spreadsheet"),
    "migration": ("钉钉,飞书,dingtalk,feishu,lark,文件迁移", "file migration", "Transfer files and verify access"),
    "revit": ("revit,建筑,bim,建筑设计", "revit automation", "Modify and inspect a building model"),
    "video": ("视频,剪辑,video,editing", "video editing", "Create or edit video"),
    "audio": ("配音,音频,voice,audio,字幕", "speech synthesis", "Generate or process audio"),
    "memory": ("记忆,对话迁移,memory,conversation migration", "llm memory", "Export and rebuild context"),
    "writing": ("写作,翻译,邮件,write,writing,translate,email", "writing assistant", "Draft and review text"),
    "image": ("图片,绘图,image,design", "image generation", "Create and review images"),
    "custom": ("", "", "Complete the custom task"),
}


@dataclass(frozen=True)
class App:
    name: str
    url: str
    docs: str
    topics: tuple[str, ...]
    purpose: str
    kind: str
    cost: str = "Unknown; check official pricing"
    platforms: str = "Check official requirements"
    license: str = "Check license"
    evidence: str = "Official reference; current availability unverified"
    updated: str = "Unknown"
    existing: bool = False
    connection: str = "No verified connection details"
    purpose_zh: str = ""


def catalog():
    rows = json.loads(Path(__file__).with_name("finder_catalog.json").read_text(encoding="utf-8"))
    return [App(**row) for row in rows]


def understand(description):
    text = description.casefold()
    return [key for key, (words, _, _) in TOPICS.items()
            if words and any(word in text for word in words.split(","))]


def discover(topics, public_query=""):
    """Send only public topic terms to GitHub; never send the business description."""
    apps = []
    errors = []
    for topic in topics[:5]:
        try:
            response = requests.get("https://api.github.com/search/repositories",
                                    params={"q": (public_query if topic == "custom" else TOPICS[topic][1]) + " in:name,description archived:false stars:>=50",
                                            "per_page": 5},
                                    timeout=8)
            response.raise_for_status()
            for item in response.json()["items"]:
                description = f"{item.get('full_name', '')} {item.get('description') or ''}".casefold()
                if topic == "migration" and not any(word in description for word in ("dingtalk", "feishu", "lark", "钉钉", "飞书")):
                    continue
                if topic == "memory" and not any(word in description for word in ("memory", "mem0", "context")):
                    continue
                url = item["html_url"]
                if not re.fullmatch(r"https://github\.com/[\w.-]+/[\w.-]+", url):
                    continue
                apps.append(App(item["full_name"], url, url + "#readme", (topic,),
                                item.get("description") or "See repository documentation",
                                "GitHub", license=(item.get("license") or {}).get("spdx_id") or "Unknown",
                                evidence="GitHub search metadata; functional fit and installation unverified",
                                updated=item.get("pushed_at") or "Unknown"))
        except (requests.RequestException, ValueError, KeyError) as error:
            status = getattr(getattr(error, "response", None), "status_code", None)
            errors.append(f"GitHub {topic}: {status or type(error).__name__}")
        try:
            apps.extend(discover_mcp(topic, public_query))
        except (requests.RequestException, ValueError, KeyError) as error:
            errors.append(f"MCP {topic}: {type(error).__name__}")
    return apps, errors


MCP_TERMS = {"sales": "apollo", "pdf": "pdf", "excel": "excel", "migration": "feishu",
             "revit": "revit", "video": "video", "audio": "speech", "memory": "memory",
             "writing": "writing", "image": "image"}


def discover_mcp(topic, public_query=""):
    response = requests.get("https://registry.modelcontextprotocol.io/v0.1/servers",
                            params={"search": public_query if topic == "custom" else MCP_TERMS[topic], "version": "latest", "limit": 5},
                            timeout=8)
    response.raise_for_status()
    apps = []
    for entry in response.json()["servers"]:
        server = entry["server"]
        meta = entry["_meta"]["io.modelcontextprotocol.registry/official"]
        if meta.get("status") != "active":
            continue
        reference = ("https://registry.modelcontextprotocol.io/v0.1/servers/"
                     + quote(server["name"], safe="") + "/versions/latest")
        connection = json.dumps({"remotes": server.get("remotes", []),
                                 "packages": server.get("packages", [])}, ensure_ascii=False)
        apps.append(App(server["name"], reference, reference, (topic,), server["description"],
                        "MCP", evidence="MCP registry metadata; installation and functionality unverified",
                        updated=meta.get("updatedAt", "Unknown"), connection=connection))
    return apps


def score(app, topics, weights=WEIGHTS):
    # Unknown dimensions receive a neutral estimate, clearly labelled in the UI.
    values = {key: 50 for key in weights}
    values["match"] = 100 * len(set(app.topics) & set(topics)) / max(len(topics), 1)
    if app.evidence.startswith(("GitHub search", "MCP registry")):
        values["match"] *= 0.5  # a search hit alone is weak evidence of functional fit
    if app.existing:
        values["cost"] = 75
        values["ease"] = 75
    return round(sum(values[key] * weight for key, weight in weights.items()) / sum(weights.values()), 1), values


def recommend(description, owned="", live=False, selected_topics=None, weights=WEIGHTS, platform="", public_query=""):
    topics = understand(description) if selected_topics is None else selected_topics
    if live and public_query.strip():
        topics = list(dict.fromkeys([*topics, "custom"]))
    topics = [topic for topic in topics if topic != "custom" or (live and public_query.strip())]
    apps = catalog()
    owned_names = {name.strip().casefold() for name in re.split(r"[,，;；\n]", owned)}
    apps = [App(**{**asdict(app), "existing": app.name.casefold() in owned_names}) for app in apps]
    external, errors = discover(topics, public_query.strip()) if live else ([], [])
    unique = {}
    for app in external + apps:
        key = app.url.lower().rstrip("/")
        if key in unique:
            app = App(**{**asdict(app), "topics": tuple(sorted(set(unique[key].topics) | set(app.topics)))})
        unique[key] = app
    candidates = [app for app in unique.values() if set(app.topics) & set(topics)
                  and not (platform and app.platforms == "Windows" and platform != "Windows")]
    return topics, sorted(candidates, key=lambda app: score(app, topics, weights)[0], reverse=True), errors


def workflow(topics, apps):
    stages = []
    for topic in topics:
        candidates = [app for app in apps if topic in app.topics]
        if topic == "migration":
            stages.extend((label, next((app for app in candidates if app.name == name), None))
                          for label, name in (("Export authorized files and access manifest", "DingTalk"),
                                              ("Import files and verify destination permissions", "Feishu")))
        else:
            stages.append((TOPICS[topic][2], candidates[0] if candidates else None))
    return stages


def prompts(app, task):
    source = f"{app.name}: {app.url}\nOfficial reference: {app.docs}\nConnection type: {app.kind}\nDocumented connection information (verify before use): {app.connection}"
    if app.kind == "GitHub":
        install = "Read the official README and current release. Check OS, dependencies, license and resource requirements. Install in an isolated folder using documented commands."
    elif app.kind == "MCP":
        install = "Read the registry metadata and official repository. Verify transport, authentication, environment variables, permissions and tool list. Configure the selected MCP client, run a minimal read-only connection test using synthetic data, and troubleshoot failures from official docs."
    elif app.kind == "API":
        install = "Read the official API docs. Verify base URL, endpoints, HTTP methods, authentication, request/response formats, permissions, limits and pricing. Use <API_KEY> only; never invent endpoints."
    else:
        install = "Open the official reference, locate the official signup/download or installation page, verify platform, price and permissions, then follow documented configuration steps."
    return {label: f"{source}\n{instruction}\nDo not incur charges, upload private data or overwrite files without approval. Mark missing official information as unverified."
                          for label, instruction in {
                              "Install / connect": install,
                              "First use / verify": "Run the smallest documented example using synthetic data; report output, errors and verified connection status.",
                              "Business task": f"Use documented features to complete this task: {task}. Explain inputs, outputs and manual review steps.",
                              "Update / maintain": "Check official release notes, compatibility and pricing. Back up configuration before applying a supported update.",
                              "Disconnect / uninstall": "Follow the official removal instructions, revoke tokens and permissions, export needed data and confirm before deleting files.",
                          }.items()}


def save(db_path, task, apps):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS finder_history (created TEXT, task TEXT, apps TEXT)")
        db.execute("INSERT INTO finder_history VALUES (?, ?, ?)",
                   (datetime.now(timezone.utc).isoformat(), task, json.dumps([a.name for a in apps], ensure_ascii=False)))


def history(db_path):
    with closing(sqlite3.connect(db_path)) as db, db:
        db.execute("CREATE TABLE IF NOT EXISTS finder_history (created TEXT, task TEXT, apps TEXT)")
        return db.execute("SELECT created, task, apps FROM finder_history ORDER BY rowid DESC LIMIT 50").fetchall()
