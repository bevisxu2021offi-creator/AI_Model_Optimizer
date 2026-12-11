"""Shared task requirements and demand rules."""
import json
from pathlib import Path
import re

from src.config import CATEGORIES  # noqa: F401  existing public import

RULES = json.loads((Path(__file__).resolve().parents[1] / "shared/task_rules.json").read_text(encoding="utf-8"))
TOOLS = {name: re.compile(pattern, re.I | re.ASCII) for name, pattern in RULES["tools"].items()}
PATTERNS = {key: re.compile(value, re.I | re.ASCII | re.M) for key, value in RULES.items()
            if isinstance(value, str)}


def instruction(task):
    """The user's own request, without the material it works on: quoted text is dropped, and when the part before
    the first colon or line break asks to translate, rewrite or summarize, only that part is kept (U11)."""
    text = PATTERNS["quoted"].sub(" ", task)
    parts = re.split(r"[:：\n]", text, maxsplit=1)
    return parts[0] if len(parts) == 2 and PATTERNS["material_action"].search(parts[0]) else text


def required_tools(task):
    """Tools named in the request. Words like "today's weather" only count when the task is not a translation or
    rewrite of that text; explicit asks ("search the web", "联网") always count."""
    text = instruction(task)
    found = {name for name, pattern in TOOLS.items() if pattern.search(text)}
    if PATTERNS["web_implied"].search(text) and not PATTERNS["transform_action"].search(text):
        found.add("web")
    return sorted(found)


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
    if PATTERNS["proof"].search(task):  # a short textbook proof without the user's own conditions is normal (U15)
        textbook = (PATTERNS["classic_proof"].search(task) and size <= RULES["classic_proof_max_size"]
                    and not PATTERNS["custom_conditions"].search(task))
        return "normal" if textbook else "high"
    if PATTERNS["short_verse"].search(task) and size <= 20:
        return "low"
    if PATTERNS["short_rewrite"].search(task) and not PATTERNS["rich_rewrite"].search(task) and size <= 30:
        return "low"
    if category == "knowledge" and size <= 16:
        return "low"
    if category == "math" and size <= 20 and re.search(r"[0-9]", task):
        return "low"
    return "normal"
