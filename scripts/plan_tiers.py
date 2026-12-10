"""Write shared/plan_tiers.json from the newest bundled catalog (see src/catalog/shared_files.py).

    python scripts/plan_tiers.py          # rewrite
    python scripts/plan_tiers.py --check  # exit 1 if it is out of date (tests and CI run this)

A catalog apply or rollback rewrites it for the version in use, so this is only needed after editing the data.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.catalog.shared_files import ROOT, TIERS_FILE, plan_tiers  # noqa: E402

if __name__ == "__main__":
    if "--check" in sys.argv:
        sys.exit(0 if TIERS_FILE.exists() and TIERS_FILE.read_text(encoding="utf-8") == plan_tiers() else 1)
    TIERS_FILE.write_text(plan_tiers(), encoding="utf-8")
    print("wrote", TIERS_FILE.relative_to(ROOT))
