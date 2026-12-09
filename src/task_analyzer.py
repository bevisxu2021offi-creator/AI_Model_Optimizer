"""Shared task requirements and demand rules."""
import json
from pathlib import Path
import re

from src.config import CATEGORIES  # noqa: F401  existing public import

RULES = json.loads((Path(__file__).resolve().parents[1] / "shared/task_rules.json").read_text(encoding="utf-8"))
TOOLS = {name: re.compile(pattern, re.I | re.ASCII) for name, pattern in RULES["tools"].items()}
PATTERNS = {key: re.compile(value, re.I | re.ASCII | re.M) for key, value in RULES.items()
            if isinstance(value, str)}


def required_tools(task):
    return [name for name, pattern in TOOLS.items() if pattern.search(task)]


def difficulty(task):
    complex_prompt = len(task.split()) >= 40 or re.search(
        r"\b(complex|multi-step|refactor)\b|复杂|多步骤", task, re.I
    )
    return "complex" if complex_prompt else "standard"


def _size(task):
    """Words for mostly-Latin text, characters / 2 for CJK text."""
    return len(task.split()) + sum("一" <= c <= "鿿" for c in task) / 2


def demand(task, category):
    """'high', 'normal' or 'low': how strong a model the task calls for."""
    size = _size(task)
    if (PATTERNS["high_demand"].search(task) or len(PATTERNS["formula"].findall(task)) >= 5
            or len(PATTERNS["step"].findall(task)) >= 5
            or category == "code" and len(task.splitlines()) >= 25):
        return "high"
    if PATTERNS["short_verse"].search(task) and size <= 20:
        return "low"
    if PATTERNS["short_rewrite"].search(task) and not PATTERNS["rich_rewrite"].search(task) and size <= 30:
        return "low"
    if category == "knowledge" and size <= 16:
        return "low"
    if category == "math" and size <= 20 and re.search(r"[0-9]", task):
        return "low"
    return "normal"
