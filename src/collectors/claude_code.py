from src.collectors.base import derive_prompt, object_fields, parse_lines, token_metadata


def records(payload, path, state=None, analyze_tasks=False):
    state = {} if state is None else state
    messages = {}
    for row in parse_lines(payload):
        if analyze_tasks and row.get("type") == "user":
            content = object_fields(row.get("message")).get("content")
            if isinstance(content, list):
                content = " ".join(item.get("text", "") for item in content
                                   if isinstance(item, dict) and item.get("type") == "text"
                                   and isinstance(item.get("text"), str))
            state["derived"] = derive_prompt(content)
        if row.get("type") != "assistant":
            continue
        message = object_fields(row.get("message"))
        usage = object_fields(message.get("usage"))
        if not message.get("id") or not usage:
            continue
        session = row.get("sessionId") or path.stem
        identifier = f"{session}:{message['id']}"
        tokens = token_metadata({
            **usage, "cached_input_tokens": usage.get("cache_read_input_tokens"),
            "cache_creation_tokens": usage.get("cache_creation_input_tokens"),
        })
        parts = [tokens[field] for field in
                 ("input_tokens", "output_tokens", "cached_input_tokens", "cache_creation_tokens")]
        if all(part is not None for part in parts):
            tokens["total_tokens"] = sum(parts)
        derived = state.get("derived", {}) if analyze_tasks else {}
        messages[identifier] = dict(source_event_id=identifier, session_id=session,
                                    timestamp=row.get("timestamp"), model_id=message.get("model"),
                                    environment="Claude Code", task_category=derived.get("category"),
                                    derived=derived, data_confidence="provider log", **tokens)
    return messages.values()
