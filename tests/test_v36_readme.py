"""U9: README screenshots exist and are no more than two versions behind the app (v3.6 allows v3.4 and newer)."""
import re
from pathlib import Path

from src.config import APP_VERSION

ROOT = Path(__file__).resolve().parents[1]


def test_readme_screenshots_are_recent_and_present():
    images = re.findall(r"!\[[^\]]*\]\(([^)]+)\)", (ROOT / "README.md").read_text(encoding="utf-8"))
    assert images, "README shows the app"
    major, minor = map(int, re.fullmatch(r"v(\d+)\.(\d+)", APP_VERSION).groups())
    for image in images:
        assert (ROOT / image).is_file(), image
        found = re.search(r"v(\d+)_(\d+)", image)
        assert found, f"{image}: put screenshots under a versioned folder such as QA/screenshots/v3_6/"
        assert (major * 100 + minor) - (int(found[1]) * 100 + int(found[2])) <= 2, f"{image} is too old"
