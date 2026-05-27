import json
from lib.Database import Database


class ArchiveManager:
    """Manages high-level history actions using the underlying database."""

    def __init__(self):
        self.db = Database()

    def save_result(self, url, status, ip, full_data):
        """Saves a new scan result to the database."""
        self.db.save(url, status, ip, full_data)

    def get_history(self):
        """Retrieves a summary list of all scan records."""
        return self.db.get_all()

    def get_full_record(self, record_id):
        """Fetches and decodes the full JSON object for a specific record."""
        self.db.cursor.execute(
            "SELECT full_data FROM archive WHERE id=?",
            (record_id,)
        )
        row = self.db.cursor.fetchone()
        return json.loads(row[0]) if row else None

    def delete_record(self, record_id):
        """Removes a specific record by its ID."""
        self.db.delete_record(record_id)