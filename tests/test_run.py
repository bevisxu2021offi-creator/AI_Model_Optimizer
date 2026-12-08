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


def test_cli_requires_explicit_uninstall_choice(capsys):
    try:
        run.main(["uninstall"])
    except SystemExit as exit:
        assert exit.code == 2
    else:
        raise AssertionError("uninstall without a choice must fail")


def test_launcher_only_needs_stdlib():
    import ast
    modules = set()
    for node in ast.walk(ast.parse(Path(run.__file__).read_text())):
        if isinstance(node, ast.Import):
            modules |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom):
            modules.add(node.module.split(".")[0])
    assert modules - {"src"} <= set(sys.stdlib_module_names)


def test_pid_file_is_tied_to_its_port(tmp_path):
    (tmp_path / "server.pid").write_text("123 8593")
    assert run.read_pid(tmp_path) == 123
    assert run.read_pid(tmp_path, 8593) == 123
    assert run.read_pid(tmp_path, 8512) is None


def test_streamlit_toolbar_hides_the_deploy_button():
    import tomllib
    config = tomllib.loads((run.ROOT / ".streamlit/config.toml").read_text())
    assert config["client"]["toolbarMode"] == "minimal"
    assert config["server"]["port"] == 8512
