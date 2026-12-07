import re

from src.config import CATEGORIES  # noqa: F401  (re-exported for existing imports)


def analyze(task):
    rules = {
        "code": r"\b(python|sql|javascript|debug|code|coding)\b|编程|代码",
        "math": r"\b(probability|statistics|calculus|equation|math)\b|概率|数学|统计",
        "knowledge": r"\b(explain|define|summarize|research)\b|解释|总结|研究",
        "reasoning": r"\b(logic|deduce|puzzle|reasoning)\b|推理|逻辑",
    }
    category = next((name for name, pattern in rules.items()
                     if re.search(pattern, task, re.IGNORECASE)), "general")
    tools = []
    if re.search(r"browse|search the web|search online|current price|live data|联网", task, re.I):
        tools.append("web")
    if re.search(r"(edit|modify|create|generate).*\b(pdf|pptx|spreadsheet|docx|file)\b|编辑文件", task, re.I):
        tools.append("file editing")
    return category, tools


def difficulty(task):
    complex_prompt = len(task.split()) >= 40 or re.search(
        r"\b(complex|multi-step|refactor)\b|复杂|多步骤", task, re.I
    )
    return "complex" if complex_prompt else "standard"
