import os
from pathlib import Path

from src.collectors import claude_code, codex, gemini_cli
from src.collectors.base import database, sync_source
from src.model_updates.catalog import check_due

PARSERS = {"Claude Code": claude_code.records, "Codex": codex.records, "Gemini CLI": gemini_cli.records}


def sync(path):
    with database(path) as db:
        return {name: sync_source(db, name, parser) for name, parser in PARSERS.items()}


if __name__ == "__main__":
    default = Path(__file__).resolve().parents[2] / "data/personal_history.sqlite"
    path = Path(os.environ.get("ROUTER_HISTORY_PATH", default))
    print(sync(path))
    with database(path) as db:
        status = check_due(db)
        if status:
            print(status)
