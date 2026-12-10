"""Design tokens (docs/UX_V3_3.md §1). Colours live here and nowhere else; CSS refers to them as var(--name).

Contrast ratios (WCAG 2.x) are in docs/UX_V3_3.md and checked by tests/test_v33_frame.py.
Names leave room for a dark set later: a dark theme would swap the values, not the names.
"""
from functools import lru_cache
from pathlib import Path

import streamlit as st

TOKENS = {
    "ink": "#16211F",
    "ink-muted": "#5B6B67",
    "canvas": "#F6F8F7",
    "surface": "#FFFFFF",
    "line": "#DCE3E0",
    "control-border": "#7A8884",
    "brand": "#0F6B5C",
    "brand-soft": "#E6F2EF",
    "caution": "#8A5A00",
    "caution-bg": "#FFF6E5",
    "danger": "#B42318",
}
SPACING = (4, 8, 12, 16, 24, 32, 48)
RADII = {"control": 8, "card": 12, "dialog": 16, "pill": 999}
FONT_BODY = '"IBM Plex Sans", "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif'
CSS_PATH = Path(__file__).with_name("theme.css")


def css_variables():
    lines = [f"  --{name}: {value};" for name, value in TOKENS.items()]
    lines += [f"  --space-{n}: {n}px;" for n in SPACING]
    lines += [f"  --radius-{name}: {px}px;" for name, px in RADII.items()]
    lines.append(f"  --font-body: {FONT_BODY};")
    return ":root {\n" + "\n".join(lines) + "\n}"


@lru_cache(maxsize=1)
def stylesheet():
    return f"<style>\n{css_variables()}\n{CSS_PATH.read_text(encoding="utf-8")}\n</style>"


def apply():
    """Inject the token variables and theme.css once per run (st.html with only a <style> takes no space).
    U6 / O1: Streamlit writes its own English inside every upload box; each box's label already says the limits,
    so the instructions are hidden and the button says "choose files" in the interface language."""
    from src.i18n import t
    st.html(stylesheet() + f"""<style>
      [data-testid="stFileUploaderDropzoneInstructions"] {{ display:none; }}
      [data-testid="stFileUploaderDropzone"] button > * {{ display:none; }}
      [data-testid="stFileUploaderDropzone"] button::after {{ content:"{t('v36.choose_files')}"; font-size:.875rem; }}
    </style>""")
