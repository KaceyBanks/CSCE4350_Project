import os
import tempfile
import unittest

from database import Database


class TestDatabase(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.filename = os.path.join(self.temp_dir.name, "data.db")
        self.db = Database(self.filename)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_set_and_get(self):
        self.assertEqual(self.db.set("name", "Alice"), "OK")
        self.assertEqual(self.db.get("name"), "Alice")

    def test_missing_key(self):
        self.assertIsNone(self.db.get("missing"))

    def test_last_write_wins(self):
        self.db.set("name", "Alice")
        self.db.set("name", "Bob")
        self.assertEqual(self.db.get("name"), "Bob")

    def test_persistence(self):
        self.db.set("name", "Alice")
        new_db = Database(self.filename)
        self.assertEqual(new_db.get("name"), "Alice")

    def test_recovery_latest_value(self):
        self.db.set("name", "Alice")
        self.db.set("name", "Bob")
        new_db = Database(self.filename)
        self.assertEqual(new_db.get("name"), "Bob")

    def test_multiple_keys(self):
        self.db.set("name", "Alice")
        self.db.set("age", "21")
        self.assertEqual(self.db.get("name"), "Alice")
        self.assertEqual(self.db.get("age"), "21")


if __name__ == "__main__":
    unittest.main()