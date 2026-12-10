"""Prompt-submit hook for Claude Code, Codex CLI and Gemini CLI (V3.6 C1, C2, C4): one line for the person when
another model of the same family fits better.

Reads the hook's JSON on stdin (all three put the question in the documented `prompt` field) and decides on this
computer with the app's own rules: src.classifier, src.task_analyzer, src.web_routes. Nothing is written to disk,
logged or sent. Only `systemMessage` is printed: Claude Code and Codex put plain stdout and additionalContext into
the model's context, and Gemini CLI accepts nothing but one JSON object on stdout. It never blocks: on any error it
exits 0 silently.

Where the current model comes from:
- Claude Code (https://code.claude.com/docs/en/hooks): the input has no model. ANTHROPIC_MODEL, then
  .claude/settings.local.json, .claude/settings.json in the project, then ~/.claude/settings.json.
- Codex (https://learn.chatgpt.com/docs/hooks, UserPromptSubmit): the input's `model` field.
- Gemini CLI (https://geminicli.com/docs/hooks/, BeforeAgent): the input has no model. GEMINI_MODEL, then
  model.name in .gemini/settings.json in the project, then ~/.gemini/settings.json.
"""
import json
import os
from pathlib import Path
import re
import sys

ROOT = Path(__file__).resolve().parents[2]
# The plan whose models each tool can pick with /model; the evidence (shared/plan_tiers.json) is per plan.
CLIENTS = {"claude-code": "claude-pro", "codex": "chatgpt-plus", "gemini": "google-ai-pro"}
ALIASES = {"best": "opus"}
TEXT = {
    "zh": {"lighter": "建议：这题用 {pick} 就够（现在是 {current}），能省下用量。{how}",
           "stronger": "建议：这题较难，换 {pick} 更稳（现在是 {current}）。{how}",
           "tier": "建议：这题适合 {pick} 档。{how}",
           "alias": "输入 /model {alias} 切换", "picker": "输入 /model 选择它"},
    "en": {"lighter": "Tip: {pick} is enough for this one (now {current}) and uses less of your limit. {how}",
           "stronger": "Tip: this one is hard; {pick} is safer (now {current}). {how}",
           "tier": "Tip: this one suits {pick}. {how}",
           "alias": "Type /model {alias} to switch", "picker": "Type /model to pick it"},
}


def _setting(paths, read):
    for path in paths:
        try:
            value = read(json.loads(path.read_text(encoding="utf-8")))
        except (OSError, ValueError, AttributeError, TypeError):
            continue
        if isinstance(value, str) and value:
            return value
    return None


def configured_model(cwd, home=Path.home(), environ=os.environ, client="claude-code"):
    """The model the tool was set to, or None. Session-only switches are not visible."""
    if client == "gemini":
        project = [Path(cwd) / ".gemini/settings.json"] if cwd else []
        return environ.get("GEMINI_MODEL") or _setting([*project, home / ".gemini/settings.json"],
                                                       lambda data: data.get("model", {}).get("name"))
    if environ.get("ANTHROPIC_MODEL"):
        return environ["ANTHROPIC_MODEL"]
    project = [Path(cwd) / ".claude/settings.local.json", Path(cwd) / ".claude/settings.json"] if cwd else []
    return _setting([*project, home / ".claude/settings.json"], lambda data: data.get("model"))


def family_of(model):
    """opus / sonnet / haiku / fable from an alias or full model name; None for default, opusplan and others."""
    if not model:
        return None
    name = ALIASES.get(model.lower(), model.lower())
    found = re.fullmatch(r"(?:claude-)?(opus|sonnet|haiku|fable)(?:[-\[].*)?", name)
    return found[1] if found else None


def _names(client, plan, plans):
    """{model ID: the name shown}. Claude's plan lists families (Opus, Sonnet, Haiku); the others list models."""
    from src import web_routes
    if client == "claude-code":
        found = {m["model"]: re.search(r"\b(Opus|Sonnet|Haiku)\b", m["quote"]) for m in plans()[plan]["models"]}
        return {model: match[1] for model, match in found.items() if match}
    shown = web_routes.NAMES
    return {m["model"]: shown.get(m["model"], m["model"]) for m in plans()[plan]["models"]}


def _current(client, names, model):
    if client == "claude-code":
        family = family_of(model)
        return next((m for m, name in names.items() if name.lower() == family), None)
    key = (model or "").lower().removeprefix("models/")
    return next((m for m in names if m.lower() == key), None)


def suggestion(prompt, cwd, home=Path.home(), environ=os.environ, client="claude-code", model=None):
    """The message to show, or None (same model, evidence cannot tell them apart, or nothing to say)."""
    sys.path.insert(0, str(ROOT))
    from src.access import plans
    from src.classifier import classify_rules
    from src.task_analyzer import demand
    from src.web_routes import TIERS, tier_order, vs_current

    text = prompt.strip()
    if not text or text.startswith("/"):
        return None
    plan = CLIENTS[client]
    category = classify_rules(text)[0]
    profile = {"category": category, "demand": demand(text, category)}
    names = _names(client, plan, plans)
    models = list(names)
    order = tier_order(plan, profile, models)
    if not order:
        return None
    data = TIERS["plans"][plan][category]
    rows = [{"model": m, "family": None, "host": client, "plan": plan, "prior": data[m]["prior"],
             "prior_width": data[m]["half_width"]} for m in models]
    pick = rows[order[0]]
    current = _current(client, names, model if client == "codex" else configured_model(cwd, home, environ, client))
    relation = vs_current(pick, rows, profile, client, current or "")
    language = "en" if sum(ch.isascii() for ch in text) / len(text) > 0.8 else "zh"
    words = {"pick": names[pick["model"]], "current": names[current] if current else ""}
    words["how"] = TEXT[language]["alias" if client == "claude-code" else "picker"].format(alias=words["pick"].lower())
    if relation == "unknown":
        return TEXT[language]["tier"].format(**words)
    if relation != "switch":
        return None
    cheaper = data[pick["model"]]["price"] < data[current]["price"]
    return TEXT[language]["lighter" if cheaper else "stronger"].format(**words)


def main(argv=sys.argv[1:]):
    try:
        client = argv[argv.index("--client") + 1] if "--client" in argv else "claude-code"
        event = json.loads(sys.stdin.read() or "{}")
        prompt, cwd, model = event.get("prompt"), event.get("cwd"), event.get("model")
        message = suggestion(prompt, cwd if isinstance(cwd, str) else None, client=client,
                             model=model if isinstance(model, str) else None) if isinstance(prompt, str) else None
        if message:
            sys.stdout.write(json.dumps({"systemMessage": message}, ensure_ascii=False))
    except BaseException:   # never block or disturb the person's prompt
        pass
    return 0


if __name__ == "__main__":
    sys.exit(main())
