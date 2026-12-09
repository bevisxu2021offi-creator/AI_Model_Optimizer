"""Which Chromium the browser tests use.

PLAYWRIGHT_CHROMIUM_EXECUTABLE points at an installed browser (for example
/Applications/Google Chrome.app/Contents/MacOS/Google Chrome). Without it, Playwright's own Chromium is used.
Only when neither exists are the browser tests skipped.
"""
import os


def launch_options(**extra):
    path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    return {**({"executable_path": path} if path else {"channel": "chromium"}), **extra}


def branded_chrome(path):
    """Google Chrome itself (not Chromium, not Chrome for Testing): since version 137 it ignores --load-extension."""
    name = os.path.basename(path or "")
    return name in {"Google Chrome", "chrome.exe", "google-chrome", "google-chrome-stable"} and "for Testing" not in path


def extension_launch_options(**extra):
    """Like launch_options, but never branded Chrome: Playwright's Chromium is used instead."""
    path = os.environ.get("PLAYWRIGHT_CHROMIUM_EXECUTABLE")
    if path and not branded_chrome(path):
        return {"executable_path": path, **extra}
    return {"channel": "chromium", **extra}


def missing(problem):
    """True when the failure only means no browser is installed (so the test may skip)."""
    return "Executable doesn't exist" in str(problem) or "executable doesn't exist" in str(problem).lower()


EXTENSION_SKIP_REASON = ("Extension tests need Chromium or Chrome for Testing (Google Chrome 137+ cannot load an "
                         "unpacked extension from the command line): run `python -m playwright install chromium`, "
                         "or point PLAYWRIGHT_CHROMIUM_EXECUTABLE at Chromium / Chrome for Testing.")
SKIP_REASON = ("No Chromium for the browser tests: run `python -m playwright install chromium`, or set "
               "PLAYWRIGHT_CHROMIUM_EXECUTABLE to an installed Chrome.")
