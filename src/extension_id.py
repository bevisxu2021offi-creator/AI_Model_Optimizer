"""The Chrome extension's fixed ID.

manifest.json carries the extension's public key ("key"), so Chrome derives the same ID wherever the folder is
unpacked: the first 32 hex digits of SHA-256(DER public key), with 0-f written as a-p. The private key that
matches it lives in keys/chrome-extension.pem, which is not committed (only needed to pack a .crx).
"""
import base64
import hashlib
import json
from pathlib import Path

MANIFEST = Path(__file__).resolve().parents[1] / "extensions/chrome/manifest.json"


def extension_id(public_key):
    digest = hashlib.sha256(base64.b64decode(public_key)).hexdigest()[:32]
    return "".join(chr(ord("a") + int(char, 16)) for char in digest)


def _manifest_id():
    try:
        key = json.loads(MANIFEST.read_text(encoding="utf-8")).get("key")
    except (OSError, ValueError):
        return None
    return extension_id(key) if key else None


EXTENSION_ID = _manifest_id()
