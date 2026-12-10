"""O10: uninstall removes what the app added, asks about the data, and lists what only the person can remove."""
import sys

from src import removal


def test_a_person_is_asked_and_the_safe_answer_keeps_the_data():
    assert removal.choose(False, False, ask=lambda _: "y", interactive=True) is True
    assert removal.choose(False, False, ask=lambda _: "", interactive=True) is False
    assert removal.choose(True, False, ask=None) is False
    assert removal.choose(False, True, ask=None) is True


def test_delete_data_removes_the_data_folder_and_venv_and_lists_what_is_left(tmp_path, monkeypatch, capsys):
    data = tmp_path / "data"
    (data / "catalog").mkdir(parents=True)
    (data / "personal_history.sqlite").write_text("mine", encoding="utf-8")
    venv = tmp_path / "venv"
    venv.mkdir()
    monkeypatch.setenv("ROUTER_DATA_DIR", str(data))
    monkeypatch.setattr(removal, "ROOT", tmp_path / "install")
    calls = []
    monkeypatch.setattr(removal.subprocess, "run",
                        lambda command, **_: calls.append(command) or type("Done", (), {"returncode": 0})())
    assert removal.finish(True, sys.executable, venv) == 0
    assert not data.exists() and not venv.exists()
    assert calls and "delete_key" in calls[0][-1], "the saved keys are deleted with the app's own Python"
    out = capsys.readouterr().out
    assert "chrome://extensions" in out and "keychain" not in out and str(data) not in out


def test_keep_data_keeps_it_and_says_where_it_is(tmp_path, monkeypatch, capsys):
    data = tmp_path / "data"
    data.mkdir()
    monkeypatch.setenv("ROUTER_DATA_DIR", str(data))
    monkeypatch.setattr(removal, "ROOT", tmp_path / "install")
    removal.finish(False, None, tmp_path / "venv")
    out = capsys.readouterr().out
    assert data.exists() and str(data) in out and "keychain" in out
