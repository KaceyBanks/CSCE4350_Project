from index import Index
from storage import Storage


class Database:
    """Persistent key-value database."""

    def __init__(self, filename="data.db"):
        self.index = Index()
        self.storage = Storage(filename)
        self.recover()

    def recover(self):
        """Replay stored records to rebuild the index."""
        records = self.storage.load()

        for record in records:
            command = record[0]

            if command == "SET":
                self.index.set(record[1], record[2])

            elif command == "DEL":
                self.index.delete(record[1])

    def set(self, key, value):
        """Persist a key-value pair and update the index."""
        self.storage.append(["SET", key, value])
        self.index.set(key, value)

        return "OK"

    def get(self, key):
        """Retrieve a value from the index."""
        return self.index.get(key)

    def delete(self, key):
        """Delete a key and persist the operation."""
        if not self.index.exists(key):
            return 0

        self.storage.append(["DEL", key])
        self.index.delete(key)

        return 1

    def exists(self, key):
        """Check whether a key exists."""
        return int(self.index.exists(key))