"""Token estimates for text whose provider did not report a count (the same formula as the Chrome extension).

See shared/token_estimate.json: CJK characters, ASCII words (plus an extra weight for long words), digits and
other symbols are counted separately. The method name is stored with each estimated record
(token_estimate_method) so reports can tell estimates apart.
"""
import json
import math
import re
from pathlib import Path

SPEC = json.loads((Path(__file__).resolve().parents[1] / "shared/token_estimate.json").read_text(encoding="utf-8"))
METHOD = SPEC["method"]
_CJK = re.compile(SPEC["cjk_pattern"])
_WEIGHTS = SPEC["weights"]


def features(text):
    """Counts in a fixed order; extensions/chrome/shared.js computes the same ones."""
    rest = _CJK.sub(" ", text)
    words = re.findall(r"[A-Za-z]+", rest)
    return {"cjk_char": len(_CJK.findall(text)), "word": len(words),
            "long_word_extra": sum(len(word) >= SPEC["long_word_letters"] for word in words),
            "digit": len(re.findall(r"[0-9]", rest)), "symbol": len(re.findall(r"[^\sA-Za-z0-9]", rest))}


def estimate_tokens(text):
    text = str(text or "")
    if not text.strip():
        return 0
    total = 0.0
    for name, count in features(text).items():  # same summation order as the JS version
        total += count * _WEIGHTS[name]
    return max(1, math.ceil(total))
