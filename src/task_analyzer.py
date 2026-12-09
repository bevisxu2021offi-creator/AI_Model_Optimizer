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
    if re.search((r"browse|search the web|search online|current price|live data|联网|最新(消息|新闻)|今天的新闻|实时"
                  r"|(今天|明天|现在|今晚|这周|本周).{0,6}(天气|气温)|天气(怎么样|如何|预报)"
                  r"|\bweather (like )?(today|tomorrow|now|this week)|weather forecast|what's the weather"
                  r"|\b(latest|today's) news\b|stock price"), task, re.I):
        tools.append("web")
    if re.search(r"(edit|modify|create|generate).*\b(pdf|pptx|spreadsheet|docx|file)\b|编辑文件", task, re.I):
        tools.append("file editing")
    return category, tools


def difficulty(task):
    complex_prompt = len(task.split()) >= 40 or re.search(
        r"\b(complex|multi-step|refactor)\b|复杂|多步骤", task, re.I
    )
    return "complex" if complex_prompt else "standard"


# How much model a task needs (V3.4 stage 4). Written from the 30 tasks in experiments/v3_4/tier_tasks.csv and
# general vocabulary only; the 20 held-out tasks (tier_tasks_holdout.csv) were committed before these rules and
# are used once, to check them. "high": proofs, concurrency, distributed or architecture design.
# "low": short translations, short rewrites, short factual questions, plain arithmetic, very short verse.
HIGH_DEMAND = re.compile(
    r"证明|求证|\b(prove|proof)\b|死锁|多线程|并发|无锁|竞态|lock-free|memory ordering|\b(deadlock|concurren\w+|multithread\w*|race conditions?)\b"
    r"|分布式|一致性协议|高可用|高并发|\b(distributed|consensus|high[- ]availability)\b|架构|系统设计|system design|\barchitecture\b", re.I)
SHORT_REWRITE = re.compile(r"翻译|translate|润色|改写|改得|礼貌|\b(rewrite|rephrase|proofread|polite\w*|friendl\w+)\b", re.I)
RICH_REWRITE = re.compile(r"营销|语气|文学|\b(marketing|literary|tone of voice)\b", re.I)
SHORT_VERSE = re.compile(r"俳句|短诗|\b(haiku|limerick)\b", re.I)


def _size(task):
    """Words for mostly-Latin text, characters / 2 for CJK text: a rough length in 'words'."""
    cjk = sum("一" <= c <= "鿿" for c in task)
    return len(task.split()) + cjk / 2 if cjk else len(task.split())


def demand(task, category):
    """'high', 'normal' or 'low': how strong a model the task calls for."""
    size = _size(task)
    if HIGH_DEMAND.search(task):
        return "high"
    if SHORT_VERSE.search(task) and size <= 20:
        return "low"
    if SHORT_REWRITE.search(task) and not RICH_REWRITE.search(task) and size <= 30:
        return "low"
    if category == "knowledge" and size <= 16:
        return "low"
    if category == "math" and size <= 20 and re.search(r"\d", task):
        return "low"
    return "normal"
