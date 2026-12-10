"""C1-C3 (V3.6 section 2B): the Claude Code hook, with simulated hook input in a temporary home folder.

Four cases from the acceptance list: a simple question, a hard one, an error, and no readable current model.
The hook runs isolated (python -I) with a clean environment, as Claude Code would start it.
"""
import json
import os
from pathlib import Path
import subprocess
import sys

import pytest

from integrations.claude_code import install as hook

ROOT = Path(__file__).resolve().parents[1]


def run(home, payload, model=None, project=None):
    if project is None:
        project = home / "project"
        project.mkdir(exist_ok=True)
    if model:
        (home / ".claude").mkdir(exist_ok=True)
        (home / ".claude/settings.json").write_text(json.dumps({"model": model}))
    env = {"HOME": str(home), "PATH": os.environ.get("PATH", "")}
    data = payload if isinstance(payload, str) else json.dumps({**payload, "cwd": str(project)})
    reply = subprocess.run([sys.executable, "-I", str(ROOT / "integrations/claude_code/suggest.py")], input=data,
                           capture_output=True, text=True, env=env, timeout=20)
    return reply.returncode, reply.stdout, reply.stderr


def test_a_simple_question_on_opus_suggests_a_lighter_model(tmp_path):
    code, out, _ = run(tmp_path, {"prompt": "把“你好”翻译成英文"}, model="opus")
    message = json.loads(out)
    assert code == 0 and set(message) == {"systemMessage"}   # never plain stdout, never additionalContext
    assert "现在是 Opus" in message["systemMessage"] and "/model haiku" in message["systemMessage"]


def test_a_hard_question_on_opus_shows_nothing(tmp_path):
    assert run(tmp_path, {"prompt": "帮我调试一个 Python 多线程死锁问题"}, model="claude-opus-5-5") == (0, "", "")


@pytest.mark.parametrize("payload", ["not json", "[]", json.dumps({"prompt": 5}), ""])
def test_an_error_exits_quietly_and_never_blocks(tmp_path, payload):
    code, out, err = run(tmp_path, payload, model="opus")
    assert (code, out, err) == (0, "", "")


def test_without_a_readable_model_it_only_names_a_tier(tmp_path):
    code, out, _ = run(tmp_path, {"prompt": "Rename this variable to snake_case"})
    message = json.loads(out)["systemMessage"]
    assert code == 0 and message.startswith("Tip: this one suits") and "now" not in message


def test_the_project_setting_wins_over_the_user_setting(tmp_path):
    project = tmp_path / "repo"
    (project / ".claude").mkdir(parents=True)
    (project / ".claude/settings.json").write_text(json.dumps({"model": "haiku"}))
    code, out, _ = run(tmp_path, {"prompt": "把“你好”翻译成英文"}, model="opus", project=project)
    assert (code, out) == (0, "")   # Haiku is open and is the pick


def test_install_asks_backs_up_merges_and_uninstall_removes_only_ours(tmp_path, capsys):
    settings = tmp_path / ".claude/settings.json"
    settings.parent.mkdir()
    other = {"type": "command", "command": "echo other"}
    original = {"model": "opus", "hooks": {"UserPromptSubmit": [{"hooks": [other]}], "Stop": [{"hooks": [other]}]}}
    settings.write_text(json.dumps(original))

    assert hook.install(settings, ask=lambda _: "n") == 1
    assert json.loads(settings.read_text()) == original
    assert "suggest.py" in capsys.readouterr().out   # the lines were shown before asking

    assert hook.install(settings, ask=lambda _: "y") == 0
    saved = json.loads(settings.read_text())
    groups = saved["hooks"]["UserPromptSubmit"]
    assert groups[0] == {"hooks": [other]} and hook.ours(groups[1]["hooks"][0]) and saved["model"] == "opus"
    assert len(list(tmp_path.glob(".claude/settings.json.aio-backup-*"))) == 1
    assert hook.install(settings, ask=lambda _: pytest.fail("asked twice")) == 0   # already there

    assert hook.uninstall(settings) == 0
    assert json.loads(settings.read_text()) == original


def test_uninstall_without_a_settings_file_changes_nothing(tmp_path):
    assert hook.uninstall(tmp_path / "missing.json") == 0
    assert not (tmp_path / "missing.json").exists()


def run_cli(home, client, payload):
    env = {"HOME": str(home), "PATH": os.environ.get("PATH", "")}
    reply = subprocess.run([sys.executable, "-I", str(ROOT / "integrations/claude_code/suggest.py"), "--client", client],
                           input=json.dumps({**payload, "cwd": str(home)}), capture_output=True, text=True, env=env,
                           timeout=20)
    return reply.returncode, reply.stdout, reply.stderr


def test_codex_reads_the_model_from_its_hook_input(tmp_path):
    """C4: Codex's UserPromptSubmit input carries `model`; the line names catalog names and the /model picker."""
    code, out, err = run_cli(tmp_path, "codex", {"prompt": "把“你好”翻译成英文", "model": "gpt-5.6-sol"})
    assert (code, err) == (0, "")
    if out:   # silent when the evidence cannot order the two
        message = json.loads(out)
        assert set(message) == {"systemMessage"} and "/model" in message["systemMessage"]
        assert "gpt-5.6-sol" not in message["systemMessage"]   # names, not IDs


def test_gemini_reads_its_settings_and_prints_only_json(tmp_path):
    """C4: Gemini CLI's BeforeAgent input has no model; ~/.gemini/settings.json model.name is used."""
    (tmp_path / ".gemini").mkdir()
    (tmp_path / ".gemini/settings.json").write_text(json.dumps({"model": {"name": "gemini-4-neon"}}))
    code, out, err = run_cli(tmp_path, "gemini", {"prompt": "Rename this variable to snake_case"})
    assert (code, err) == (0, "")
    assert out == "" or set(json.loads(out)) == {"systemMessage"}   # Gemini CLI accepts one JSON object only


@pytest.mark.parametrize("client,file,event", [("codex", ".codex/hooks.json", "UserPromptSubmit"),
                                                ("gemini", ".gemini/settings.json", "BeforeAgent")])
def test_install_writes_each_tools_own_file(tmp_path, client, file, event):
    path = tmp_path / file
    assert hook.install(path, ask=lambda _: "y", client=client) == 0
    entry = json.loads(path.read_text())["hooks"][event][0]["hooks"][0]
    assert hook.ours(entry) and entry["command"].endswith(f"--client {client}")
    assert hook.uninstall(path, client=client) == 0 and json.loads(path.read_text()) == {}
