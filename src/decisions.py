"""Local task, recommendation and execution linkage."""
from datetime import datetime, timezone
from uuid import uuid4


def migrate_decisions(db):
    db.execute("""CREATE TABLE IF NOT EXISTS tasks(
        task_id TEXT PRIMARY KEY, created_at TEXT NOT NULL, category TEXT NOT NULL,
        difficulty TEXT NOT NULL, prompt_length INTEGER NOT NULL
    )""")
    db.execute("""CREATE TABLE IF NOT EXISTS recommendations(
        recommendation_id TEXT PRIMARY KEY, task_id TEXT NOT NULL, created_at TEXT NOT NULL,
        recommended_model TEXT NOT NULL, estimated_cost REAL NOT NULL, estimated_quality REAL NOT NULL,
        environment TEXT NOT NULL, reasoning TEXT,
        FOREIGN KEY(task_id) REFERENCES tasks(task_id)
    )""")
    db.execute("PRAGMA user_version=3")


def save_recommendation(db, category, difficulty, length, model, cost, score, environment, reasoning):
    task_id, recommendation_id = str(uuid4()), str(uuid4())
    stamp = datetime.now(timezone.utc).isoformat()
    db.execute("INSERT INTO tasks VALUES(?,?,?,?,?)", (task_id, stamp, category, difficulty, length))
    db.execute("INSERT INTO recommendations VALUES(?,?,?,?,?,?,?,?)",
               (recommendation_id, task_id, stamp, model, cost, score, environment, reasoning))
    return task_id


def link_execution(db, event_id, task_id):
    if db.execute("SELECT 1 FROM tasks WHERE task_id=?", (task_id,)).fetchone() is None:
        raise ValueError("The selected task does not exist.")
    cursor = db.execute("UPDATE usage_events SET task_id=? WHERE event_id=? AND task_id IS NULL",
                        (task_id, event_id))
    if cursor.rowcount != 1:
        raise ValueError("The usage event is missing or already linked.")
