"""V3.4 P6: the multilingual matching model is installed up front, from a mirror or offline, and a missing model
is one short line on the card with the fix under "Why"."""
import hashlib
import zipfile
from pathlib import Path

import pytest
import requests

from src.ml import embedding, embedding_install as files

ROOT = Path(__file__).resolve().parents[1]
FAKE = {"config.json": b"{}", "model_optimized.onnx": b"onnx" * 100, "special_tokens_map.json": b"{ }",
        "tokenizer.json": b"tok", "tokenizer_config.json": b"{  }"}


@pytest.fixture
def fake(tmp_path, monkeypatch):
    """Small stand-in files with their own pinned hashes, in an empty model folder."""
    monkeypatch.setenv("ROUTER_EMBEDDING_CACHE", str(tmp_path / "models"))
    monkeypatch.delenv("ROUTER_EMBEDDING_SOURCE", raising=False)
    monkeypatch.setattr(files, "FILES", {n: (len(b), hashlib.sha256(b).hexdigest()) for n, b in FAKE.items()})
    monkeypatch.setattr(files, "BUNDLE", tmp_path / "none.zip")
    return tmp_path


def _bundle(path, content=FAKE):
    with zipfile.ZipFile(path, "w") as bundle:
        for name, data in content.items():
            bundle.writestr(name, data)
    return path


def _no_network(monkeypatch):
    def refuse(*args, **kwargs):
        raise requests.ConnectionError("offline")
    monkeypatch.setattr(files.requests, "get", refuse)


def test_offline_install_from_a_bundle(fake, monkeypatch):
    _no_network(monkeypatch)
    assert not files.installed()
    result = files.install(bundle=_bundle(fake / "embedding-model.zip"))
    assert result == {"ok": True, "source": "bundle", "errors": {}} and files.installed()
    assert "Apache License" in (files.folder() / "NOTICE.txt").read_text(encoding="utf-8")
    assert "TERMS AND CONDITIONS FOR USE, REPRODUCTION, AND DISTRIBUTION" in (files.folder() / "LICENSE.txt").read_text(encoding="utf-8")


def test_a_bundle_next_to_run_py_is_picked_up(fake, monkeypatch):
    _no_network(monkeypatch)
    monkeypatch.setattr(files, "BUNDLE", _bundle(fake / "embedding-model.zip"))
    assert files.install()["source"] == "bundle"


def test_a_damaged_bundle_is_refused_and_nothing_is_installed(fake, monkeypatch):
    _no_network(monkeypatch)
    result = files.install(bundle=_bundle(fake / "bad.zip", dict(FAKE, **{"tokenizer.json": b"changed"})))
    assert not result["ok"] and "does not match" in result["errors"]["bundle"]
    assert not files.installed()
    assert files.last_attempt()["ok"] is False


class Response:
    def __init__(self, data):
        self.data = data

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        return False

    def raise_for_status(self):
        pass

    def iter_content(self, size):
        yield self.data


def test_auto_falls_back_from_hugging_face_to_modelscope(fake, monkeypatch):
    asked = []

    def get(url, **kwargs):
        asked.append(url)
        if "huggingface.co" in url:
            raise requests.ConnectionError("blocked")
        return Response(FAKE[url.rsplit("/", 1)[1]])
    monkeypatch.setattr(files.requests, "get", get)
    result = files.install("auto")
    assert result["ok"] and result["source"] == "modelscope" and "huggingface" in result["errors"]
    assert any("modelscope.cn" in url for url in asked)


def test_hf_endpoint_mirror_is_used(fake, monkeypatch):
    monkeypatch.setenv("HF_ENDPOINT", "https://mirror.example/")
    asked = []
    monkeypatch.setattr(files.requests, "get",
                        lambda url, **kwargs: asked.append(url) or Response(FAKE[url.rsplit("/", 1)[1]]))
    assert files.install("huggingface")["ok"]
    assert all(url.startswith("https://mirror.example/Qdrant/") for url in asked)


def test_a_file_with_the_wrong_hash_from_a_mirror_is_not_used(fake, monkeypatch):
    monkeypatch.setattr(files.requests, "get", lambda url, **kwargs: Response(b"something else"))
    result = files.install("modelscope")
    assert not result["ok"] and not files.installed()


def test_source_choice_is_remembered(fake):
    assert files.source() == "auto"
    files.set_source("modelscope")
    assert files.source() == "modelscope"
    with pytest.raises(ValueError):
        files.set_source("somewhere")


def test_files_an_older_version_downloaded_are_adopted(fake):
    snapshot = files.cache_dir() / f"models--{files.REPO.replace('/', '--')}" / "snapshots" / files.REVISION
    snapshot.mkdir(parents=True)
    for name, data in FAKE.items():
        (snapshot / name).write_bytes(data)
    assert files.install()["source"] == "cache" and files.installed()


def test_loading_never_downloads(fake, monkeypatch):
    _no_network(monkeypatch)
    with pytest.raises(FileNotFoundError):
        embedding._load()


def test_pinned_files_match_the_real_model():
    # sizes and hashes of the Qdrant ONNX build at the pinned revision (the same bytes on ModelScope)
    assert files.FILES["model_optimized.onnx"][0] == 235052644
    assert all(len(sha) == 64 for _, sha in files.FILES.values())


def test_install_step_and_command_exist():
    text = (ROOT / "run.py").read_text(encoding="utf-8")
    assert '"src.ml.embedding_install", "install"' in text and '"embeddings"' in text
    assert "models/embedding-model.zip" in (ROOT / ".gitignore").read_text(encoding="utf-8")


# ---------------------------------------------------------------- the card and "Why"

def _card_app(state):
    def app(state):
        from src.ui.recommend import card, matching
        pick = {"confidence": "low", "confidence_reason": "embeddings_off", "label": "Model X", "cost": 0.001,
                "provider": "X", "prior_basis": [{"source": "price"}], "ratings": 0, "public_samples": 0}
        result = {"reason": "cheapest", "reason_values": {"count": 3}, "relaxed": None, "quota_blocked": [],
                  "pacing": None, "exploring": False, "matching": state}
        card(pick, result)
        matching(result)
    from streamlit.testing.v1 import AppTest
    at = AppTest.from_function(app, kwargs={"state": state})
    at.run()
    assert not at.exception, [e.value for e in at.exception]
    return at


def test_card_shows_one_short_line_and_why_has_the_fix(monkeypatch):
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = _card_app("missing")
    html = "\n".join(str(node.proto.body) for node in at.get("html"))
    assert "把握：低（中文匹配模型还没装好）" in html
    assert "aio-explain" not in html and "价格档次" not in html  # the long reason is not on the card
    assert any("还没装好" in c.value for c in at.caption)
    assert [b.label for b in at.button] == ["安装中文匹配模型"]


def test_while_installing_there_is_no_button(monkeypatch):
    monkeypatch.setenv("ROUTER_LANG", "zh")
    at = _card_app("installing")
    assert not at.button and any("正在后台安装" in c.value for c in at.caption)
