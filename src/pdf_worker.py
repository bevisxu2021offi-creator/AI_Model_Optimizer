"""PDF worker. Document bytes and extracted text exist only in this process."""
import io
import json
import logging
import resource
import sys


def main():
    try:
        resource.setrlimit(resource.RLIMIT_CPU, (3, 3))
        resource.setrlimit(resource.RLIMIT_AS, (384 * 1024 * 1024,) * 2)
        resource.setrlimit(resource.RLIMIT_CORE, (0, 0))
        from pypdf import PdfReader
    except (ImportError, OSError, ValueError):
        return 3
    logging.disable(logging.CRITICAL)
    try:
        raw = sys.stdin.buffer.read(12_000_001)
        if len(raw) > 12_000_000:
            return 2
        pdf = PdfReader(io.BytesIO(raw), strict=True)
        if pdf.is_encrypted:
            return 2
        pages = len(pdf.pages)
        if not 0 < pages <= 100:
            return 2
        # A document is treated as potentially visual if any page lacks substantial text.
        text_layer = all(len(page.extract_text().strip()) >= 25 for page in pdf.pages)
    except MemoryError:
        return 3
    except Exception:
        return 2
    print(json.dumps({"pages": pages, "text_layer": text_layer}))
    return 0


if __name__ == "__main__":
    sys.exit(main())
