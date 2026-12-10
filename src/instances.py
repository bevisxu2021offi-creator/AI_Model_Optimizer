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
import sys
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
            out = subprocess.run(["ps", "-ww", "-p", str(int(pid)), "-o", "command="], capture_output=True, text=True,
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
        if sys.platform.startswith("linux"):  # /proc always answers for our own processes; lsof may be missing
            found = proc_listener(port)
            if found:
                return found
        out = subprocess.run(["lsof", "-nP", f"-iTCP:{port}", "-sTCP:LISTEN", "-t"], capture_output=True, text=True,
                             timeout=15).stdout.split()
        return int(out[0]) if out else None
    except FileNotFoundError:  # lsof is not installed on many Linux systems
        return proc_listener(port)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        return None


def proc_listener(port, proc=Path("/proc")):
    """Linux without lsof: the listening socket's inode from /proc/net/tcp*, then the PID whose fd points at it."""
    inodes = set()
    for table in ("tcp", "tcp6"):
        try:
            lines = (proc / "net" / table).read_text(encoding="utf-8").splitlines()[1:]
        except OSError:
            continue
        for line in lines:
            fields = line.split()
            # local_address is HEX_IP:HEX_PORT; state 0A is LISTEN; field 9 is the socket inode
            if len(fields) > 9 and fields[3] == "0A" and int(fields[1].rsplit(":", 1)[1], 16) == port:
                inodes.add(f"socket:[{fields[9]}]")
    if not inodes:
        return None
    for entry in proc.iterdir() if proc.is_dir() else ():
        if not entry.name.isdigit():
            continue
        try:
            for fd in (entry / "fd").iterdir():
                if os.readlink(fd) in inodes:
                    return int(entry.name)
        except OSError:  # gone, or another user's process
            continue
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
