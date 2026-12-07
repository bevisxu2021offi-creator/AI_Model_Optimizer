import csv
import io
import json
import math
from datetime import datetime, timezone

from src.collectors.base import FIELDS, TOKEN_FIELDS, digest


TEXT_FIELDS = set(FIELDS) - {*TOKEN_FIELDS, "retry_count", "success_status",
                             "actual_cost", "estimated_cost", "duration", "quality_score"}


def records(payload, extension):
    text = payload.decode("utf-8-sig")
    rows = list(csv.DictReader(io.StringIO(text))) if extension == "csv" else json.loads(text)
    if not isinstance(rows, list) or not rows:
        raise ValueError("Provide a nonempty CSV or a JSON array.")
    for row in rows:
        if not isinstance(row, dict) or not row.get("timestamp"):
            raise ValueError("Every usage event needs an ISO 8601 timestamp with timezone.")
        stamp = datetime.fromisoformat(row["timestamp"])
        if stamp.tzinfo is None:
            raise ValueError("Timestamps need a timezone.")
        clean = {field: row[field] for field in FIELDS
                 if field in row and row[field] is not None and row[field] != ""}
        clean["timestamp"] = stamp.astimezone(timezone.utc).isoformat()
        if any(not isinstance(clean[field], str) for field in TEXT_FIELDS & clean.keys()):
            raise ValueError("Metadata labels and identifiers must be strings.")
        if clean.get("token_measurement") not in {None, "measured", "estimated"}:
            raise ValueError("Token measurement must be measured or estimated.")
        if clean.get("actual_cost") is not None:
            clean.setdefault("cost_measurement", "actual")
        elif clean.get("estimated_cost") is not None:
            clean.setdefault("cost_measurement", "estimated")
        for field in (*TOKEN_FIELDS, "retry_count", "success_status"):
            if field in clean:
                val = float(clean[field])
                if not math.isfinite(val) or not val.is_integer() or not 0 <= val < 2**63:
                    raise ValueError(f"{field} must be a nonnegative integer.")
                clean[field] = int(val)
        for field in ("actual_cost", "estimated_cost", "duration", "quality_score"):
            if field in clean:
                clean[field] = float(clean[field])
                if not math.isfinite(clean[field]) or clean[field] < 0:
                    raise ValueError(f"{field} must be finite and nonnegative.")
        if clean.get("quality_score", 0) > 1 or clean.get("success_status", 0) > 1:
            raise ValueError("Quality must be in [0, 1] and success must be 0 or 1.")
        if "quality_score" in clean and clean.get("quality_measurement") not in {"observed", "user_rating"}:
            raise ValueError("Mark quality as observed or user_rating.")
        identity = digest(json.dumps(clean, sort_keys=True).encode())
        clean.setdefault("source_event_id", identity)
        yield clean
