#!/usr/bin/env python3
"""Cross-platform launcher for AI Optimizer.

    python run.py install [--no-start] [--foreground] [--no-open]
    python run.py start [--foreground] [--no-open]
    python run.py demo [--foreground] [--no-open]
    python run.py stop [--demo]
    python run.py sync enable|disable
    python run.py catalog update|apply|rollback|status
    python run.py uninstall --keep-data|--delete-data

Only the standard library is used, so this runs under any Python 3.9+ before .venv exists.
The environment it creates needs Python 3.12 or later.
"""
import argparse
import os
import plistlib
import shutil
import signal
import socket
import subprocess
import sys
import time
import urllib.request
import tempfile
import webbrowser
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from src.config import APP_PORT, DEMO_PORT  # noqa: E402
from src.instances import command_line, stop_older  # noqa: E402
from src.paths import history_path  # noqa: E402

VENV = ROOT / ".venv"
WINDOWS = os.name == "nt"
MIN_PYTHON = (3, 12)
SYNC_LABEL = "local.ai-optimizer.sync"
SYNC_PLIST = Path.home() / "Library/LaunchAgents" / f"{SYNC_LABEL}.plist"


def say(message):
    try:
        print(message, flush=True)
    except UnicodeEncodeError:  # a legacy Windows console code page cannot show Chinese; keep the English part
        encoding = sys.stdout.encoding or "ascii"
        print(message.encode(encoding, "replace").decode(encoding), flush=True)


def venv_python(venv=VENV):
    return venv / ("Scripts/python.exe" if WINDOWS else "bin/python")


def venv_healthy(venv=VENV):
    python = venv_python(venv)
    if not python.exists():
        return False
    try:
        return subprocess.run([str(python), "-c", "import streamlit"], cwd=ROOT,
                              stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120).returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        return False


def _version(executable):
    try:
        out = subprocess.run([executable, "-c", "import sys; print(*sys.version_info[:2])"],
                             capture_output=True, text=True, timeout=30)
        return tuple(map(int, out.stdout.split())) if out.returncode == 0 else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def base_python():
    """Pick an interpreter for the new environment: ROUTER_PYTHON, this one, or python3.1x on PATH."""
    explicit = os.environ.get("ROUTER_PYTHON")
    candidates = [explicit] if explicit else [sys.executable, *(shutil.which(f"python3.{minor}") for minor in (14, 13, 12)),
                                              shutil.which("python3"), shutil.which("python")]
    for candidate in filter(None, candidates):
        version = _version(candidate)
        if version and version >= MIN_PYTHON:
            return candidate
    hint = "set ROUTER_PYTHON to its executable" if not explicit else f"ROUTER_PYTHON={explicit} is too old or missing"
    raise SystemExit(f"Python {MIN_PYTHON[0]}.{MIN_PYTHON[1]} or later is required. "
                     f"Install it from https://www.python.org/downloads/ or {hint}.")


def install(start=True, open_browser=True, foreground=False):
    python = base_python()
    say(f"Creating {VENV} with {python}")
    subprocess.run([python, "-m", "venv", str(VENV)], check=True)
    subprocess.run([str(venv_python()), "-m", "pip", "install", "-r", str(ROOT / "requirements.txt")], check=True)
    subprocess.run([str(venv_python()), "-c",
                    "from src.collectors.base import database\nfrom src.paths import history_path\n"
                    "path = history_path()\nwith database(path):\n    pass\nprint(f'History database: {path}')"],
                   cwd=ROOT, check=True)
    # V3.4 P6: install the multilingual matching model now (bundle, then Hugging Face / ModelScope / mirror),
    # not on the first Chinese question. A failure does not stop the install: Settings has a one-click retry.
    say("Installing the multilingual matching model (about 250 MB; skipped if already here)...")
    if subprocess.run([str(venv_python()), "-m", "src.ml.embedding_install", "install"], cwd=ROOT).returncode:
        say("The app works without it; Chinese questions show lower confidence until it is installed.")
    if start:
        return run_server(demo=False, foreground=foreground, open_browser=open_browser)
    return 0


def ensure_venv():
    if os.environ.get("ROUTER_RUNTIME_PYTHON"):
        return Path(os.environ["ROUTER_RUNTIME_PYTHON"])
    if not venv_healthy():
        # A moved or copied project folder leaves .venv pointing at its old location.
        say(f"The Python environment in {VENV} is missing or broken. Rebuilding it...")
        shutil.rmtree(VENV, ignore_errors=True)
        install(start=False)
    return venv_python()


def runtime_dir(demo):
    path = ROOT / ".runtime" / ("demo-server" if demo else "")
    path.mkdir(parents=True, exist_ok=True)
    if not WINDOWS:
        os.chmod(path, 0o700)
    return path


def port_in_use(port, host="127.0.0.1"):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.5)
        return probe.connect_ex((host, port)) == 0


def healthy(port):
    try:
        with urllib.request.urlopen(f"http://127.0.0.1:{port}/_stcore/health", timeout=1) as response:
            return response.status == 200
    except OSError:
        return False


def replace_older(port):
    """Stop an older AI Optimizer from another folder that holds port. Returns that folder, or None."""
    return stop_older(port)


def ours(pid):
    line = command_line(pid)
    return "streamlit" in line and str(ROOT / "app.py") in line


def read_pid(runtime, port=None):
    """server.pid holds "PID PORT". With port given, only return the PID recorded for that port."""
    try:
        fields = (runtime / "server.pid").read_text().split()
    except OSError:
        return None
    if not fields or not fields[0].isdigit():
        return None
    if port is not None and fields[1:2] != [str(port)]:
        return None
    return int(fields[0])


def kill(pid):
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass


def stale_sync_warning():
    """C6: the LaunchAgent stores absolute paths. Warn if they no longer exist."""
    if sys.platform != "darwin" or not SYNC_PLIST.exists():
        return None
    try:
        with SYNC_PLIST.open("rb") as file:
            job = plistlib.load(file)
    except (OSError, plistlib.InvalidFileException):
        return None
    missing = [path for path in (job.get("ProgramArguments", [""])[0], job.get("WorkingDirectory", ""))
               if path and not Path(path).exists()]
    if missing or job.get("WorkingDirectory") != str(ROOT):
        return ("Background sync points to a different or missing project folder. "
                "Run `python run.py sync enable` from this folder to re-enable it.")
    return None


def _lock(runtime):
    lock = runtime / "start.lock"
    try:
        if lock.exists() and time.time() - lock.stat().st_mtime > 300:
            lock.rmdir()  # left over from a crashed start
        lock.mkdir()
    except OSError:
        raise SystemExit("Another start operation is active.")
    return lock


def run_server(demo, foreground=False, open_browser=True):
    if demo and not (ROOT / "models/trained/routerbench_v3.npz").exists():
        raise SystemExit("Offline model snapshot is missing.")
    python = ensure_venv()
    port_text = os.environ.get("ROUTER_PORT", str(DEMO_PORT if demo else APP_PORT))
    if not port_text.isdigit() or not 0 < int(port_text) < 65536:
        raise SystemExit("Invalid ROUTER_PORT.")
    port = int(port_text)
    open_browser = open_browser and os.environ.get("ROUTER_NO_OPEN") != "1"
    url = f"http://127.0.0.1:{port}"
    runtime = runtime_dir(demo)
    warning = stale_sync_warning()
    if warning:
        say(warning)
    lock = _lock(runtime)
    try:
        if port_in_use(port):
            pid = read_pid(runtime, port)
            if pid and ours(pid) and healthy(port):
                if open_browser:
                    webbrowser.open(url)
                say(f"AI Optimizer is already running at {url}")
                return 0
            older = replace_older(port)  # an older version left running from another folder
            if older:
                say(f"Stopped the older AI Optimizer running from {older}.")
            if port_in_use(port):
                raise SystemExit(f"Port {port} is in use. Set ROUTER_PORT to a free port.")
        env = dict(os.environ, ROUTER_DEMO="1" if demo else os.environ.get("ROUTER_DEMO", "0"))
        command = [str(python), "-m", "streamlit", "run", str(ROOT / "app.py"), "--server.address", "127.0.0.1",
                   "--server.port", str(port), "--server.headless", "true", "--browser.gatherUsageStats", "false",
                   # No hot reload for users: the polling watcher's threads held up shutdown by 20 s or more.
                   "--server.fileWatcherType", "none"]
        detach = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP | subprocess.DETACHED_PROCESS}
                  if WINDOWS else {"start_new_session": True})
        log = (runtime / "server.log").open("wb")
        process = subprocess.Popen(command, cwd=ROOT, env=env, stdin=subprocess.DEVNULL,
                                   stdout=log, stderr=subprocess.STDOUT, **detach)
        (runtime / "server.pid").write_text(f"{process.pid} {port}")
        for _ in range(150):  # up to 30 s
            if healthy(port) or process.poll() is not None:
                break
            time.sleep(0.2)
        if not healthy(port):
            kill(process.pid)
            (runtime / "server.pid").unlink(missing_ok=True)
            raise SystemExit(f"Startup failed. See {runtime / 'server.log'}.")
        if open_browser:
            webbrowser.open(url)
        say(f"AI Optimizer is running at {url}")
    finally:
        lock.rmdir()
    if foreground:
        say("请保持此窗口打开，按 Ctrl-C 停止。 Keep this window open. Press Ctrl-C to stop.")
        def stop_child(*_):
            kill(process.pid)
            raise SystemExit(0)
        for name in ("SIGINT", "SIGTERM", "SIGHUP"):
            if hasattr(signal, name):
                signal.signal(getattr(signal, name), stop_child)
        process.wait()
    return 0


# ------------------------------------------------------------------------------------------------- update
UPDATE_URL = os.environ.get("ROUTER_UPDATE_URL",
                            "https://github.com/bevisxu2021offi-creator/AI_Model_Optimizer/archive/refs/heads/main.zip")
# Never overwritten by an update: your environment, data, keys and downloaded models.
KEEP = (".venv", ".runtime", ".git", "keys", "models/embeddings", "models/embedding-model.zip",
        "experiments/v3_3/cache", "data/raw",
        "data/processed", "data/catalog/pending", "data/catalog/applied", "data/catalog/active.json")
KEEP_SUFFIXES = (".sqlite", ".sqlite-wal", ".sqlite-shm", ".pem")


def _kept(relative):
    text = relative.as_posix()
    return text.endswith(KEEP_SUFFIXES) or any(text == keep or text.startswith(keep + "/") for keep in KEEP)


def apply_archive(archive, root):
    """Copy a GitHub source ZIP over root, file by file, skipping KEEP. Returns {"requirements": changed}."""
    root = Path(root).resolve()
    before = (root / "requirements.txt").read_bytes() if (root / "requirements.txt").exists() else None
    with zipfile.ZipFile(archive) as source:
        for info in source.infolist():
            parts = Path(info.filename).parts[1:]  # drop the "<repo>-<branch>/" folder
            if not parts or info.is_dir():
                continue
            relative = Path(*parts)
            target = (root / relative).resolve()
            if root not in target.parents:
                raise SystemExit(f"The update archive has an unsafe path: {info.filename}")
            if _kept(relative):
                continue
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(source.read(info))
    after = (root / "requirements.txt").read_bytes() if (root / "requirements.txt").exists() else None
    return {"requirements": before != after}


def update_code(root):
    """git pull --ff-only in a git checkout, otherwise download and apply UPDATE_URL."""
    root = Path(root)
    before = (root / "requirements.txt").read_bytes() if (root / "requirements.txt").exists() else None
    if (root / ".git").exists():
        result = subprocess.run(["git", "pull", "--ff-only", "-q"], cwd=root, capture_output=True, text=True)
        if result.returncode:
            raise SystemExit("Could not update with git (local changes or a diverged branch?):\n"
                             + result.stderr.strip())
        after = (root / "requirements.txt").read_bytes() if (root / "requirements.txt").exists() else None
        return {"requirements": before != after}
    with tempfile.TemporaryDirectory() as folder:
        archive = Path(folder) / "update.zip"
        say(f"Downloading {UPDATE_URL}")
        try:
            urllib.request.urlretrieve(UPDATE_URL, archive)
        except OSError as error:
            raise SystemExit(f"Could not download the update: {error}")
        return apply_archive(archive, root)


def update(start=True, open_browser=True):
    """Update this folder in place: stop the app, update the code, reinstall packages only if they changed,
    start again. The extension in extensions/chrome reloads itself when it sees the new version, keeping its
    connection, so nothing has to be downloaded or paired again."""
    stop(False)
    changed = update_code(ROOT)
    if changed["requirements"] and venv_healthy():
        say("Package list changed: installing the new packages...")
        subprocess.run([str(venv_python()), "-m", "pip", "install", "-q", "-r", str(ROOT / "requirements.txt")],
                       check=True)
    say("Updated. The Chrome extension reloads itself the next time you open it; no need to reinstall or reconnect.")
    return run_server(False, False, open_browser) if start else 0


def stop(demo):
    runtime = ROOT / ".runtime" / ("demo-server" if demo else "")
    pid = read_pid(runtime)
    if pid and ours(pid):
        kill(pid)
    (runtime / "server.pid").unlink(missing_ok=True)
    return 0


def sync_job(python, root, database):
    return {"Label": SYNC_LABEL, "ProgramArguments": [str(python), "-m", "src.collectors"],
            "WorkingDirectory": str(root), "StartInterval": 300, "RunAtLoad": True,
            "EnvironmentVariables": {"ROUTER_HISTORY_PATH": str(database)}}


CRON_MARK = "# ai-optimizer-sync"
SYSTEMD_UNIT = "ai-optimizer-sync"
WINDOWS_TASK = "AI Optimizer sync"


def sync_plan(platform, python, root, database, runtime, systemd=None, home=None):
    """Files to write and commands to run for background sync on Windows (Task Scheduler) and Linux
    (systemd user timer, or cron when there is no systemd). Every 5 minutes, like the macOS launch agent.
    Built here and tested on macOS; not run on a real Windows or Linux machine (未验证)."""
    home = Path(home) if home else Path.home()
    if platform == "win32":
        script = Path(runtime) / "sync.cmd"
        text = (f'@echo off\r\ncd /d "{root}"\r\nset "ROUTER_HISTORY_PATH={database}"\r\n'
                f'"{python}" -m src.collectors\r\n')
        return {"files": [(script, text)], "cron": None,
                "enable": [["schtasks", "/Create", "/SC", "MINUTE", "/MO", "5", "/TN", WINDOWS_TASK,
                            "/TR", f'"{script}"', "/F"]],
                "disable": [["schtasks", "/Delete", "/TN", WINDOWS_TASK, "/F"]]}
    if not platform.startswith("linux"):
        raise ValueError(platform)
    if systemd is None:
        systemd = shutil.which("systemctl") is not None
    if not systemd:
        return {"files": [], "enable": [], "disable": [],
                "cron": f'*/5 * * * * cd "{root}" && ROUTER_HISTORY_PATH="{database}" "{python}" -m src.collectors '
                        f"{CRON_MARK}"}
    folder = home / ".config/systemd/user"
    service = ("[Unit]\nDescription=AI Optimizer: sync enabled local sources\n\n[Service]\nType=oneshot\n"
               f"WorkingDirectory={root}\nEnvironment=ROUTER_HISTORY_PATH={database}\n"
               f"ExecStart={python} -m src.collectors\n")
    timer = ("[Unit]\nDescription=Run AI Optimizer sync every 5 minutes\n\n[Timer]\nOnBootSec=1min\n"
             "OnUnitActiveSec=5min\n\n[Install]\nWantedBy=timers.target\n")
    return {"files": [(folder / f"{SYSTEMD_UNIT}.service", service), (folder / f"{SYSTEMD_UNIT}.timer", timer)],
            "cron": None,
            "enable": [["systemctl", "--user", "daemon-reload"],
                       ["systemctl", "--user", "enable", "--now", f"{SYSTEMD_UNIT}.timer"]],
            "disable": [["systemctl", "--user", "disable", "--now", f"{SYSTEMD_UNIT}.timer"]]}


def with_cron_line(table, line):
    """The crontab without our old line, plus line (None removes it)."""
    kept = [row for row in table.splitlines() if CRON_MARK not in row]
    return "\n".join(kept + ([line] if line else [])) + "\n" if kept or line else ""


def _crontab(line):
    current = subprocess.run(["crontab", "-l"], capture_output=True, text=True)
    table = current.stdout if current.returncode == 0 else ""
    subprocess.run(["crontab", "-"], input=with_cron_line(table, line), text=True, check=True)


def sync(action):
    if sys.platform not in {"darwin", "win32"} and not sys.platform.startswith("linux"):
        if action == "enable":
            raise SystemExit("Background sync is not available on this system. Use Settings → Sync instead.")
        return 0
    if sys.platform != "darwin":
        if action == "enable" and not venv_healthy():
            raise SystemExit("Install first: python run.py install")
        plan = sync_plan(sys.platform, venv_python(), ROOT, history_path().resolve(), ROOT / ".runtime")
        if action == "enable":
            for path, text in plan["files"]:
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_text(text)
            for command in plan["enable"]:
                subprocess.run(command, check=True, capture_output=True)
            if plan["cron"]:
                _crontab(plan["cron"])
        else:
            for command in plan["disable"]:
                subprocess.run(command, capture_output=True)
            for path, _ in plan["files"]:
                path.unlink(missing_ok=True)
            if plan["cron"] is not None or (sys.platform.startswith("linux") and shutil.which("crontab")):
                _crontab(None)
        return 0
    uid = os.getuid()
    if action == "enable":
        if not venv_healthy():
            raise SystemExit("Install first: python run.py install")
        SYNC_PLIST.parent.mkdir(parents=True, exist_ok=True)
        with SYNC_PLIST.open("wb") as file:
            plistlib.dump(sync_job(venv_python(), ROOT, history_path().resolve()), file)
        subprocess.run(["launchctl", "bootout", f"gui/{uid}/{SYNC_LABEL}"], capture_output=True)
        subprocess.run(["launchctl", "bootstrap", f"gui/{uid}", str(SYNC_PLIST)], check=True)
    elif SYNC_PLIST.exists():
        subprocess.run(["launchctl", "bootout", f"gui/{uid}/{SYNC_LABEL}"], capture_output=True)
        SYNC_PLIST.unlink()
    return 0


def venv_command(module, arguments):
    """Runs src.catalog.update or src.ml.embedding_install inside .venv (they need the installed dependencies)."""
    python = venv_python()
    if not python.exists():
        say("Run `python run.py install` first.")
        return 1
    return subprocess.call([str(python), "-m", module, *(arguments or ["status"])], cwd=ROOT)


def hooks(action, tool=None):
    from integrations.claude_code import install as hook
    if action == "install":
        return hook.install(client=tool)
    return max(hook.uninstall(client=name) for name in ([tool] if tool else hook.CLIENTS))


def uninstall(delete_data):
    stop(False)
    stop(True)
    sync("disable")
    hooks("uninstall")
    shutil.rmtree(VENV, ignore_errors=True)
    shutil.rmtree(ROOT / ".runtime", ignore_errors=True)
    if delete_data:
        database = history_path()
        for suffix in ("", "-wal", "-shm", "-journal"):
            Path(f"{database}{suffix}").unlink(missing_ok=True)
    say("Local runtime removed.")
    return 0


def main(argv=None):
    parser = argparse.ArgumentParser(description="Install, start and manage AI Optimizer.")
    commands = parser.add_subparsers(dest="command", required=True)
    install_cmd = commands.add_parser("install", help="create .venv, install dependencies and start the app")
    install_cmd.add_argument("--no-start", action="store_true")
    install_cmd.add_argument("--no-open", action="store_true")
    install_cmd.add_argument("--foreground", action="store_true", help="after installing, keep running until Ctrl-C")
    for name in ("start", "demo"):
        command = commands.add_parser(name, help=f"start the {'offline demo' if name == 'demo' else 'app'}")
        command.add_argument("--foreground", action="store_true", help="keep running until Ctrl-C")
        command.add_argument("--no-open", action="store_true", help="do not open a browser tab")
    commands.add_parser("stop", help="stop the app").add_argument("--demo", action="store_true")
    upgrade = commands.add_parser("update", help="update this folder in place (keeps your data and connection)")
    upgrade.add_argument("--no-start", action="store_true")
    upgrade.add_argument("--no-open", action="store_true")
    commands.add_parser("sync", help="macOS background log sync").add_argument("action", choices=["enable", "disable"])
    catalog = commands.add_parser("catalog", help="model catalog: update, apply, rollback, status")
    catalog.add_argument("action", nargs=argparse.REMAINDER)
    models = commands.add_parser("embeddings", help="multilingual matching model: install, pack, status")
    models.add_argument("action", nargs=argparse.REMAINDER)
    hook = commands.add_parser("hooks", help="suggestion hook for Claude Code, Codex or Gemini CLI")
    hook.add_argument("action", choices=["install", "uninstall"])
    hook.add_argument("tool", choices=["claude-code", "codex", "gemini"])
    remove = commands.add_parser("uninstall", help="remove .venv and runtime files")
    choice = remove.add_mutually_exclusive_group(required=True)
    choice.add_argument("--keep-data", action="store_true")
    choice.add_argument("--delete-data", action="store_true")
    args = parser.parse_args(argv)
    os.chdir(ROOT)
    foreground = getattr(args, "foreground", False) or os.environ.get("ROUTER_FOREGROUND") == "1"
    if args.command == "install":
        return install(start=not args.no_start, open_browser=not args.no_open, foreground=foreground)
    if args.command in ("start", "demo"):
        return run_server(args.command == "demo", foreground, not args.no_open)
    if args.command == "stop":
        return stop(args.demo)
    if args.command == "update":
        return update(start=not args.no_start, open_browser=not args.no_open)
    if args.command == "sync":
        return sync(args.action)
    if args.command in ("catalog", "embeddings"):
        module = "src.catalog.update" if args.command == "catalog" else "src.ml.embedding_install"
        return venv_command(module, args.action)
    if args.command == "hooks":
        return hooks(args.action, args.tool)
    return uninstall(args.delete_data)


if __name__ == "__main__":
    sys.exit(main())
