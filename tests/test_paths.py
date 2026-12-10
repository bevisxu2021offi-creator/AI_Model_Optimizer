import sqlite3
import tomllib
from contextlib import closing
from pathlib import Path

from src import config, paths

ROOT = Path(__file__).resolve().parents[1]


def test_data_dir_prefers_environment(monkeypatch, tmp_path):
    monkeypatch.setenv("ROUTER_DATA_DIR", str(tmp_path))
    assert paths.data_dir() == tmp_path


def test_data_dir_platform_defaults(monkeypatch, tmp_path):
    monkeypatch.delenv("ROUTER_DATA_DIR", raising=False)
    monkeypatch.setattr(paths.Path, "home", lambda: tmp_path)
    monkeypatch.setattr(paths.sys, "platform", "darwin")
    assert paths.data_dir() == tmp_path / "Library/Application Support/AI Optimizer"
    monkeypatch.setattr(paths.sys, "platform", "linux")
    monkeypatch.delenv("XDG_DATA_HOME", raising=False)
    assert paths.data_dir() == tmp_path / ".local/share/ai-optimizer"
    monkeypatch.setenv("XDG_DATA_HOME", str(tmp_path / "xdg"))
    assert paths.data_dir() == tmp_path / "xdg/ai-optimizer"
    monkeypatch.setattr(paths.sys, "platform", "win32")
    monkeypatch.setenv("APPDATA", str(tmp_path / "Roaming"))
    assert paths.data_dir() == tmp_path / "Roaming/AI Optimizer"


def test_history_path_override_wins(monkeypatch, tmp_path):
    monkeypatch.setenv("ROUTER_HISTORY_PATH", str(tmp_path / "x.sqlite"))
    monkeypatch.setenv("ROUTER_DATA_DIR", str(tmp_path / "other"))
    assert paths.history_path() == tmp_path / "x.sqlite"


def test_legacy_database_is_copied_once_and_kept(tmp_path):
    legacy = tmp_path / "project/data/personal_history.sqlite"
    legacy.parent.mkdir(parents=True)
    with closing(sqlite3.connect(legacy)) as db, db:
        db.execute("CREATE TABLE history (task_id TEXT)")
        db.execute("INSERT INTO history VALUES ('kept')")
    target = tmp_path / "data dir/personal_history.sqlite"
    assert paths.migrate_legacy_history(target, legacy)
    assert legacy.exists()
    with closing(sqlite3.connect(target)) as db:
        assert db.execute("SELECT task_id FROM history").fetchall() == [("kept",)]
    assert paths.pop_migration_notice(target) == str(legacy)
    assert paths.pop_migration_notice(target) is None
    assert not paths.migrate_legacy_history(target, legacy)


def test_no_migration_without_legacy(tmp_path):
    assert not paths.migrate_legacy_history(tmp_path / "new.sqlite", tmp_path / "missing.sqlite")
    assert not (tmp_path / "new.sqlite").exists()


def test_ports_are_centralised():
    assert (config.APP_PORT, config.DEMO_PORT, config.BRIDGE_PORT) == (8512, 8514, 8515)
    toml = tomllib.loads((ROOT / ".streamlit/config.toml").read_text(encoding="utf-8"))
    assert toml["server"]["port"] == config.APP_PORT
    for script in ["run.py", "Install.command", "Start.command", "Demo.command", "Install.bat", "Start.bat", "Demo.bat"]:
        assert ".venv/bin/streamlit" not in (ROOT / script).read_text(encoding="utf-8")


def test_concurrent_migrations_leave_one_complete_copy(tmp_path):
    from concurrent.futures import ThreadPoolExecutor
    legacy = tmp_path / "legacy.sqlite"
    with closing(sqlite3.connect(legacy)) as db, db:
        db.execute("CREATE TABLE history (task_id TEXT)")
        db.executemany("INSERT INTO history VALUES (?)", [(str(i),) for i in range(500)])
    target = tmp_path / "new/personal_history.sqlite"
    with ThreadPoolExecutor(8) as pool:
        results = list(pool.map(lambda _: paths.migrate_legacy_history(target, legacy), range(8)))
    assert results.count(True) == 1
    with closing(sqlite3.connect(target)) as db:
        assert db.execute("SELECT count(*) FROM history").fetchone() == (500,)
    assert [p.name for p in target.parent.iterdir() if p.name.startswith(".migrating")] == []
