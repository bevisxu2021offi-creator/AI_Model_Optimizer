import socket
import sys
from pathlib import Path

import run


def test_venv_python_layout(tmp_path, monkeypatch):
    monkeypatch.setattr(run, "WINDOWS", False)
    assert run.venv_python(tmp_path) == tmp_path / "bin/python"
    monkeypatch.setattr(run, "WINDOWS", True)
    assert run.venv_python(tmp_path) == tmp_path / "Scripts/python.exe"


def test_broken_venv_is_detected(tmp_path):
    assert not run.venv_healthy(tmp_path / "missing")
    broken = tmp_path / "venv/bin"
    broken.mkdir(parents=True)
    (broken / "python").symlink_to(tmp_path / "moved-away/python")
    assert not run.venv_healthy(tmp_path / "venv")


def test_port_probe_uses_sockets():
    with socket.socket() as server:
        server.bind(("127.0.0.1", 0))
        server.listen()
        port = server.getsockname()[1]
        assert run.port_in_use(port)
    assert not run.port_in_use(port)


def test_sync_job_uses_current_paths(tmp_path):
    job = run.sync_job(tmp_path / ".venv/bin/python", tmp_path, tmp_path / "db.sqlite")
    assert job["ProgramArguments"] == [str(tmp_path / ".venv/bin/python"), "-m", "src.collectors"]
    assert job["WorkingDirectory"] == str(tmp_path)
    assert job["EnvironmentVariables"] == {"ROUTER_HISTORY_PATH": str(tmp_path / "db.sqlite")}


def test_stale_sync_job_is_reported(tmp_path, monkeypatch):
    import plistlib
    plist = tmp_path / "job.plist"
    with plist.open("wb") as file:
        plistlib.dump(run.sync_job(tmp_path / "old/.venv/bin/python", tmp_path / "old", tmp_path / "db"), file)
    monkeypatch.setattr(run, "SYNC_PLIST", plist)
    monkeypatch.setattr(run.sys, "platform", "darwin")
    assert "re-enable" in run.stale_sync_warning()


def test_cli_requires_explicit_uninstall_choice(capsys, monkeypatch):
    """A script (no terminal) must say what happens to the data; a person is asked instead (test_v36_uninstall)."""
    monkeypatch.setattr(run.sys.stdin, "isatty", lambda: False)
    try:
        run.main(["uninstall"])
    except SystemExit as exit:
        assert "--keep-data" in str(exit.code)
    else:
        raise AssertionError("uninstall without a choice must fail")


def test_launcher_only_needs_stdlib():
    import ast
    modules = set()
    for node in ast.walk(ast.parse(Path(run.__file__).read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            modules |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            modules.add(node.module.split(".")[0])
    assert modules - {"src"} <= set(sys.stdlib_module_names)


def test_pid_file_is_tied_to_its_port(tmp_path):
    (tmp_path / "server.pid").write_text("123 8593", encoding="utf-8")
    assert run.read_pid(tmp_path) == 123
    assert run.read_pid(tmp_path, 8593) == 123
    assert run.read_pid(tmp_path, 8512) is None


def test_streamlit_toolbar_hides_the_deploy_button():
    import tomllib
    config = tomllib.loads((run.ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))
    assert config["client"]["toolbarMode"] == "minimal"
    assert config["server"]["port"] == 8512


def test_launchers_have_no_template_leftovers():
    """Install/Start/Demo behave the same: foreground in a terminal window, Ctrl-C stops the app."""
    for name in ("Install", "Start", "Demo"):
        shell = (run.ROOT / f"{name}.command").read_text(encoding="utf-8")
        batch = (run.ROOT / f"{name}.bat").read_text(encoding="utf-8")
        assert '" == 1' not in shell and "if [[ -t 0 ]]; then args+=(--foreground); fi" in shell
        assert batch.count("--foreground") == 2, name


def test_install_accepts_foreground(monkeypatch):
    calls = []
    monkeypatch.setattr(run, "install", lambda **kwargs: calls.append(kwargs) or 0)
    run.main(["install", "--foreground", "--no-open"])
    assert calls == [{"start": True, "open_browser": False, "foreground": True}]


def test_say_survives_a_console_that_cannot_encode_chinese(monkeypatch, capsys):
    import io
    raw = io.BytesIO()
    monkeypatch.setattr(sys, "stdout", io.TextIOWrapper(raw, encoding="cp1252", errors="strict"))
    run.say("按 Ctrl-C 停止。 Press Ctrl-C to stop.")
    sys.stdout.flush()
    assert b"Press Ctrl-C to stop." in raw.getvalue()


def test_bridge_port_can_be_moved_with_an_environment_variable():
    import subprocess
    probe = "from src.config import BRIDGE_PORT; print(BRIDGE_PORT)"
    env = {**__import__("os").environ, "ROUTER_BRIDGE_PORT": "8525"}
    moved = subprocess.run([sys.executable, "-c", probe], cwd=run.ROOT, env=env, capture_output=True, text=True)
    env.pop("ROUTER_BRIDGE_PORT")
    default = subprocess.run([sys.executable, "-c", probe], cwd=run.ROOT, env=env, capture_output=True, text=True)
    assert (moved.stdout.strip(), default.stdout.strip()) == ("8525", "8515")
