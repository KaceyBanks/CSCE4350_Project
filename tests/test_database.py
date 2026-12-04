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

    def test_delete(self):
        self.db.set("fruit", "apple")
        self.assertEqual(self.db.delete("fruit"), 1)
        self.assertIsNone(self.db.get("fruit"))

    def test_delete_missing_key(self):
        self.assertEqual(self.db.delete("missing"), 0)

    def test_exists(self):
        self.db.set("fruit", "apple")
        self.assertEqual(self.db.exists("fruit"), 1)
        self.assertEqual(self.db.exists("missing"), 0)

    def test_delete_persistence(self):
        self.db.set("fruit", "apple")
        self.db.delete("fruit")

        new_db = Database(self.filename)

        self.assertIsNone(new_db.get("fruit"))
        self.assertEqual(new_db.exists("fruit"), 0)

    def test_mset(self):
        pairs = [["a", "10"], ["b", "20"]]
        self.assertEqual(self.db.mset(pairs), "OK")
        self.assertEqual(self.db.get("a"), "10")
        self.assertEqual(self.db.get("b"), "20")

    def test_mget(self):
        self.db.mset([["a", "10"], ["b", "20"]])
        self.assertEqual(self.db.mget(["a", "b"]), ["10", "20"])

    def test_mget_missing_key(self):
        self.db.set("a", "10")
        self.assertEqual(self.db.mget(["a", "missing"]), ["10", None])

    def test_mset_overwrite(self):
        self.db.set("a", "10")
        self.db.mset([["a", "100"], ["b", "200"]])
        self.assertEqual(self.db.get("a"), "100")
        self.assertEqual(self.db.get("b"), "200")

    def test_mset_persistence(self):
        self.db.mset([["a", "10"], ["b", "20"]])

        new_db = Database(self.filename)

        self.assertEqual(new_db.mget(["a", "b"]), ["10", "20"])


if __name__ == "__main__":
    unittest.main()