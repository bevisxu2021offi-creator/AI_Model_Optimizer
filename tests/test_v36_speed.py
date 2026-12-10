"""O6: speed promises that fail the build when broken.

- Reading what the app needs from an attachment (size, pixels, pages) takes under a second for files up to 12 MB.
- The popup's suggestion speed is checked in tests/test_v36_popup_suggest.py.
"""
import io
import random
import time

import pytest
from PIL import Image

from src.attachments import MAX_BYTES, describe_image, describe_pdf, page_hint


def png_near_the_limit():
    side = 1990  # random pixels do not compress: about 3 bytes each, so just under 12 MB
    image = Image.frombytes("RGB", (side, side), random.Random(1).randbytes(side * side * 3))
    raw = io.BytesIO()
    image.save(raw, "PNG", compress_level=0)
    return raw.getvalue()


def pdf_near_the_limit(pages=200):
    body = [b"%PDF-1.7\n", b"1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj\n"]
    kids = " ".join(f"{3 + i} 0 R" for i in range(pages)).encode()
    body.append(b"2 0 obj << /Type /Pages /Kids [" + kids + b"] /Count " + str(pages).encode() + b" >> endobj\n")
    for i in range(pages):
        body.append(f"{3 + i} 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] >> endobj\n".encode())
    filler = MAX_BYTES - 200_000 - sum(map(len, body))
    body.append(f"{3 + pages} 0 obj << /Length {filler} >> stream\n".encode() + b"0" * filler + b"\nendstream endobj\n")
    offset = sum(map(len, body))
    body.append(b"xref\n0 1\n0000000000 65535 f \ntrailer << /Root 1 0 R /Size 1 >>\nstartxref\n"
                + str(offset).encode() + b"\n%%EOF\n")
    return b"".join(body)


@pytest.mark.parametrize("kind", ["png", "pdf"])
def test_reading_a_12_mb_attachment_takes_under_a_second(kind):
    raw = png_near_the_limit() if kind == "png" else pdf_near_the_limit()
    assert 11_000_000 < len(raw) <= MAX_BYTES
    started = time.perf_counter()
    if kind == "png":
        assert describe_image(raw)["width"] == 1990
    else:
        describe_pdf(raw, parse=True)   # what the home page does with an uploaded PDF
        assert page_hint(raw) == 200
    assert time.perf_counter() - started < 1.0
