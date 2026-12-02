"""Small local results store. One connection per operation, never shared across threads."""
import json
from contextlib import contextmanager
import os
import sqlite3
import uuid
from datetime import datetime, timezone
from pathlib import Path


def now():
    return datetime.now(timezone.utc).isoformat()


class Store:
    def __init__(self, path=None):
        self.path = Path(path or os.environ.get("TESTBED_DB", "runs/testbed.db"))
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with self.connect() as db:
            db.execute("""CREATE TABLE IF NOT EXISTS runs (
                id TEXT PRIMARY KEY, test_id INTEGER NOT NULL, attacker TEXT,
                status TEXT NOT NULL, created_at TEXT NOT NULL, finished_at TEXT,
                input_json TEXT NOT NULL, result_json TEXT, error TEXT,
                version TEXT NOT NULL DEFAULT '0.1.0')""")
            db.execute("CREATE INDEX IF NOT EXISTS run_lookup ON runs(test_id, attacker, status, created_at)")

    @contextmanager
    def connect(self):
        db = sqlite3.connect(self.path, timeout=30)
        db.row_factory = sqlite3.Row
        try:
            with db:
                yield db
        finally:
            db.close()

    def create(self, test_id, inputs, attacker=None):
        run_id = str(uuid.uuid4())
        with self.connect() as db:
            db.execute("INSERT INTO runs(id,test_id,attacker,status,created_at,input_json) VALUES(?,?,?,?,?,?)",
                       (run_id, test_id, attacker, "queued", now(), json.dumps(inputs, allow_nan=False)))
        return run_id

    def update(self, run_id, status, result=None, error=None):
        with self.connect() as db:
            db.execute("UPDATE runs SET status=?, result_json=?, error=?, finished_at=? WHERE id=?",
                       (status, json.dumps(result, allow_nan=False) if result is not None else None,
                        error, now() if status in {"completed", "failed"} else None, run_id))

    @staticmethod
    def decode(row):
        if row is None:
            return None
        data = dict(row)
        data["inputs"] = json.loads(data.pop("input_json"))
        data["result"] = json.loads(data.pop("result_json") or "null")
        return data

    def get(self, run_id):
        with self.connect() as db:
            return self.decode(db.execute("SELECT * FROM runs WHERE id=?", (run_id,)).fetchone())

    def latest(self, test_id, attacker=None):
        with self.connect() as db:
            return self.decode(db.execute("""SELECT * FROM runs WHERE test_id=? AND status='completed'
                AND (? IS NULL OR attacker=?) ORDER BY created_at DESC, rowid DESC LIMIT 1""",
                (test_id, attacker, attacker)).fetchone())
