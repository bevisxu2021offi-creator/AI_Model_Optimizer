
from src.collectors import claude_code, codex, gemini_cli
from src.collectors.base import database, sync_source
from src.catalog.update import check_due
from src.paths import history_path

PARSERS = {"Claude Code": claude_code.records, "Codex": codex.records, "Gemini CLI": gemini_cli.records}


def sync(path):
    with database(path) as db:
        return {name: sync_source(db, name, parser) for name, parser in PARSERS.items()}


if __name__ == "__main__":
    path = history_path()
    print(sync(path))
    with database(path) as db:
        try:  # the weekly catalog check only prepares an update; a failure never stops the log sync
            status = check_due(db)
        except Exception as problem:  # noqa: BLE001
            status = f"catalog check failed: {type(problem).__name__}: {problem}"
        if status:
            print(status)
