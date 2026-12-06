import math
import time

from copy import deepcopy
from index import Index
from storage import Storage


class Database:
    """Persistent key-value database."""

    def __init__(self, filename="data.db"):
        self.index = Index()
        self.expirations = Index()
        self.storage = Storage(filename)
        self.in_transaction = False
        self.transaction_log = []
        self.index_backup = None
        self.expirations_backup = None

        self.recover()

    def recover(self):
        """Rebuild the in-memory database by replaying persisted records.

        Operations are replayed in their original order to preserve
        last-write-wins behavior. Expired keys are removed after replay."""
        records = self.storage.load()

        for record in records:
            self.apply_record(record)

        for key, _ in self.index.entries[:]:
            self.check_expired(key)

    def apply_record(self, record):
        """Apply a persisted operation without logging it again.

        Transaction records are replayed recursively to restore all
        committed operations in their original order."""
        command = record[0]

        if command == "SET":
            self.index.set(record[1], record[2])
            self.expirations.delete(record[1])

        elif command == "DEL":
            self.index.delete(record[1])
            self.expirations.delete(record[1])

        elif command == "MSET":
            for key, value in record[1]:
                self.index.set(key, value)
                self.expirations.delete(key)

        elif command == "EXPIRE":
            self.expirations.set(record[1], record[2])

        elif command == "HSET":
            self.apply_hset(record[1], record[2], record[3])

        elif command == "LPUSH":
            self.apply_push(record[1], record[2], True)

        elif command == "RPUSH":
            self.apply_push(record[1], record[2], False)

        elif command == "COUNTER":
            self.index.set(record[1], record[2])
            self.expirations.delete(record[1])

            if record[3] is not None:
                self.expirations.set(record[1], record[3])

        elif command == "FLUSHDB":
            self.index.clear()
            self.expirations.clear()

        elif command == "LPOP":
            self.apply_pop(record[1], True)

        elif command == "RPOP":
            self.apply_pop(record[1], False)

        elif command == "TRANSACTION":
            for operation in record[1]:
                self.apply_record(operation)

    def set(self, key, value):
        """Persist a key-value pair and update the index."""
        self.write_record(["SET", key, value])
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

        self.write_record(["DEL", key])
        self.index.delete(key)
        self.expirations.delete(key)  # Clear expiration on delete

        return 1

    def exists(self, key):
        """Check whether a key exists."""
        self.check_expired(key)
        return int(self.index.exists(key))

    def mset(self, pairs):
        """Store multiple key-value pairs."""
        self.write_record(["MSET", pairs])

        for key, value in pairs:
            self.index.set(key, value)
            self.expirations.delete(key)  # Clear expiration on set
        return "OK"

    def mget(self, keys):
        """Retrieve multiple values in order."""
        values = []

        for key in keys:
            value = self.get(key)

            if isinstance(value, str):
                values.append(value)
            else:
                values.append(None)

        return values

    def check_expired(self, key, persist=True):
        """Remove a key if its expiration time has passed.

        When persistence is enabled, record the deletion to prevent
        expired values from reappearing during future recovery."""
        expiration = self.expirations.get(key)

        if expiration is not None and time.time() >= expiration:
            if persist:
                self.write_record(["DEL", key])

            self.index.delete(key)
            self.expirations.delete(key)

    def expire(self, key, seconds):
        """Set the expiration time of a key."""
        if not self.exists(key):
            return 0

        expiration = time.time() + seconds

        self.write_record(["EXPIRE", key, expiration])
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

            if self.index.exists(key):
                if (not start or start <= key) and (
                    not end or key <= end
                ):
                    keys.append(key)

        return sorted(keys)

    def write_record(self, record):
        """Persist a record or buffer it during a transaction

        Operations outside transactions are written immediately.
        Buffered operations are persisted only after a successful commit."""
        if self.in_transaction:
            self.transaction_log.append(record)
        else:
            self.storage.append(record)

    def begin(self):
        """Start a new transaction by creating independent backups.

        The backups allow changes to be rolled back without modifying
        previously committed data. Nested transactions are rejected."""
        if self.in_transaction:
            return "ERROR"

        self.index_backup = deepcopy(self.index)
        self.expirations_backup = deepcopy(self.expirations)
        self.transaction_log = []
        self.in_transaction = True

        return "OK"

    def commit(self):
        """Persist buffered operations as a single transaction record.

        Transaction state is cleared after the storage write succeeds.
        Returns ERROR when no transaction is active."""
        if not self.in_transaction:
            return "ERROR"

        self.storage.append(["TRANSACTION", self.transaction_log])
        self.reset_transaction()

        return "OK"

    def abort(self):
        """Restore the database state from before the transaction.

        Both the data index and expiration inex are restored.
        Buffered operations are discarded without writing to disk."""
        if not self.in_transaction:
            return "ERROR"

        self.index = self.index_backup
        self.expirations = self.expirations_backup
        self.reset_transaction()

        return "OK"

    def reset_transaction(self):
        """Clear the transaction state."""
        self.in_transaction = False
        self.transaction_log = []
        self.index_backup = None
        self.expirations_backup = None

    def apply_hset(self, hash_name, key, value):
        """Apply a hash field update to the index."""
        fields = self.index.get(hash_name)

        if fields is None:
            fields = []

        for field in fields:
            if field[0] == key:
                field[1] = value
                return 0

        fields.append([key, value])
        self.index.set(hash_name, fields)

        return 1

    def hset(self, hash_name, key, value):
        """Persist a hash field update."""
        self.check_expired(hash_name)
        fields = self.index.get(hash_name)

        if fields is not None and not isinstance(fields, list):
            return "ERROR"

        self.write_record(["HSET", hash_name, key, value])

        return self.apply_hset(hash_name, key, value)

    def hget(self, hash_name, key):
        """Retrieve a field from a hash."""
        fields = self.get(hash_name)

        if not isinstance(fields, list):
            return None

        for field in fields:
            if field[0] == key:
                return field[1]

        return None

    def hgetall(self, hash_name):
        """Retrieve all fields and values from a hash."""
        fields = self.get(hash_name)

        if not isinstance(fields, list):
            return []

        return deepcopy(fields)

    def apply_push(self, key, value, left):
        """Add a value to a list."""
        values = self.index.get(key)

        if values is None:
            values = ("LIST", [])

        if left:
            values[1].insert(0, value)
        else:
            values[1].append(value)

        self.index.set(key, values)

        return len(values[1])

    def lpush(self, key, value):
        """Add a value to the beginning of a list."""
        self.check_expired(key)
        values = self.index.get(key)

        if values is not None and not isinstance(values, tuple):
            return "ERROR"

        self.write_record(["LPUSH", key, value])

        return self.apply_push(key, value, True)

    def rpush(self, key, value):
        """Add a value to the end of a list."""
        self.check_expired(key)
        values = self.index.get(key)

        if values is not None and not isinstance(values, tuple):
            return "ERROR"

        self.write_record(["RPUSH", key, value])

        return self.apply_push(key, value, False)

    def lrange(self, key, start, end):
        """Return list elements within an inclusive index range.

        Negative indices are interpreted relative to the list length.
        Out-of-bounds indices are adjusted to valid boundries.
        Missing keys are invalid ranges return an empty list."""
        values = self.get(key)

        if not isinstance(values, tuple):
            return []

        items = values[1]
        length = len(items)

        if start < 0:
            start += length

        if end < 0:
            end += length

        start = max(0, start)
        end = min(length - 1, end)

        if start > end:
            return []

        return items[start:end + 1]

    def change_counter(self, key, amount):
        """Increase or decrease an integer value."""
        self.check_expired(key)
        value = self.index.get(key)

        if value is None:
            value = "0"

        if not isinstance(value, str):
            return "ERROR"

        try:
            result = int(value) + amount
        except ValueError:
            return "ERROR"

        expiration = self.expirations.get(key)
        self.write_record(
            ["COUNTER", key, str(result), expiration]
        )

        self.index.set(key, str(result))

        return result

    def incr(self, key):
        """Increase a counter by one."""
        return self.change_counter(key, 1)

    def decr(self, key):
        """Decrease a counter by one."""
        return self.change_counter(key, -1)

    def flushdb(self):
        """Remove all data from the database."""
        self.write_record(["FLUSHDB"])
        self.index.clear()
        self.expirations.clear()

        return "OK"

    def apply_pop(self, key, left):
        """Remove and return an item from a list."""
        values = self.index.get(key)

        if not isinstance(values, tuple) or not values[1]:
            return None

        if left:
            value = values[1].pop(0)
        else:
            value = values[1].pop()

        if not values[1]:
            self.index.delete(key)
            self.expirations.delete(key)

        return value

    def lpop(self, key):
        """Remove the first item from a list."""
        self.check_expired(key)
        values = self.index.get(key)

        if not isinstance(values, tuple) or not values[1]:
            return None

        self.write_record(["LPOP", key])

        return self.apply_pop(key, True)

    def rpop(self, key):
        """Remove the last item from a list."""
        self.check_expired(key)
        values = self.index.get(key)

        if not isinstance(values, tuple) or not values[1]:
            return None

        self.write_record(["RPOP", key])

        return self.apply_pop(key, False)
