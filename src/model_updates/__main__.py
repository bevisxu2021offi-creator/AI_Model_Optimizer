import os
from pathlib import Path

from src.collectors.base import database
from src.model_updates.catalog import check_all

ROOT = Path(__file__).resolve().parents[2]

if __name__ == "__main__":
    path = os.environ.get("ROUTER_HISTORY_PATH", ROOT / "data/personal_history.sqlite")
    with database(path) as db:
        print(check_all(db))
