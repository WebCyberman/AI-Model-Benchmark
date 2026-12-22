"""Accès à la base SQLite, compatible avec le schéma v3.0.1."""
import json
import sqlite3


class ResultRepository:
    def __init__(self, path):
        self.connection = sqlite3.connect(path)
        self.connection.execute(
            "CREATE TABLE IF NOT EXISTS results "
            "(id INTEGER PRIMARY KEY, campaign INTEGER, data TEXT NOT NULL)"
        )
        self.connection.commit()

    def load_results(self):
        cursor = self.connection.execute("SELECT data FROM results ORDER BY id")
        return [json.loads(row[0]) for row in cursor]

    def save_result(self, result):
        self.connection.execute(
            "INSERT INTO results(campaign, data) VALUES (?, ?)",
            (result["campaign"], json.dumps(result, ensure_ascii=False)),
        )
        self.connection.commit()

    def clear(self):
        self.connection.execute("DELETE FROM results")
        self.connection.commit()

    def close(self):
        self.connection.close()
