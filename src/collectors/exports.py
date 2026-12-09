"""Shared reading for official chat exports (spec 7.1). Parsed in memory on this computer; only derived
metadata (time, model, estimated tokens, task type) is stored, never the text."""
import hashlib
import io
import json
import re
import zipfile
from pathlib import PurePosixPath

from src.collectors.base import store

CONVERSATIONS = re.compile(r"conversations(-\d+)?\.json$")
MAX_BYTES = 512 * 1024 * 1024


def documents(payload, filename):
    """The conversations.json documents in an export ZIP (large exports split them into numbered files),
    or the single JSON file itself."""
    if len(payload) > MAX_BYTES:
        raise ValueError("The export is larger than 512 MB.")
    if zipfile.is_zipfile(io.BytesIO(payload)):
        with zipfile.ZipFile(io.BytesIO(payload)) as archive:
            names = sorted(n for n in archive.namelist() if CONVERSATIONS.search(PurePosixPath(n).name))
            if not names:
                raise ValueError("No conversations.json was found in this export.")
            return [json.loads(archive.read(name)) for name in names]
    if not str(filename).lower().endswith(".json"):
        raise ValueError("Choose the export ZIP or its conversations.json.")
    return [json.loads(payload)]


def event_id(*parts):
    return hashlib.sha256(":".join(map(str, parts)).encode()).hexdigest()


def save(db, source, records):
    """Idempotent: an event already imported (or deleted by the user) is not added again."""
    return store(db, source, list(records))


def import_any(db, payload, filename):
    """Recognise a ChatGPT or Claude export by its shape and import it. Returns (source, new records)."""
    from src.collectors import chatgpt_export, claude_export

    first = next((conversation for document in documents(payload, filename) if isinstance(document, list)
                  for conversation in document if isinstance(conversation, dict)), None)
    if first is None:
        raise ValueError("No conversations were found in this export.")
    module = chatgpt_export if "mapping" in first else claude_export if "chat_messages" in first else None
    if module is None:
        raise ValueError("This does not look like a ChatGPT or Claude export.")
    return module.SOURCE, module.import_export(db, payload, filename)
