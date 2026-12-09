"""Claude data export (claude.ai or desktop: Settings → Privacy → Export data; the mobile app cannot start
one). conversations.json lists conversations with chat_messages (sender human/assistant).

The messages carry no model field in the format this parser was written against, so the model is recorded as
unknown. That has not been checked against a real export (none was available): 未验证."""
from datetime import datetime, timezone

from src.collectors.base import derive_prompt
from src.collectors.exports import documents, event_id, save
from src.tokens import METHOD, estimate_tokens

SOURCE = "Claude export"


def _text(message):
    if isinstance(message.get("text"), str) and message["text"]:
        return message["text"]
    return " ".join(part.get("text", "") for part in message.get("content") or []
                    if isinstance(part, dict) and part.get("type") == "text")


def _stamp(value):
    try:
        return datetime.fromisoformat(str(value).replace("Z", "+00:00")).astimezone(timezone.utc).isoformat()
    except ValueError:
        return None


def records(conversations):
    for conversation in conversations:
        prompt = ""
        for message in conversation.get("chat_messages") or []:
            if message.get("sender") == "human":
                prompt = _text(message)
                continue
            if message.get("sender") != "assistant" or not _text(message).strip():
                continue
            derived = derive_prompt(prompt)
            model = message.get("model")  # not present in the known format; kept if a future export adds it
            yield dict(source_event_id=event_id(SOURCE, conversation.get("uuid"), message.get("uuid")),
                       session_id=event_id(SOURCE, conversation.get("uuid")), timestamp=_stamp(message.get("created_at")),
                       model_id=model if isinstance(model, str) else None, environment="Claude",
                       task_category=derived.get("category"), input_tokens=estimate_tokens(prompt),
                       output_tokens=estimate_tokens(_text(message)), total_tokens=estimate_tokens(prompt) + estimate_tokens(_text(message)), token_measurement="estimated",
                       token_estimate_method=METHOD,
                       data_confidence="Official export" if isinstance(model, str)
                       else "Official export; model not recorded")


def import_export(db, payload, filename):
    rows = [row for document in documents(payload, filename) for row in records(document)]
    return save(db, SOURCE, rows)
