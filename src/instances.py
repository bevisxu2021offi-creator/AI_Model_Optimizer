"""Find and stop an older AI Optimizer install that still holds our ports (standard library only).

After an update into a new folder, the old version often keeps running: it holds the app port and the
Chrome bridge port, so the new version shows "port busy" and the extension keeps talking to the old one.
A process counts as an older install when its command line runs an `app.py` whose folder also has
`run.py` and `src/collectors/browser_bridge.py`, and that folder is not this one. Anything else holding a
port is never touched.
"""
import os
from pathlib import Path
import re
import signal
import socket
import subprocess
import time

ROOT = Path(__file__).resolve().parents[1]
WINDOWS = os.name == "nt"


def command_line(pid):
    try:
        if WINDOWS:
            out = subprocess.run(["powershell", "-NoProfile", "-Command",
                                  f"(Get-CimInstance Win32_Process -Filter 'ProcessId={int(pid)}').CommandLine"],
                                 capture_output=True, text=True, timeout=15)
        else:
            out = subprocess.run(["ps", "-p", str(int(pid)), "-o", "command="], capture_output=True, text=True,
                                 timeout=15)
        return out.stdout.strip()
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return ""


def pid_on_port(port):
    """PID of the process listening on 127.0.0.1:port, or None."""
    try:
        if WINDOWS:
            out = subprocess.run(["netstat", "-ano", "-p", "tcp"], capture_output=True, text=True, timeout=15).stdout
            for line in out.splitlines():
                fields = line.split()
                if len(fields) >= 5 and fields[3].upper() == "LISTENING" and fields[1].endswith(f":{port}"):
                    return int(fields[4])
            return None
        out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True,
                             timeout=15).stdout.split()
        return int(out[0]) if out else None
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def install_folder(line):
    """The AI Optimizer folder whose app.py this command line runs, or None."""
    for match in re.finditer(r"(\S+)[\\/]app\.py\b", line):
        folder = Path(match.group(1).strip("'\""))
        if (folder / "run.py").exists() and (folder / "src/collectors/browser_bridge.py").exists():
            return folder.resolve()
    return None


def port_free(port):
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
        probe.settimeout(0.5)
        return probe.connect_ex(("127.0.0.1", port)) != 0


def stop_older(port, wait=10.0):
    """Stop an older install (another folder) listening on port. Returns its folder, or None if none was."""
    pid = pid_on_port(port)
    if not pid or pid == os.getpid():
        return None
    folder = install_folder(command_line(pid))
    if folder is None or folder == ROOT.resolve():
        return None
    if WINDOWS:
        subprocess.run(["taskkill", "/PID", str(pid), "/T", "/F"], capture_output=True)
    else:
        try:
            os.kill(pid, signal.SIGTERM)
        except ProcessLookupError:
            pass
    deadline = time.time() + wait
    while time.time() < deadline and not port_free(port):
        time.sleep(0.1)
    if not port_free(port) and not WINDOWS:
        try:
            os.kill(pid, signal.SIGKILL)
        except ProcessLookupError:
            pass
        time.sleep(0.5)
    return str(folder)
