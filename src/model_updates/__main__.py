from src.collectors.base import database
from src.model_updates.catalog import check_all
from src.paths import history_path

if __name__ == "__main__":
    with database(history_path()) as db:
        print(check_all(db))
