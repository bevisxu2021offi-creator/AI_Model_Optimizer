"""ChatGPT data export (Settings → Data controls → Export data): conversations.json, a message tree per
conversation. Each assistant message's metadata.model_slug names the model. Tokens are estimates."""
from datetime import datetime, timezone

from src.collectors.base import derive_prompt
from src.collectors.exports import documents, event_id, save
from src.tokens import METHOD, estimate_tokens

SOURCE = "ChatGPT export"


def _text(message):
    parts = (message.get("content") or {}).get("parts") or []
    return " ".join(part for part in parts if isinstance(part, str))


def _stamp(value):
    return datetime.fromtimestamp(value, timezone.utc).isoformat() if isinstance(value, (int, float)) else None


def records(conversations):
    for conversation in conversations:
        mapping = conversation.get("mapping") or {}
        conversation_id = conversation.get("id") or conversation.get("conversation_id") or ""
        for node_id, node in mapping.items():
            message = node.get("message") or {}
            if (message.get("author") or {}).get("role") != "assistant":
                continue
            reply = _text(message)
            if not reply.strip():
                continue
            parent, prompt = node.get("parent"), ""
            while parent in mapping:   # nearest user message above it (tool and system steps are skipped)
                above = mapping[parent].get("message") or {}
                if (above.get("author") or {}).get("role") == "user":
                    prompt = _text(above)
                    break
                parent = mapping[parent].get("parent")
            derived = derive_prompt(prompt)
            yield dict(source_event_id=event_id(SOURCE, conversation_id, message.get("id") or node_id),
                       session_id=event_id(SOURCE, conversation_id), timestamp=_stamp(message.get("create_time")),
                       model_id=(message.get("metadata") or {}).get("model_slug"), environment="ChatGPT",
                       task_category=derived.get("category"), input_tokens=estimate_tokens(prompt),
                       output_tokens=estimate_tokens(reply), total_tokens=estimate_tokens(prompt) + estimate_tokens(reply), token_measurement="estimated",
                       token_estimate_method=METHOD, data_confidence="Official export")


def import_export(db, payload, filename):
    rows = [row for document in documents(payload, filename) for row in records(document)]
    return save(db, SOURCE, rows)
