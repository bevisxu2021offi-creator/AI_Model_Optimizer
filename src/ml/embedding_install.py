"""Install the multilingual matching model (V3.4 P6): at install time, from a mirror, or offline from a bundle.

The model is Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q (an ONNX build of
sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2), Apache-2.0, which allows redistribution with the
licence notice. Its five files are pinned by size and SHA-256 at one revision, so every source must deliver the
same bytes; ModelScope hosts an identical copy (checked 2026-12-09: same SHA-256 for every file).

Sources (Settings → Chinese matching model, or --source):
    auto         Hugging Face, then ModelScope, then hf-mirror.com
    huggingface  huggingface.co, or the HF_ENDPOINT mirror when that variable is set
    modelscope   www.modelscope.cn (reachable from mainland China)
    hf-mirror    hf-mirror.com (a community mirror of Hugging Face)
Offline: a bundle zip (`python run.py embeddings pack` makes one; `install --from <zip>` or a file named
models/embedding-model.zip next to run.py installs it without network).

    python -m src.ml.embedding_install install [--source auto|huggingface|modelscope|hf-mirror] [--from ZIP]
    python -m src.ml.embedding_install pack [--out FILE]
    python -m src.ml.embedding_install status
"""
import argparse
import hashlib
import json
import os
import shutil
import sys
import tempfile
import zipfile
from datetime import datetime, timezone
from pathlib import Path

import requests

from src.config import ROOT

REPO = "Qdrant/paraphrase-multilingual-MiniLM-L12-v2-onnx-Q"
REVISION = "faf4aa4225822f3bc6376869cb1164e8e3feedd0"
FILES = {
    "config.json": (673, "c8ec081fdad2df991bf5abbf18418fec7a5cdaa421f60ffb060a30040b8c376f"),
    "model_optimized.onnx": (235052644, "634d0f66c29dc934c8fa72b8a4fe91dd4d420a22f1d82a241058d4316e659a99"),
    "special_tokens_map.json": (964, "8c785abebea9ae3257b61681b4e6fd8365ceafde980c21970d001e834cf10835"),
    "tokenizer.json": (17083009, "fa685fc160bbdbab64058d4fc91b60e62d207e8dc60b9af5c002c5ab946ded00"),
    "tokenizer_config.json": (1416, "0666eebf692422757e1dddf3c9fb1ded73ba3dc726c5828671fc89e45bf3609f"),
}
SOURCES = {
    "huggingface": "{hf}/{repo}/resolve/{revision}/{file}",
    "modelscope": "https://www.modelscope.cn/models/{repo}/resolve/master/{file}",
    "hf-mirror": "https://hf-mirror.com/{repo}/resolve/{revision}/{file}",
}
CHOICES = ("auto", *SOURCES)
ORDER = {"auto": ("huggingface", "modelscope", "hf-mirror")}
BUNDLE = ROOT / "models/embedding-model.zip"
LICENSE = ROOT / "data/licenses/Apache-2.0.txt"
NOTICE = ("paraphrase-multilingual-MiniLM-L12-v2 (sentence-transformers), ONNX build by Qdrant\n"
          f"https://huggingface.co/{REPO} (revision {REVISION})\n"
          "Licensed under the Apache License, Version 2.0: https://www.apache.org/licenses/LICENSE-2.0\n"
          "Files are unmodified; AI Optimizer only checks their SHA-256 before use.\n")
AGENT = "AI-Optimizer-model-install/0.1"


def cache_dir():
    return Path(os.environ.get("ROUTER_EMBEDDING_CACHE") or ROOT / "models/embeddings")


def folder():
    return cache_dir() / REPO.split("/")[1]


def _sha(path):
    digest = hashlib.sha256()
    with open(path, "rb") as file:
        for block in iter(lambda: file.read(1 << 20), b""):
            digest.update(block)
    return digest.hexdigest()


def installed():
    """All five files are in place at the expected sizes (hashes are checked when they are installed)."""
    return all((folder() / name).is_file() and (folder() / name).stat().st_size == size
               for name, (size, _) in FILES.items())


# ------------------------------------------------------------------ settings and status

def _settings_file():
    return cache_dir() / "source.json"


def source():
    """The chosen download source; ROUTER_EMBEDDING_SOURCE overrides Settings."""
    chosen = os.environ.get("ROUTER_EMBEDDING_SOURCE")
    if not chosen and _settings_file().exists():
        chosen = json.loads(_settings_file().read_text(encoding="utf-8")).get("source")
    return chosen if chosen in CHOICES else "auto"


def set_source(name):
    if name not in CHOICES:
        raise ValueError("Choose an available download source.")
    cache_dir().mkdir(parents=True, exist_ok=True)
    _settings_file().write_text(json.dumps({"source": name}) + "\n", encoding="utf-8")


def _status_file():
    return cache_dir() / "install_status.json"


def last_attempt():
    """{"ok", "source", "errors", "at"} of the last install attempt, or None."""
    return json.loads(_status_file().read_text(encoding="utf-8")) if _status_file().exists() else None


def _record(result):
    cache_dir().mkdir(parents=True, exist_ok=True)
    _status_file().write_text(json.dumps({**result, "at": datetime.now(timezone.utc).isoformat(timespec="seconds")},
                                         ensure_ascii=False) + "\n", encoding="utf-8")
    return result


# ------------------------------------------------------------------ ways to install

def _place(files):
    """files: {name: path of a verified file}. Moves them into folder() together."""
    target = folder()
    target.mkdir(parents=True, exist_ok=True)
    for name, path in files.items():
        part = target / f"{name}.part"
        part.unlink(missing_ok=True)
        try:
            os.link(path, part)  # same disk: no second copy of the 235 MB file
        except OSError:
            shutil.copyfile(path, part)
        part.replace(target / name)
    (target / "NOTICE.txt").write_text(NOTICE, encoding="utf-8")
    shutil.copyfile(LICENSE, target / "LICENSE.txt")


def _verified(path, name):
    size, sha = FILES[name]
    return Path(path).stat().st_size == size and _sha(path) == sha


def adopt_cache():
    """Use files an older version downloaded into the Hugging Face cache layout (no download needed)."""
    snapshot = cache_dir() / f"models--{REPO.replace('/', '--')}" / "snapshots" / REVISION
    found = {name: snapshot / name for name in FILES}
    if not all(path.exists() for path in found.values()) or not all(_verified(p, n) for n, p in found.items()):
        return False
    _place({name: path.resolve() for name, path in found.items()})
    return True


def from_bundle(archive):
    """Install from a zip made by pack(): offline. Raises ValueError for a wrong or damaged bundle."""
    with tempfile.TemporaryDirectory() as temporary, zipfile.ZipFile(archive) as bundle:
        names = {Path(info.filename).name: info for info in bundle.infolist() if not info.is_dir()}
        missing = [name for name in FILES if name not in names]
        if missing:
            raise ValueError(f"The bundle has no {', '.join(missing)}.")
        extracted = {}
        for name in FILES:
            path = Path(temporary) / name
            with bundle.open(names[name]) as source_file, open(path, "wb") as out:
                shutil.copyfileobj(source_file, out)
            if not _verified(path, name):
                raise ValueError(f"{name} in the bundle does not match the expected file.")
            extracted[name] = path
        _place(extracted)


def download(name, progress=None, timeout=60):
    """Download every file from one source; each is checked against its SHA-256 before it is used."""
    hf = (os.environ.get("HF_ENDPOINT") or "https://huggingface.co").rstrip("/")
    with tempfile.TemporaryDirectory(dir=cache_dir()) as temporary:
        fetched = {}
        for file, (size, _) in FILES.items():
            url = SOURCES[name].format(hf=hf, repo=REPO, revision=REVISION, file=file)
            path = Path(temporary) / file
            with requests.get(url, stream=True, timeout=timeout, headers={"User-Agent": AGENT}) as response:
                response.raise_for_status()
                done = 0
                with open(path, "wb") as out:
                    for block in response.iter_content(1 << 20):
                        out.write(block)
                        done += len(block)
                        if progress:
                            progress(file, done, size)
            if not _verified(path, file):
                raise ValueError(f"{file} from {name} does not match the expected file.")
            fetched[file] = path
        _place(fetched)


def install(choice=None, bundle=None, progress=None):
    """Install the model files if they are not there yet. Returns {"ok", "source", "errors"}."""
    cache_dir().mkdir(parents=True, exist_ok=True)
    if installed():
        return {"ok": True, "source": "present", "errors": {}}
    if adopt_cache():
        return _record({"ok": True, "source": "cache", "errors": {}})
    bundle = bundle or (BUNDLE if BUNDLE.exists() else None)
    errors = {}
    if bundle:
        try:
            from_bundle(bundle)
            return _record({"ok": True, "source": "bundle", "errors": {}})
        except (OSError, ValueError, zipfile.BadZipFile) as error:
            errors["bundle"] = str(error)
    choice = choice or source()
    for name in ORDER.get(choice, (choice,)):
        try:
            download(name, progress)
            return _record({"ok": True, "source": name, "errors": errors})
        except (requests.RequestException, OSError, ValueError) as error:
            errors[name] = f"{type(error).__name__}: {error}"[:300]
    return _record({"ok": False, "source": choice, "errors": errors})


def pack(out=None):
    """A zip of the installed files plus the licence notice, for an offline install."""
    if not installed() and not adopt_cache():
        raise SystemExit("The model is not installed here; run `install` first.")
    out = Path(out or ROOT / "dist/embedding-model.zip")
    out.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(out, "w", zipfile.ZIP_STORED) as bundle:  # ONNX does not compress usefully
        for name in FILES:
            bundle.write(folder() / name, name)
        bundle.writestr("NOTICE.txt", NOTICE)
        bundle.write(LICENSE, "LICENSE.txt")  # Apache-2.0 4(a): recipients get a copy of the licence
    return out


def main(argv=None):
    parser = argparse.ArgumentParser(description="Install the multilingual matching model.")
    commands = parser.add_subparsers(dest="command", required=True)
    setup = commands.add_parser("install")
    setup.add_argument("--source", choices=CHOICES)
    setup.add_argument("--from", dest="bundle")
    commands.add_parser("pack").add_argument("--out")
    commands.add_parser("status")
    args = parser.parse_args(argv)
    if args.command == "status":
        print(json.dumps({"installed": installed(), "folder": str(folder()), "source": source(),
                          "last_attempt": last_attempt()}, indent=1, ensure_ascii=False))
        return 0
    if args.command == "pack":
        print(pack(args.out))
        return 0
    if args.source:
        set_source(args.source)
    shown = {}

    def progress(file, done, size):
        step = int(10 * done / max(size, 1))
        if size > 1_000_000 and shown.get(file) != step:
            shown[file] = step
            print(f"{file}: {step * 10}%", flush=True)

    result = install(args.source, args.bundle, progress=progress)
    if result["ok"]:
        print(f"Multilingual matching model ready ({result['source']}): {folder()}")
        return 0
    print("Could not install the multilingual matching model. Tried: " + "; ".join(
        f"{name}: {error}" for name, error in result["errors"].items()))
    print("Try another source, e.g. `python run.py embeddings install --source modelscope`, or install offline "
          "from a bundle: `python run.py embeddings install --from embedding-model.zip`.")
    return 1


if __name__ == "__main__":
    sys.exit(main())
