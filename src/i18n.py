"""Interface text in Chinese (default) and English.

t("key", **values) returns the string for the language chosen in the sidebar. ROUTER_LANG=en|zh sets
the default. Keys missing from the active language fall back to English, then to the key itself.
"""
import json
import os
from pathlib import Path
import re

LANGUAGES = {"zh": "中文", "en": "English"}
STATE_KEY = "lang"

# The text itself is data: src/strings.json ("strings": key -> {"zh", "en"}; "routing_modes"; "errors_zh").
_TEXT = json.loads((Path(__file__).with_name("strings.json")).read_text(encoding="utf-8"))
STRINGS = _TEXT["strings"]
ROUTING_MODES = _TEXT["routing_modes"]   # plain-language names for the routing modes (B5)
ERRORS_ZH = _TEXT["errors_zh"]           # English messages from the core modules, shown translated
ERROR_PATTERNS_ZH = [
    (re.compile(r"^(\w+) must be a nonnegative integer\.$"), "{0} 必须是非负整数。"),
    (re.compile(r"^(\w+) must be finite and nonnegative\.$"), "{0} 必须是有限的非负数。"),
]


def _session():
    try:
        import streamlit as st
        return st.session_state
    except Exception:  # pragma: no cover - outside Streamlit
        return {}


def default_language(locale=None):
    """ROUTER_LANG if set; otherwise the browser's language (zh-* → Chinese, anything else → English);
    Chinese when the browser does not say."""
    value = os.environ.get("ROUTER_LANG", "").lower()
    if value in LANGUAGES:
        return value
    if locale:
        return "zh" if str(locale).lower().startswith("zh") else "en"
    return "zh"


def browser_locale():
    try:
        import streamlit as st
        return st.context.locale
    except Exception:
        return None


def lang():
    try:
        value = _session().get(STATE_KEY)
    except Exception:
        value = None
    return value if value in LANGUAGES else default_language()


def t(key, **values):
    entry = STRINGS.get(key)
    text = key if entry is None else entry.get(lang()) or entry.get("en") or key
    return text.format(**values) if values else text


def label(prefix, value):
    """Translate an option value such as a page key, priority or category; unknown values pass through."""
    key = f"{prefix}.{value}"
    return t(key) if key in STRINGS else str(value)


def routing_mode(value):
    entry = ROUTING_MODES.get(value)
    return entry.get(lang(), value) if entry else value


def error(message):
    """Translate an error raised by the core modules."""
    message = str(message)
    if lang() != "zh":
        return message
    if message in ERRORS_ZH:
        return ERRORS_ZH[message]
    for pattern, template in ERROR_PATTERNS_ZH:
        match = pattern.match(message)
        if match:
            return template.format(*match.groups())
    return message
