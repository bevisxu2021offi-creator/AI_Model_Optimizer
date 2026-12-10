"""O6: speed promises that fail the build when broken.

- Reading what the app needs from an attachment (size, pixels, pages) takes under a second for files up to 12 MB.
- On a chat site, the tag appears within 300 ms of the person stopping typing, at the 95th percentile.
"""
import io
import random
import re
import statistics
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


def test_the_tag_appears_within_300_ms_of_typing_stopping(tmp_path):
    from tests.test_v36_tag_a11y import tag_page

    with tag_page(tmp_path, "rgb(255, 255, 255)", "rgb(13, 13, 13)", "light") as (page, _, __):
        page.evaluate("""() => {
            window.lastKey = 0; window.shownAt = [];
            document.addEventListener('keydown', () => { window.lastKey = performance.now(); }, true);
            new MutationObserver(records => {
                if (records.some(r => [...r.addedNodes].some(n => n.matches?.('[data-optimizer-draft]'))))
                    window.shownAt.push(performance.now() - window.lastKey);
            }).observe(document.body, {childList: true, subtree: true});
        }""")
        box = page.locator("div.ProseMirror")
        box.click()
        delays = []
        for trial in range(20):
            page.evaluate("window.shownAt = []")
            page.keyboard.type(f" task {trial}: translate good morning into French", delay=20)
            for _ in range(40):
                page.wait_for_timeout(50)
                shown = page.evaluate("window.shownAt")
                if shown:
                    delays.append(shown[0])
                    break
        assert len(delays) >= 18, f"the tag appeared after {len(delays)} of 20 pauses"
        p95 = statistics.quantiles(delays, n=20)[-1]
        assert p95 < 300, (round(p95), [round(d) for d in sorted(delays)])
