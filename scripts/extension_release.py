"""Record the Chrome extension's version with a hash of its files (extensions/chrome/release.json).

The extension reloads itself when the version on disk differs from the one running (popup.js), which is how
`run.py update` reaches it without a reinstall. So every change to its files needs a new version:
tests/test_v33_update.py fails until you raise "version" in manifest.json and run this script.
"""
import hashlib
import json
from pathlib import Path

FOLDER = Path(__file__).resolve().parents[1] / "extensions/chrome"
RELEASE = FOLDER / "release.json"
SKIP = {"release.json", "README.md"}


def files_hash():
    digest = hashlib.sha256()
    for path in sorted(p for p in FOLDER.rglob("*") if p.is_file() and p.name not in SKIP):
        digest.update(path.relative_to(FOLDER).as_posix().encode())
        if path.name == "manifest.json":  # the version itself is compared separately
            manifest = json.loads(path.read_text(encoding="utf-8"))
            manifest.pop("version", None)
            digest.update(json.dumps(manifest, sort_keys=True).encode())
        else:
            digest.update(path.read_bytes())
    return digest.hexdigest()


def main():
    version = json.loads((FOLDER / "manifest.json").read_text(encoding="utf-8"))["version"]
    recorded = json.loads(RELEASE.read_text(encoding="utf-8")) if RELEASE.exists() else {}
    if recorded.get("version") == version and recorded.get("files_sha256") != files_hash():
        raise SystemExit(f"The extension files changed but the version is still {version}. Raise it in manifest.json.")
    RELEASE.write_text(json.dumps({"version": version, "files_sha256": files_hash()}, indent=2) + "\n", encoding="utf-8")
    print(f"Recorded extension {version}")


if __name__ == "__main__":
    main()
