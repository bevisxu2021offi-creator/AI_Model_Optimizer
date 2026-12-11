"""After an update in a new folder, the new version takes over from the old one instead of showing "port busy"."""
import socket
import subprocess
import sys
import textwrap
import time

import pytest

from src import instances
from src.browser_pairing import BrowserBridge


def free_port():
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", 0))
        return probe.getsockname()[1]


def hold(port, script_path=None):
    """A process listening on port; started as `python <script_path>` when given (looks like that install)."""
    code = textwrap.dedent(f"""
        import socket, time
        s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind(("127.0.0.1", {port})); s.listen(); print("ready", flush=True); time.sleep(60)
    """)
    if script_path:
        script_path.write_text(code, encoding="utf-8")
        command = [sys.executable, str(script_path)]
    else:
        command = [sys.executable, "-c", code]
    process = subprocess.Popen(command, stdout=subprocess.PIPE, text=True)
    assert process.stdout.readline().strip() == "ready"
    return process


def why(port, process):
    """What the detection saw, so a failure on another system explains itself."""
    pid = instances.pid_on_port(port)
    return (f"holder pid {process.pid}; pid_on_port {pid}; /proc {instances.proc_listener(port)}; "
            f"command line {instances.command_line(pid or process.pid)!r}")


def old_install(tmp_path):
    folder = tmp_path / "AI_Model_Optimizer-old"
    (folder / "src/collectors").mkdir(parents=True)
    (folder / "run.py").write_text("", encoding="utf-8")
    (folder / "src/collectors/browser_bridge.py").write_text("", encoding="utf-8")
    return folder


@pytest.fixture
def bridges(tmp_path):
    made = []

    def make():
        bridge = BrowserBridge(tmp_path / "history.sqlite")
        made.append(bridge)
        return bridge
    yield make
    for bridge in made:
        bridge.stop()


def test_pid_on_port_finds_the_listener():
    port = free_port()
    process = hold(port)
    try:
        assert instances.pid_on_port(port) == process.pid
    finally:
        process.kill()


def test_a_stale_bridge_in_the_same_process_is_replaced(bridges):
    """Streamlit reloads changed modules: a new BrowserBridge must not find its own old server in the way."""
    port = free_port()
    old, new = bridges(), bridges()
    old.start(app_port=1, port=port)
    assert new.start(app_port=2, port=port) == {"port": port, "replaced": None}
    assert old.server is None


def test_an_older_install_in_another_folder_is_stopped(bridges, tmp_path):
    port = free_port()
    folder = old_install(tmp_path)
    process = hold(port, folder / "app.py")
    try:
        seen = why(port, process)
        result = bridges().start(app_port=1, port=port)
        assert result == {"port": port, "replaced": str(folder)}, seen
        process.wait(timeout=10)
    finally:
        process.kill()


def test_anything_else_on_the_port_is_left_alone_and_the_next_port_is_used(bridges):
    port = free_port()
    process = hold(port)
    try:
        result = bridges().start(app_port=1, port=port)
        assert result["port"] != port and port < result["port"] <= port + 9
        assert process.poll() is None, "not ours: never stopped"
    finally:
        process.kill()


def test_another_copy_from_this_same_folder_is_not_stopped(bridges, tmp_path, monkeypatch):
    port = free_port()
    folder = old_install(tmp_path)
    monkeypatch.setattr(instances, "ROOT", folder)  # pretend the holder is this very install (e.g. the demo)
    process = hold(port, folder / "app.py")
    try:
        assert bridges().start(app_port=1, port=port)["port"] != port
        assert process.poll() is None
    finally:
        process.kill()


def test_older_install_is_recognised_from_its_command_line(tmp_path):
    folder = old_install(tmp_path)
    line = f"/usr/bin/python3 -m streamlit run {folder}/app.py --server.port 8512"
    assert instances.install_folder(line) == folder
    assert instances.install_folder("/usr/bin/python3 -m http.server 8515") is None
    assert instances.install_folder(f"python {tmp_path}/somewhere/app.py") is None  # no run.py there


def test_start_replaces_an_older_install_holding_the_app_port(tmp_path, monkeypatch):
    sys.path.insert(0, str(instances.ROOT))
    import run
    port = free_port()
    folder = old_install(tmp_path)
    process = hold(port, folder / "app.py")
    try:
        seen = why(port, process)
        assert run.stop_older(port) == str(folder), seen
        process.wait(timeout=10)
        deadline = time.time() + 5
        while run.port_in_use(port) and time.time() < deadline:
            time.sleep(0.1)
        assert not run.port_in_use(port)
    finally:
        process.kill()


def test_a_bridge_cached_by_older_code_is_not_reused(tmp_path, monkeypatch):
    """A long-running app whose code was updated underneath must not get the old cached bridge object back
    (its start() may not accept today's arguments)."""
    from src import browser_pairing, product_ui
    product_ui.cached_bridge.clear()
    first = product_ui.cached_bridge(tmp_path / "h.sqlite")
    monkeypatch.setattr(browser_pairing.BrowserBridge, "API", browser_pairing.BrowserBridge.API + 1)
    second = product_ui.cached_bridge(tmp_path / "h.sqlite")
    assert second is not first
    product_ui.cached_bridge.clear()


def test_linux_without_lsof_reads_the_listener_from_proc(tmp_path, monkeypatch):
    """GitHub's Ubuntu runner (and minimal Linux installs) have no lsof: /proc gives the same answer."""
    proc = tmp_path / "proc"
    (proc / "net").mkdir(parents=True)
    header = "  sl  local_address rem_address   st tx_queue rx_queue tr tm->when retrnsmt   uid  timeout inode\n"
    (proc / "net/tcp").write_text(header +
        "   0: 0100007F:D431 00000000:0000 0A 00000000:00000000 00:00000000 00000000  1000        0 777 1\n"
        "   1: 0100007F:D432 0100007F:9C40 01 00000000:00000000 00:00000000 00000000  1000        0 888 1\n", encoding="utf-8")
    (proc / "net/tcp6").write_text(header, encoding="utf-8")
    for pid, target in (("41", "socket:[888]"), ("42", "socket:[777]")):
        (proc / pid / "fd").mkdir(parents=True)
        (proc / pid / "fd" / "3").symlink_to(target)
    (proc / "self").mkdir()
    assert instances.proc_listener(0xD431, proc) == 42
    assert instances.proc_listener(0xD432, proc) is None, "an established connection is not a listener"
    assert instances.proc_listener(1, proc) is None

    def no_lsof(*args, **kwargs):
        raise FileNotFoundError("lsof")
    monkeypatch.setattr(instances, "WINDOWS", False)
    monkeypatch.setattr(instances.subprocess, "run", no_lsof)
    monkeypatch.setattr(instances, "proc_listener", lambda port: ("fallback", port))
    assert instances.pid_on_port(5) == ("fallback", 5)


def test_the_bridge_starts_without_a_host_name_lookup(bridges, monkeypatch):
    """http.server's socket.getfqdn() hung on GitHub's macOS runners and froze the first page."""
    import socket as socket_module

    def no_dns(*args):
        raise AssertionError("host name lookup")
    monkeypatch.setattr(socket_module, "getfqdn", no_dns)
    port = free_port()
    assert bridges().start(app_port=1, port=port) == {"port": port, "replaced": None}
