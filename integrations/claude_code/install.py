"""`run.py hooks install|uninstall claude-code|codex|gemini` (V3.6 C3, C4). Local only, standard library only.

Install shows the lines it will add to the tool's own settings file, writes only after the person says yes, backs
the file up first and merges with hooks already there. Uninstall removes only the entry that runs suggest.py.
Settings structure: https://code.claude.com/docs/en/hooks (UserPromptSubmit takes no matcher),
https://learn.chatgpt.com/docs/hooks (Codex: hooks.json, same shape; a new hook runs only after /hooks trusts it),
https://geminicli.com/docs/hooks/ (Gemini CLI: settings.json, BeforeAgent, timeout in milliseconds).
"""
from datetime import datetime
import json
from pathlib import Path
import shutil
import sys

SCRIPT = Path(__file__).resolve().with_name("suggest.py")
MARK = "integrations/claude_code/suggest.py"
# client: (settings file under the home folder, event, extra fields of the hook entry)
CLIENTS = {"claude-code": (".claude/settings.json", "UserPromptSubmit", {"timeout": 5}),
           "codex": (".codex/hooks.json", "UserPromptSubmit", {"timeout": 5}),
           "gemini": (".gemini/settings.json", "BeforeAgent", {"name": "ai-optimizer", "timeout": 5000})}
NOTES = {"claude-code": "Done. New Claude Code sessions use it.",
         "codex": "Done. In Codex, open /hooks once and trust this hook; Codex skips a hook until you do.",
         "gemini": "Done. New Gemini CLI sessions use it."}


def entry(python=sys.executable, script=SCRIPT, client="claude-code"):
    flag = "" if client == "claude-code" else f" --client {client}"
    return {"type": "command", "command": f'"{python}" -I "{script}"{flag}', **CLIENTS[client][2]}


def ours(hook):
    return MARK in str(hook.get("command", "")).replace("\\", "/")


def with_hook(settings, hook, event="UserPromptSubmit"):
    """A copy of settings with our hook added (once), keeping every other key and hook."""
    result = json.loads(json.dumps(settings))
    groups = result.setdefault("hooks", {}).setdefault(event, [])
    if not any(ours(item) for group in groups for item in group.get("hooks", [])):
        groups.append({"hooks": [hook]})
    return result


def without_hook(settings, event="UserPromptSubmit"):
    """A copy of settings without our hook; groups and events left empty by that are dropped."""
    result = json.loads(json.dumps(settings))
    events = result.get("hooks", {})
    groups = [dict(group, hooks=[item for item in group.get("hooks", []) if not ours(item)])
              for group in events.get(event, [])]
    groups = [group for group in groups if group["hooks"]]
    if groups:
        events[event] = groups
    elif event in events:
        del events[event]
    if "hooks" in result and not result["hooks"]:
        del result["hooks"]
    return result


def _read(path):
    if not path.exists():
        return {}
    data = json.loads(path.read_text(encoding="utf-8"))
    if not isinstance(data, dict):
        raise ValueError(f"{path} is not a JSON object")
    return data


def _write(path, data):
    if path.exists():
        backup = path.with_name(f"{path.name}.aio-backup-{datetime.now():%Y%m%d-%H%M%S}")
        shutil.copy2(path, backup)
        print(f"Backup: {backup}")
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def install(path=None, ask=input, client="claude-code"):
    name, event, _ = CLIENTS[client]
    path = path or Path.home() / name
    current = _read(path)
    planned = with_hook(current, entry(client=client), event)
    if planned == current:
        print("Already installed.")
        return 0
    print(f"These lines will be added to {path} under hooks → {event}:")
    print(json.dumps({"hooks": [entry(client=client)]}, ensure_ascii=False, indent=2))
    print("The hook reads each question on this computer and shows one line when another model of the same "
          "family fits better. It never blocks a question and sends nothing anywhere.")
    if ask("Add them? [y/N] ").strip().lower() not in {"y", "yes"}:
        print("Nothing changed.")
        return 1
    _write(path, planned)
    print(NOTES[client])
    return 0


def uninstall(path=None, client="claude-code"):
    name, event, _ = CLIENTS[client]
    path = path or Path.home() / name
    current = _read(path)
    planned = without_hook(current, event)
    if planned == current:
        print("Not installed: nothing to remove.")
        return 0
    _write(path, planned)
    print("Removed.")
    return 0
