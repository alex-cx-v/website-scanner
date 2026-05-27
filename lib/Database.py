import json
import sqlite3
from lib.Config import DATABASE_PATH


class Database:
    """Handles low-level SQLite database connections and queries."""

    def __init__(self):
        self.connection = sqlite3.connect(DATABASE_PATH)
        self.connection.row_factory = sqlite3.Row
        self.cursor = self.connection.cursor()
        self.create_table()

    def create_table(self):
        """Initializes the archive table structure if it doesn't exist."""
        self.cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS archive (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                url TEXT NOT NULL,
                status INTEGER,
                ip TEXT,
                full_data TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self.connection.commit()

    def save(self, url, status, ip, full_data):
        """Serializes and inserts data into the database."""
        if full_data is None:
            full_data = {}

        try:
            serialized = json.dumps(
                full_data,
                ensure_ascii=False,
                default=str
            )
        except Exception:
            serialized = json.dumps(
                {"error": "serialization_failed"},
                ensure_ascii=False
            )

        self.cursor.execute(
            """
            INSERT INTO archive (url, status, ip, full_data)
            VALUES (?, ?, ?, ?)
            """,
            (url, status, ip, serialized),
        )
        self.connection.commit()

    def get_all(self):
        """Fetches metadata for all rows sorted by newest first."""
        self.cursor.execute(
            """
            SELECT id, url, status, ip, created_at
            FROM archive
            ORDER BY id DESC
            """
        )
        return self.cursor.fetchall()

    def get_full_record(self, record_id):
        """Retrieves and deserializes the full scan JSON text."""
        self.cursor.execute(
            """
            SELECT full_data
            FROM archive
            WHERE id = ?
            """,
            (record_id,),
        )
        row = self.cursor.fetchone()

        if not row or not row["full_data"]:
            return None

        try:
            return json.loads(row["full_data"])
        except Exception:
            return {"error": "invalid_json_in_db"}

    def delete_record(self, record_id):
        """Deletes a row from the table by ID."""
        self.cursor.execute(
            "DELETE FROM archive WHERE id = ?",
            (record_id,),
        )
        self.connection.commit()

    def clear_history(self):
        """Wipes all rows from the archive table."""
        self.cursor.execute("DELETE FROM archive")
        self.connection.commit()

    def close(self):
        """Closes the active database connection."""
        self.connection.close()