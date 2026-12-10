"""Claude Code UserPromptSubmit hook (V3.6 C1, C2): one line for the person when another Claude model fits better.

Reads the hook's JSON on stdin (the question is the documented `prompt` field) and decides on this computer with
the app's own rules: src.classifier, src.task_analyzer, src.web_routes. Standard library only; nothing is written
to disk, logged or sent. Only `systemMessage` is used, because plain stdout and additionalContext both go into
Claude's context (https://code.claude.com/docs/en/hooks). It never blocks: on any error it exits 0 silently.

The hook input carries no model. The model is read where /model and the settings put it, in Claude Code's order:
ANTHROPIC_MODEL, then .claude/settings.local.json, .claude/settings.json in the project, then ~/.claude/settings.json.
"""
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
PLAN = "claude-pro"   # Opus, Sonnet and Haiku: the models every paid plan can pick with /model
ALIASES = {"best": "opus"}
TEXT = {
    "zh": {"lighter": "建议：这题用 {pick} 就够（现在是 {current}），能省下用量。输入 /model {alias} 切换",
           "stronger": "建议：这题较难，换 {pick} 更稳（现在是 {current}）。输入 /model {alias} 切换",
           "tier": "建议：这题适合 {pick} 档。输入 /model {alias} 切换"},
    "en": {"lighter": "Tip: {pick} is enough for this one (now {current}) and uses less of your limit. "
                      "Type /model {alias} to switch",
           "stronger": "Tip: this one is hard; {pick} is safer (now {current}). Type /model {alias} to switch",
           "tier": "Tip: this one suits {pick}. Type /model {alias} to switch"},
}


def configured_model(cwd, home=Path.home(), environ=os.environ):
    """The model Claude Code was set to, or None. Session-only switches (the picker's "s") are not visible."""
    if environ.get("ANTHROPIC_MODEL"):
        return environ["ANTHROPIC_MODEL"]
    project = Path(cwd) if cwd else None
    files = ([project / ".claude/settings.local.json", project / ".claude/settings.json"] if project else [])
    for path in [*files, home / ".claude/settings.json"]:
        try:
            value = json.loads(path.read_text(encoding="utf-8")).get("model")
        except (OSError, ValueError, AttributeError):
            continue
        if isinstance(value, str) and value:
            return value
    return None


def family_of(model):
    """opus / sonnet / haiku / fable from an alias or full model name; None for default, opusplan and others."""
    if not model:
        return None
    name = ALIASES.get(model.lower(), model.lower())
    found = re.fullmatch(r"(?:claude-)?(opus|sonnet|haiku|fable)(?:[-\[].*)?", name)
    return found[1] if found else None


def suggestion(prompt, cwd, home=Path.home(), environ=os.environ):
    """The message to show, or None (same model, evidence cannot tell them apart, or nothing to say)."""
    sys.path.insert(0, str(ROOT))
    from src.access import plans
    from src.classifier import classify_rules
    from src.task_analyzer import demand
    from src.web_routes import TIERS, tier_order, vs_current

    text = prompt.strip()
    if not text or text.startswith("/"):
        return None
    category = classify_rules(text)[0]
    profile = {"category": category, "demand": demand(text, category)}
    families = {m["model"]: re.search(r"\b(Opus|Sonnet|Haiku)\b", m["quote"]) for m in plans()[PLAN]["models"]}
    models = [model for model, found in families.items() if found]
    order = tier_order(PLAN, profile, models)
    if not order:
        return None
    rows = [{"model": model, "family": None, "host": "claude-code", "plan": PLAN} for model in models]
    pick = rows[order[0]]
    name = {model: families[model][1] for model in models}
    current_family = family_of(configured_model(cwd, home, environ))
    current = next((model for model in models if name[model].lower() == current_family), None)
    relation = vs_current(pick, rows, profile, "claude-code", current or "")
    language = "en" if sum(ch.isascii() for ch in text) / len(text) > 0.8 else "zh"
    words = {"pick": name[pick["model"]], "alias": name[pick["model"]].lower(),
             "current": name[current] if current else ""}
    if relation == "unknown":
        return TEXT[language]["tier"].format(**words)
    if relation != "switch":
        return None
    data = TIERS["plans"][PLAN][category]
    cheaper = data[pick["model"]]["price"] < data[current]["price"]
    return TEXT[language]["lighter" if cheaper else "stronger"].format(**words)


def main():
    try:
        event = json.loads(sys.stdin.read() or "{}")
        prompt, cwd = event.get("prompt"), event.get("cwd")
        message = suggestion(prompt, cwd if isinstance(cwd, str) else None) if isinstance(prompt, str) else None
        if message:
            sys.stdout.write(json.dumps({"systemMessage": message}, ensure_ascii=False))
    except BaseException:   # never block or disturb the person's prompt
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
