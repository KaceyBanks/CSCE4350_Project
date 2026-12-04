import math
import time

from index import Index
from storage import Storage


class Database:
    """Persistent key-value database."""

    def __init__(self, filename="data.db"):
        self.index = Index()
        self.expirations = Index()
        self.storage = Storage(filename)
        self.recover()

    def recover(self):
        """Replay stored records to rebuild the index."""
        records = self.storage.load()

        for record in records:
            command = record[0]

            if command == "SET":
                self.index.set(record[1], record[2])
                self.expirations.delete(record[1])  # Clear expiration on set

            elif command == "DEL":
                self.index.delete(record[1])
                self.expirations.delete(record[1])  # Clear expiration on delete

            elif command == "MSET":
                for key, value in record[1]:
                    self.index.set(key, value)
                    self.expirations.delete(key)  # Clear expiration on set

            elif command == "EXPIRE":
                self.expirations.set(record[1], record[2])

        for key, _ in self.index.entries[:]:
            self.check_expired(key)


    def set(self, key, value):
        """Persist a key-value pair and update the index."""
        self.storage.append(["SET", key, value])
        self.index.set(key, value)
        self.expirations.delete(key)  # Clear expiration on set

        return "OK"

    def get(self, key):
        """Retrieve a value from the index."""
        self.check_expired(key)
        return self.index.get(key)

    def delete(self, key):
        """Delete a key and persist the operation."""
        self.check_expired(key)

        if not self.index.exists(key):
            return 0

        self.storage.append(["DEL", key])
        self.index.delete(key)
        self.expirations.delete(key)  # Clear expiration on delete

        return 1

    def exists(self, key):
        """Check whether a key exists."""
        self.check_expired(key)
        return int(self.index.exists(key))

    def mset(self, pairs):
        """Store multiple key-value pairs."""
        self.storage.append(["MSET", pairs])

        for key, value in pairs:
            self.index.set(key, value)
            self.expirations.delete(key)  # Clear expiration on set
        return "OK"

    def mget(self, keys):
        """Retrieve multiple values in order."""
        values = []

        for key in keys:
            values.append(self.get(key))

        return values

    def check_expired(self, key):
        """Remove a key if its expiration time has passed."""
        expiration = self.expirations.get(key)

        if expiration is not None and time.time() >= expiration:
            self.index.delete(key)
            self.expirations.delete(key)

    def expire(self, key, seconds):
        """Set the expiration time of a key."""
        if not self.exists(key):
            return 0

        expiration = time.time() + seconds

        self.storage.append(["EXPIRE", key, expiration])
        self.expirations.set(key, expiration)
        self.check_expired(key)

        return 1

    def ttl(self, key):
        """Return the remaining lifetime in seconds."""
        if not self.exists(key):
            return -2

        expiration = self.expirations.get(key)

        if expiration is None:
            return -1

        return max(0, math.ceil(expiration - time.time()))

    def range_query(self, start, end):
        """Retrieve keys within an inclusive lexicographical range."""
        keys = []

        for key, _ in self.index.entries[:]:
            self.check_expired(key)

            if self.index.exists(key) and start <= key <= end:
                keys.append(key)

        return sorted(keys)