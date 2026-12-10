"""Copy shared/*.json into the Chrome extension, which must stay self-contained (users copy only that folder).
See src/catalog/shared_files.py.

    python scripts/sync_shared.py          # write extensions/chrome/shared_data.js
    python scripts/sync_shared.py --check  # exit 1 if it is out of date (tests and CI run this)
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.catalog.shared_files import DATA_FILE, ROOT, shared_data  # noqa: E402

if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(0 if DATA_FILE.exists() and DATA_FILE.read_text(encoding="utf-8") == shared_data() else 1)
    DATA_FILE.write_text(shared_data(), encoding="utf-8")
    print("wrote", DATA_FILE.relative_to(ROOT))
