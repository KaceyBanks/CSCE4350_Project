import json
import os


class Storage:
    """Handles append-only database storage."""

    def __init__(self, filename="data.db"):
        self.filename = filename

    def append(self, record):
        """Append a record to the database file."""
        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")
            file.flush()
            os.fsync(file.fileno())

    def load(self):
        """Load previously saved records from disk."""
        records = []

        if not os.path.exists(self.filename):
            return records

        with open(self.filename, "r", encoding="utf-8") as file:
            for line in file:
                if line.strip():
                    records.append(json.loads(line))

        return records