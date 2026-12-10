"""Bounded local attachment inspection and a metadata-only request format."""
import io
import json
import os
from pathlib import Path
import re
import subprocess
import sys
import warnings

from PIL import Image

LIMITS = json.loads((Path(__file__).resolve().parents[1] / "shared/task_rules.json").read_text("utf-8"))["local_files"]
MAX_BYTES = LIMITS["max_bytes"]
MAX_FILES = LIMITS["max_files"]
MAX_PAGES = 100
MAX_PIXELS = LIMITS["max_pixels"]
KINDS = ("image", "pdf", "unknown")
NUMERIC = {"size": 512_000_000, "width": 50_000, "height": 50_000, "pages": LIMITS["max_pages"]}
TEXT_ACTIONS = ("summarize", "explain", "extract")
PDF_VISUAL = "pdf_visual"
PDF_TEXT = "pdf_text"
STATES = ("manual", "uninspected", "parsed", "unavailable")


def validate_attachments(items):
    if not isinstance(items, list) or len(items) > MAX_FILES:
        raise ValueError("Invalid attachment metadata.")
    for item in items:
        if (not isinstance(item, dict) or set(item) - (NUMERIC.keys() | {"kind", "text_layer", "state"})
                or item.get("kind") not in KINDS or item.get("state", "manual") not in STATES
                or (item.get("text_layer") is not None and type(item["text_layer"]) is not bool)):
            raise ValueError("Invalid attachment metadata.")
        for key, cap in NUMERIC.items():
            value = item.get(key)
            if value is not None and (type(value) is not int or not 0 < value <= cap):
                raise ValueError("Invalid attachment metadata.")
    return items


def describe_image(raw):
    if not 0 < len(raw) <= MAX_BYTES:
        raise ValueError("File size is outside the local limit.")
    try:
        with warnings.catch_warnings():
            warnings.simplefilter("error", Image.DecompressionBombWarning)
            with Image.open(io.BytesIO(raw), formats=("PNG", "JPEG")) as image:
                width, height = image.size
                if width * height > MAX_PIXELS:
                    raise ValueError
                image.verify()
        return dict(kind="image", size=len(raw), width=width, height=height, state="parsed")
    except (OSError, SyntaxError, ValueError, Image.DecompressionBombError, Image.DecompressionBombWarning):
        raise ValueError("Invalid or oversized PNG/JPEG.") from None


def page_hint(raw):
    """A page count read from plain page objects in the file's bytes, for the user to confirm. None when unsure.

    No decompression and no parser: one linear scan of at most MAX_BYTES already in memory. Used where the parser
    cannot run under a memory limit (macOS). Object streams can hide pages, and incremental updates repeat them."""
    pattern = {key: re.compile(LIMITS[key].encode()) for key in ("pdf_object_stream", "pdf_end", "pdf_page")}
    if not 0 < len(raw) <= MAX_BYTES or pattern["pdf_object_stream"].search(raw) or \
            len(pattern["pdf_end"].findall(raw)) != 1:
        return None
    count = len(pattern["pdf_page"].findall(raw))
    return count if 0 < count <= NUMERIC["pages"] else None


def describe_pdf(raw, parse=False):
    if not 0 < len(raw) <= MAX_BYTES or not re.match(rb"%PDF-[12]\.[0-9]", raw):
        raise ValueError("Invalid or oversized PDF.")
    pointer = re.search(rb"startxref\s+([0-9]{1,10})\s+%%EOF\s*$", raw[-2048:])
    if pointer is None or not 0 < int(pointer[1]) < len(raw):
        raise ValueError("Invalid or oversized PDF.")
    result = dict(kind="pdf", size=len(raw), state="uninspected")
    if not parse:
        return result
    # The worker never prints document text, inherits no application environment, and accepts bytes on stdin.
    # On platforms without enforceable worker limits, use the metadata-only path.
    if os.name != "posix":
        return dict(result, state="unavailable")
    try:
        reply = subprocess.run([sys.executable, "-I", str(Path(__file__).with_name("pdf_worker.py"))],
                               input=raw, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                               env={}, timeout=5, check=False)
    except (OSError, subprocess.TimeoutExpired):
        return dict(result, state="unavailable")
    if reply.returncode == 2:
        raise ValueError("Invalid, encrypted or oversized PDF.")
    if reply.returncode != 0:
        return dict(result, state="unavailable")
    return {**result, **json.loads(reply.stdout), "state": "parsed"}
