import json

from src.collectors.base import derive_prompt, digest, object_fields, parse_lines, token_metadata


def records(payload, path, state=None, analyze_tasks=False):
    state = {} if state is None else state
    session, model, effort, previous = (state.get("session", path.stem), state.get("model"),
                                       state.get("effort"), state.get("previous"))
    for row in parse_lines(payload):
        kind = row.get("type")
        event = object_fields(row.get("payload"))
        if kind == "session_meta":
            session = event.get("id") or session
        elif kind == "turn_context":
            model, effort = event.get("model"), event.get("effort")
        elif analyze_tasks and kind == "event_msg" and event.get("type") == "user_message":
            state["derived"] = derive_prompt(event.get("message"))
        elif kind == "event_msg" and event.get("type") == "token_count":
            info = object_fields(event.get("info"))
            total, usage = info.get("total_token_usage"), object_fields(info.get("last_token_usage"))
            if not usage or (total and total == previous):
                continue
            previous = total
            timestamp = row.get("timestamp")
            identity = digest(json.dumps([session, timestamp, total, usage], sort_keys=True).encode())
            tokens = token_metadata({**usage, "cached_input_tokens": usage.get("cached_input_tokens"),
                                     "reasoning_tokens": usage.get("reasoning_output_tokens")})
            derived = state.get("derived", {}) if analyze_tasks else {}
            yield dict(source_event_id=identity, session_id=session, timestamp=timestamp,
                       model_id=model, reasoning_mode=effort, environment="Codex",
                       task_category=derived.get("category"), derived=derived,
                       data_confidence="provider log", **tokens)
    state.update(session=session, model=model, effort=effort, previous=previous)
