"""`run.py update`: update in place, so nothing is downloaded again and the extension keeps its connection."""
import subprocess
import sys
import zipfile
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
import run  # noqa: E402


def make_install(root):
    (root / "src").mkdir(parents=True)
    (root / "src/app_code.py").write_text("VERSION = 1\n", encoding="utf-8")
    (root / "requirements.txt").write_text("streamlit==1\n", encoding="utf-8")
    (root / ".venv/bin").mkdir(parents=True)
    (root / ".venv/bin/python").write_text("venv", encoding="utf-8")
    (root / "keys").mkdir()
    (root / "keys/extension.pem").write_text("private", encoding="utf-8")
    (root / "models/embeddings").mkdir(parents=True)
    (root / "models/embeddings/model.onnx").write_text("weights", encoding="utf-8")
    (root / "data").mkdir()
    (root / "data/personal_history.sqlite").write_text("mine", encoding="utf-8")
    return root


def make_archive(path, files, top="AI_Model_Optimizer-main"):
    with zipfile.ZipFile(path, "w") as archive:
        for name, text in files.items():
            archive.writestr(f"{top}/{name}", text)
    return path


def test_archive_update_replaces_code_and_keeps_local_files(tmp_path):
    root = make_install(tmp_path / "install")
    archive = make_archive(tmp_path / "main.zip", {
        "src/app_code.py": "VERSION = 2\n", "src/new_module.py": "x = 1\n", "requirements.txt": "streamlit==1\n",
        ".venv/bin/python": "should never land", "keys/extension.pem": "should never land",
        "data/personal_history.sqlite": "should never land"})
    changed = run.apply_archive(archive, root)
    assert (root / "src/app_code.py").read_text(encoding="utf-8") == "VERSION = 2\n"
    assert (root / "src/new_module.py").exists()
    assert (root / ".venv/bin/python").read_text(encoding="utf-8") == "venv"
    assert (root / "keys/extension.pem").read_text(encoding="utf-8") == "private"
    assert (root / "data/personal_history.sqlite").read_text(encoding="utf-8") == "mine"
    assert (root / "models/embeddings/model.onnx").read_text(encoding="utf-8") == "weights"
    assert changed == {"requirements": False}


def test_archive_update_says_when_requirements_changed(tmp_path):
    root = make_install(tmp_path / "install")
    archive = make_archive(tmp_path / "main.zip", {"requirements.txt": "streamlit==2\n"})
    assert run.apply_archive(archive, root) == {"requirements": True}


def test_archive_update_refuses_paths_outside_the_install(tmp_path):
    root = make_install(tmp_path / "install")
    with zipfile.ZipFile(tmp_path / "bad.zip", "w") as archive:
        archive.writestr("AI_Model_Optimizer-main/../../escaped.txt", "no")
    with pytest.raises(SystemExit):
        run.apply_archive(tmp_path / "bad.zip", root)
    assert not (tmp_path / "escaped.txt").exists()


def git(*args, cwd):
    subprocess.run(["git", *args], cwd=cwd, check=True, capture_output=True)


def test_git_install_fast_forwards(tmp_path):
    origin = tmp_path / "origin"
    origin.mkdir()
    git("init", "-q", "-b", "main", cwd=origin)
    git("config", "user.email", "t@example.com", cwd=origin)
    git("config", "user.name", "t", cwd=origin)
    (origin / "requirements.txt").write_text("a==1\n", encoding="utf-8")
    git("add", ".", cwd=origin)
    git("commit", "-qm", "one", cwd=origin)
    clone = tmp_path / "clone"
    git("clone", "-q", str(origin), str(clone), cwd=tmp_path)
    (origin / "requirements.txt").write_text("a==2\n", encoding="utf-8")
    git("commit", "-qam", "two", cwd=origin)
    assert run.update_code(clone) == {"requirements": True}
    assert (clone / "requirements.txt").read_text(encoding="utf-8") == "a==2\n"
    assert run.update_code(clone) == {"requirements": False}


def test_extension_version_moves_with_its_files():
    """Without a new version the installed extension would never reload the updated files."""
    sys.path.insert(0, str(ROOT / "scripts"))
    import json
    import extension_release
    manifest = json.loads((extension_release.FOLDER / "manifest.json").read_text(encoding="utf-8"))
    recorded = json.loads(extension_release.RELEASE.read_text(encoding="utf-8"))
    assert recorded == {"version": manifest["version"], "files_sha256": extension_release.files_hash()}, (
        "Extension files changed: raise \"version\" in extensions/chrome/manifest.json, then run "
        "python scripts/extension_release.py")
