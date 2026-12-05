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
        """Load complete records and recover from incomplete writes."""
        records = []

        if not os.path.exists(self.filename):
            return records

        with open(self.filename, "rb+") as file:
            while True:
                position = file.tell()
                line = file.readline()

                if not line:
                    break

                if not line.endswith(b"\n"):
                    file.seek(position)
                    file.truncate()
                    file.flush()
                    os.fsync(file.fileno())
                    break

                if not line.strip():
                    continue

                records.append(json.loads(line.decode("utf-8")))

        return records
