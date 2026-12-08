"""Task type detection for everyday requests, in Chinese and English.

classify(text) -> (category, confidence, method)

1. rules: weighted keyword and regex patterns. A clear winner gives a high confidence.
2. ml:    if no rule fires, the category head of the RouterBench text model. It was trained on English
          benchmark prompts, so it is only consulted for mostly-ASCII text.
3. default: otherwise, or when the model is unsure, "general" with a low confidence; the interface then
          asks the user to confirm the type.

The ML model is still used for quality and cost estimates; it no longer decides the category.
"""
import re
from functools import lru_cache

import numpy as np

from src.config import CATEGORIES

RULE_CONFIDENCE_FLOOR = 0.7
# The benchmark-trained head is overconfident on everyday text (it calls "Tell me a joke" code at 0.7),
# so only a clear prediction is accepted; anything else becomes general and the user is asked to confirm.
ML_CONFIDENCE_FLOOR = 0.85
DEFAULT_CONFIDENCE = 0.3
# Ties go to the more specific type: "explain this Python code" is code, "what is 17*23" is math.
PRIORITY = ("code", "math", "reasoning", "general", "knowledge")

_I = re.IGNORECASE
# (pattern, weight). 3 = decisive on its own, 2 = strong, 1 = supporting.
RULES = {
    "code": [
        (r"```|^\s*(def|class|import|from \w+ import|#include|public static|function)\b", 3),
        (r"\b(python|javascript|typescript|java|c\+\+|c#|golang|rust|ruby|php|swift|kotlin|scala|sql|bash|shell|"
         r"powershell|html|css|react|vue|angular|node(\.js)?|django|flask|pandas|numpy|docker|kubernetes|git|regex|"
         r"api|json|yaml|div|dom|npm|pip|webpack|vite)\b", 3),
        (r"\b\w*(error|exception)\b:|traceback|stack trace|segmentation fault|undefined is not|nullpointer|"
         r"syntaxerror|typeerror|valueerror|keyerror|indexerror", 3),
        (r"\b(code|coding|program|programming|script|function|method|class|bug|debug|compile|refactor|unit tests?|"
         r"implement|algorithm|repository|endpoint|query|component|dependency injection)\b", 2),
        (r"代码|编程|程序|函数|脚本|报错|调试|bug|组件|接口|算法实现|单元测试|重构|编译|数据库查询|查询语句|前端|后端", 2),
    ],
    "math": [
        (r"[0-9a-z)\]]\s*(\^|\*\*)\s*\d|[∫√∑∏π≤≥≠±÷×]|\d\s*[+\-*/×÷]\s*\d|=\s*-?\d|\b[a-z]\s*=\s*-?\d", 3),
        (r"\b(solve|equation|integral|integrate|derivative|differentiate|probability|calculate|compute|"
         r"determinant|matrix|eigen\w*|logarithm|polynomial|factorial|theorem|geometry|algebra|calculus|"
         r"statistics|variance|standard deviation|average speed|area of|percent(age)?)\b", 2),
        (r"方程|计算|求解|解一道|积分|导数|微分|概率|数学|几何|代数|矩阵|面积|体积|周长|平均数|方差|百分之|等于多少|多少度", 2),
        (r"\b(math|sum|product|how many|how much)\b", 1),
    ],
    "general": [
        (r"\b(write|draft|compose)\b.{0,30}\b(email|e-mail|letter|note|message|announcement|post|speech|toast|"
         r"invitation|cover letter|resume|cv)\b", 3),
        (r"\b(email|thank-you|thank you note|cover letter|proofread|polish|rewrite|rephrase|paraphrase|"
         r"summari[sz]e|summary|translate|translation|tl;dr|bullet points|grammar|tone)\b", 2),
        (r"邮件|写信|感谢信|道歉信|求职信|推荐信|润色|改写|总结|概括|摘要|翻译|起草|通知|文案|演讲稿|自我介绍|朋友圈", 3),
        (r"\b(write|draft)\b|写一(封|篇|段|份)|帮我写", 1),
    ],
    "knowledge": [
        # A factual question: "what is …", "why does …", or any short who/what/where…? question. One pattern,
        # so it never outweighs a decisive math or code signal such as "What is 17*23?".
        (r"\b(what|who|where|when|which)\s+(is|was|are|were|did|does)\b|\bwhy (is|are|do|does|did)\b|"
         r"^\s*(who|what|where|when|which|why)\b[^?]{0,120}\?\s*$", 2),
        (r"\b(explain|define|definition|describe|history of|tell me about|meaning of|capital of|how does .+ work)\b", 2),
        (r"是什么|什么是|是谁|谁(发明|写|是|创立)|哪里|哪一年|哪个国家|首都|为什么|解释|介绍一下|介绍|历史|原理|定义|含义", 2),
    ],
    "reasoning": [
        (r"\b(logic(al)?|puzzle|riddle|syllogism|deduce|deduction|infer|inference|premises?|"
         r"must be true|valid argument|argument valid|is this argument|truth[- ]teller|who (is|tells) (lying|the truth))\b", 3),
        (r"\bif\b.{1,60}\bthen\b|\bif\b.{1,80}\bwhat can (we|you) conclude\b|\bdoes it follow\b|\ball\b.{1,40}\bare\b.{1,60}\bsome\b", 2),
        (r"推理|逻辑|三段论|谜题|谜语|推断|推出|论证|前提|结论|真话|说谎|悖论|如果.{1,30}(那么|就)|所有.{1,20}都", 3),
    ],
}
_COMPILED = {name: [(re.compile(pattern, _I | re.MULTILINE), weight) for pattern, weight in rules]
             for name, rules in RULES.items()}


def rule_scores(text):
    return {name: sum(weight for pattern, weight in rules if pattern.search(text))
            for name, rules in _COMPILED.items()}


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
    probabilities, labels = predictor.category_probabilities([text])
    best = int(np.argmax(probabilities[0]))
    return str(labels[best]), float(probabilities[0][best])


def classify(text):
    """Return (category, confidence in [0, 1], method) where method is rules, ml or default."""
    text = str(text or "").strip()
    scores = rule_scores(text)
    ranked = sorted(scores, key=lambda name: (-scores[name], PRIORITY.index(name)))
    top, runner_up = scores[ranked[0]], scores[ranked[1]]
    if top >= 2:
        margin = top - runner_up
        confidence = min(0.97, RULE_CONFIDENCE_FLOOR + 0.06 * margin + 0.02 * top)
        return ranked[0], round(confidence, 2), "rules"
    if _mostly_ascii(text) and len(text.split()) >= 3:
        predicted = _ml(text)
        if predicted and predicted[0] in CATEGORIES and predicted[1] >= ML_CONFIDENCE_FLOOR:
            return predicted[0], round(predicted[1], 2), "ml"
    if top == 1:  # one weak hint is better than nothing, but still ask the user to confirm
        return ranked[0], 0.45, "rules"
    return "general", DEFAULT_CONFIDENCE, "default"
