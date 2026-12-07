from src.collectors.base import object_fields, parse_lines, token_metadata


def records(payload, path):
    messages = {}
    for row in parse_lines(payload):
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
        messages[identifier] = dict(source_event_id=identifier, session_id=session,
                                    timestamp=row.get("timestamp"), model_id=message.get("model"),
                                    environment="Claude Code", data_confidence="provider log", **tokens)
    return messages.values()
