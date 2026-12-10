"""O10: `python run.py uninstall` takes away everything the app added to this computer, and says what is left.

Standard library only: run.py imports it before (and after) .venv exists. Stopping the app and turning off the
background sync stay in run.py, which owns them; this module does the rest, in an order that still works when a
step fails:
    1. the command-line hooks (Claude Code, Codex, Gemini CLI), when this copy has the hook installer;
    2. with "delete data": the saved API keys in the system keychain (needs .venv, so before it goes), then the
       data folder;
    3. .venv and .runtime in this folder;
    4. a list of what only the person can remove (the Chrome extension, this folder, anything kept).
"""
import os
import shutil
import subprocess
import sys
from pathlib import Path

from src.paths import data_dir

ROOT = Path(__file__).resolve().parents[1]
FORGET_KEYS = ("from src.collectors import api_usage\n"
               "from src.benchmarks import artificial_analysis\n"
               "for provider in ('OpenAI', 'Anthropic'):\n"
               "    api_usage.delete_key(provider)\n"
               "artificial_analysis.delete_key()\n")


def choose(keep, delete, ask=input, interactive=None):
    """True to delete the data folder. Without a flag, ask; a script (no terminal) must say which."""
    if keep or delete:
        return bool(delete)
    if not (sys.stdin.isatty() if interactive is None else interactive):
        raise SystemExit("Say what to do with your data: python run.py uninstall --keep-data (or --delete-data)")
    answer = ask(f"Also delete your data (history, ratings, settings) in {data_dir()}? [y/N] ")
    return answer.strip().lower() in ("y", "yes", "是")


def remove_hooks():
    """Returns the tools whose hook was removed; [] when this copy has no hook installer."""
    try:
        from integrations.claude_code import install as hooks
    except ImportError:
        return []
    removed = []
    for client in getattr(hooks, "CLIENTS", {"claude-code": None}):
        try:
            hooks.uninstall(client=client)
            removed.append(client)
        except (OSError, ValueError) as problem:
            print(f"Could not remove the {client} hook: {problem}")
    return removed


def forget_keys(python):
    """Delete the saved keys with the app's own Python (keyring lives in .venv). False when that is not possible."""
    if not python or not Path(python).exists():
        return False
    return subprocess.run([str(python), "-c", FORGET_KEYS], cwd=ROOT, capture_output=True).returncode == 0


def leftovers(delete_data, keys_forgotten):
    left = ["The Chrome extension: open chrome://extensions and click Remove under AI Optimizer.",
            f"This folder: {ROOT}"]
    if not delete_data:
        left.append(f"Your data, kept as you asked: {data_dir()}")
    if not keys_forgotten:
        left.append('Saved API keys, if you added any: in your system keychain under "AI Optimizer" and '
                    '"ai-optimizer-artificial-analysis".')
    return left


def finish(delete_data, python, venv):
    remove_hooks()
    forgotten = forget_keys(python) if delete_data else False
    if delete_data:
        shutil.rmtree(data_dir(), ignore_errors=True)
        elsewhere = os.environ.get("ROUTER_HISTORY_PATH")  # a history file kept outside the data folder
        for suffix in ("", "-wal", "-shm", "-journal") if elsewhere else ():
            Path(f"{Path(elsewhere).expanduser()}{suffix}").unlink(missing_ok=True)
    shutil.rmtree(venv, ignore_errors=True)
    shutil.rmtree(ROOT / ".runtime", ignore_errors=True)
    print("AI Optimizer is removed from this computer. What is left for you to remove by hand:")
    for item in leftovers(delete_data, forgotten):
        print(f"  - {item}")
    return 0
