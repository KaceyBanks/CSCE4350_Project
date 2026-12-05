class Index:
    """Custom in-memory index using a list."""

    def __init__(self):
        self.entries = []

    def find(self, key):
        """Return the position of a key, or -1 if not found."""
        for i in range(len(self.entries)):
            if self.entries[i][0] == key:
                return i
        return -1

    def set(self, key, value):
        """Insert a new key or update an existing key."""
        position = self.find(key)

        if position == -1:
            self.entries.append([key, value])
        else:
            self.entries[position][1] = value

    def get(self, key):
        """Retrieve a value by its key."""
        position = self.find(key)

        if position == -1:
            return None

        return self.entries[position][1]

    def delete(self, key):
        """Remove a key from the index."""
        position = self.find(key)

        if position == -1:
            return False

        self.entries.pop(position)
        return True

    def exists(self, key):
        """Check whether a key exists."""
        return self.find(key) != -1

    def clear(self):
        """Remove all entries."""
        self.entries.clear()
