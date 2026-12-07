"""Metadata projection for Gemini CLI session JSONL."""
from src.collectors.base import derive_prompt, object_fields, parse_lines, token_metadata


def records(payload, path, state=None, analyze_tasks=False):
    state = {} if state is None else state
    session = state.get("session")
    for row in parse_lines(payload):
        metadata = object_fields(row.get("$set"))
        session = metadata.get("sessionId") or row.get("sessionId") or session
        if analyze_tasks and row.get("type") == "user":
            content = row.get("content")
            if isinstance(content, list):
                content = " ".join(part["text"] for part in content
                                   if isinstance(part, dict) and isinstance(part.get("text"), str))
            state["derived"] = derive_prompt(content)
        tokens = object_fields(row.get("tokens"))
        message_id = row.get("id")
        if row.get("type") != "gemini" or not tokens or not isinstance(message_id, str):
            continue
        values = token_metadata({
            "input_tokens": tokens.get("input"), "output_tokens": tokens.get("output"),
            "cached_input_tokens": tokens.get("cached"), "reasoning_tokens": tokens.get("thoughts"),
            "total_tokens": tokens.get("total"),
        })
        if not values.get("token_measurement"):
            continue
        derived = state.get("derived", {}) if analyze_tasks else {}
        yield dict(source_event_id=f"{session or path.stem}:{message_id}", session_id=session,
                   model_id=row.get("model"), timestamp=row.get("timestamp"), environment="Gemini CLI",
                   task_category=derived.get("category"), derived=derived, **values)
    state["session"] = session
