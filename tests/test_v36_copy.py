"""U7: words a first-time user would not understand never appear in the app or the extension."""
import json
from pathlib import Path
import re

ROOT = Path(__file__).resolve().parents[1]
ZH = ("入口", "口径", "快照", "回放", "增强", "零增量")
EN = re.compile(r"\b(entry|entries|snapshot|replay(ed)?)\b", re.I)
# Kept on purpose: the routing page's help names the original method terms for researchers.
ALLOWED = {"route.mode.help", "set.bulk.caption"}


def visible_text():
    app = json.loads((ROOT / "src/strings.json").read_text(encoding="utf-8"))["strings"]
    for key, value in app.items():
        if key not in ALLOWED:
            yield "app:" + key, value["zh"], value["en"]
    folder = ROOT / "extensions/chrome/_locales"
    zh = json.loads((folder / "zh_CN/messages.json").read_text(encoding="utf-8"))
    en = json.loads((folder / "en/messages.json").read_text(encoding="utf-8"))
    for key in zh:
        yield "extension:" + key, zh[key]["message"], en[key]["message"]


def test_no_jargon_in_visible_text():
    found = [(key, word) for key, zh, en in visible_text() for word in ZH if word in zh]
    found += [(key, EN.search(en)[0]) for key, _, en in visible_text() if EN.search(en)]
    assert not found, found


def test_the_guide_lists_every_banned_word():
    guide = (ROOT / "docs/COPY_GUIDE.md").read_text(encoding="utf-8")
    assert all(word in guide for word in ZH)
