"""Extension text (spec 4.6, X1/X4): every string comes from _locales, in Chinese and English."""
import json
import re
from pathlib import Path

EXTENSION = Path(__file__).resolve().parents[1] / "extensions/chrome"


def messages(locale):
    return json.loads((EXTENSION / f"_locales/{locale}/messages.json").read_text(encoding="utf-8"))


def test_both_languages_have_the_same_keys():
    assert set(messages("zh_CN")) == set(messages("en"))
    assert json.loads((EXTENSION / "manifest.json").read_text(encoding="utf-8"))["default_locale"] == "en"


def test_every_key_used_exists():
    known = set(messages("en"))
    html = (EXTENSION / "sidepanel.html").read_text(encoding="utf-8") + (EXTENSION / "install.html").read_text(encoding="utf-8")
    used = set(re.findall(r'data-i18n(?:-placeholder)?="([A-Za-z]+)"', html))
    script = (EXTENSION / "sidepanel.js").read_text(encoding="utf-8")
    used |= set(re.findall(r'msg\("([A-Za-z]+)"[,)]', script))
    for call in re.findall(r"msg\(([^;]*)", script):   # keys chosen inside msg(...), e.g. by a condition
        used |= set(re.findall(r'"([a-z]+[A-Z][A-Za-z]*)"', call))
    assert used and used <= known, used - known


def test_no_developer_wording_or_hard_coded_english():
    html = (EXTENSION / "sidepanel.html").read_text(encoding="utf-8")
    for phrase in ("queued", "Retry sync", "Clear pending queue", "Bridge port", "App port", "Pairing code"):
        assert phrase not in html + (EXTENSION / "sidepanel.js").read_text(encoding="utf-8")
    visible = re.sub(r"<[^>]+>", " ", re.sub(r"<(script|style)[^>]*>.*?</\1>", "", html, flags=re.S))
    words = set(re.findall(r"[A-Za-z]{3,}", visible)) - {"AI", "Optimizer", "ChatGPT", "Claude", "Gemini"}
    assert not words, words
