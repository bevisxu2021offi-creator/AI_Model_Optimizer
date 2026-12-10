"""Task type detection for everyday requests, in Chinese and English.

classify(text) -> (category, confidence, method)

1. rules: weighted keyword and regex patterns. A clear winner gives a high confidence.
2. ml:    if no rule fires, the category head of the RouterBench text model. It was trained on English
          benchmark prompts, so it is only consulted for mostly-ASCII text.
3. default: otherwise, or when the model is unsure, "general" with a low confidence; the interface then
          asks the user to confirm the type.

The ML model is still used for quality and cost estimates; it no longer decides the category.
"""
import json
import re
from functools import lru_cache
from pathlib import Path

from src.config import CATEGORIES

# The rules, their weights, the tie-break order and the rule confidence floor live in shared/category_rules.json,
# which the Chrome extension reads too (extensions/chrome/shared.js is generated from it).
SHARED_RULES = Path(__file__).resolve().parents[1] / "shared/category_rules.json"
_SPEC = json.loads(SHARED_RULES.read_text(encoding="utf-8"))
RULE_CONFIDENCE_FLOOR = _SPEC["rule_confidence_floor"]
# The benchmark-trained head is overconfident on everyday text (it calls "Tell me a joke" code at 0.7),
# so only a clear prediction is accepted; anything else becomes general and the user is asked to confirm.
ML_CONFIDENCE_FLOOR = 0.85
DEFAULT_CONFIDENCE = 0.3
# Ties go to the more specific type: "explain this Python code" is code, "what is 17*23" is math.
PRIORITY = tuple(_SPEC["priority"])
# re.ASCII gives \b, \w and \d the same meaning as JavaScript, so both sides match the same text.
RULES = {name: [(rule["pattern"], rule["weight"], rule.get("case_sensitive", False)) for rule in rules]
         for name, rules in _SPEC["rules"].items()}
_COMPILED = {name: [(re.compile(pattern, re.ASCII | re.MULTILINE | (0 if exact else re.IGNORECASE)), weight)
                    for pattern, weight, exact in rules]
             for name, rules in RULES.items()}


def rule_scores(text):
    return {name: sum(weight for pattern, weight in rules if pattern.search(text))
            for name, rules in _COMPILED.items()}


def classify_rules(text):
    """The rules-only layer, identical to the extension's classifyRules(): (category, confidence, method).

    Returns method "rules" for a clear hit (top score ≥ 2), "hint" for a single weak hit, "none" otherwise.
    """
    text = str(text or "").strip()
    scores = rule_scores(text)
    ranked = sorted(scores, key=lambda name: (-scores[name], PRIORITY.index(name)))
    top, runner_up = scores[ranked[0]], scores[ranked[1]]
    if top >= 2:
        confidence = min(0.97, RULE_CONFIDENCE_FLOOR + 0.06 * (top - runner_up) + 0.02 * top)
        return ranked[0], round(confidence, 2), "rules"
    if top == 1:
        return ranked[0], 0.45, "hint"
    return "general", DEFAULT_CONFIDENCE, "none"


def _mostly_ascii(text):
    letters = [c for c in text if not c.isspace()]
    return bool(letters) and sum(ord(c) < 128 for c in letters) / len(letters) >= 0.8


@lru_cache(maxsize=1)
def _predictor():
    from src.ml.prediction import SNAPSHOT, PromptPredictor
    return PromptPredictor() if SNAPSHOT.exists() else None


def _ml(text):
    predictor = _predictor()
    if predictor is None:
        return None
    import numpy as np   # only the optional model needs it; the rules (and the Claude Code hook) do not

    probabilities, labels = predictor.category_probabilities([text])
    best = int(np.argmax(probabilities[0]))
    return str(labels[best]), float(probabilities[0][best])


def classify(text):
    """Return (category, confidence in [0, 1], method) where method is rules, ml or default."""
    text = str(text or "").strip()
    category, confidence, method = classify_rules(text)
    if method == "rules":
        return category, confidence, "rules"
    if _mostly_ascii(text) and len(text.split()) >= 3:
        predicted = _ml(text)
        if predicted and predicted[0] in CATEGORIES and predicted[1] >= ML_CONFIDENCE_FLOOR:
            return predicted[0], round(predicted[1], 2), "ml"
    if method == "hint":  # one weak hint is better than nothing, but still ask the user to confirm
        return category, confidence, "rules"
    return "general", DEFAULT_CONFIDENCE, "default"
