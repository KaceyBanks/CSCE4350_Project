import json
import os


class Storage:
    """Handles append-only database storage."""

    def __init__(self, filename="data.db"):
        self.filename = filename

    def append(self, record):
        """Append a JSON  operation record to persistent storage.

        Flush and synchronize the file to disk before returning
        to reduce the risk of losing completed writes."""
        with open(self.filename, "a", encoding="utf-8") as file:
            file.write(json.dumps(record) + "\n")
            file.flush()
            os.fsync(file.fileno())

    def load(self):
        """Read complete operation records from persistence storage.

        An incomplete trailing record is truncated during recovery.
        Complete records are returned in their original order.
        A missing storage file represents an empty database."""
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
