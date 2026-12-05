import os
import tempfile
import unittest

from storage import Storage


class TestStorage(unittest.TestCase):

    def setUp(self):
        self.temp_dir = tempfile.TemporaryDirectory()
        self.filename = os.path.join(self.temp_dir.name, "data.db")
        self.storage = Storage(self.filename)

    def tearDown(self):
        self.temp_dir.cleanup()

    def test_empty_storage(self):
        self.assertEqual(self.storage.load(), [])

    def test_append(self):
        self.storage.append(["SET", "name", "Alice"])
        self.assertTrue(os.path.exists(self.filename))

    def test_load(self):
        record = ["SET", "name", "Alice"]
        self.storage.append(record)
        self.assertEqual(self.storage.load(), [record])

    def test_multiple_records(self):
        first = ["SET", "name", "Alice"]
        second = ["SET", "name", "Bob"]

        self.storage.append(first)
        self.storage.append(second)

        self.assertEqual(self.storage.load(), [first, second])

    def test_persistence(self):
        self.storage.append(["SET", "age", "21"])

        new_storage = Storage(self.filename)

        self.assertEqual(
            new_storage.load(),
            [["SET", "age", "21"]]
        )

    def test_incomplete_record_recovery(self):
        self.storage.append(["SET", "a", "10"])

        with open(self.storage.filename, "ab") as file:
            file.write(b'["SET", "b",')

        records = self.storage.load()

        self.assertEqual(records, [["SET", "a", "10"]])

    def test_append_after_recovery(self):
        self.storage.append(["SET", "a", "10"])

        with open(self.storage.filename, "ab") as file:
            file.write(b'["SET", "b",')

        self.storage.load()
        self.storage.append(["SET", "c", "30"])

        self.assertEqual(
            self.storage.load(),
            [["SET", "a", "10"], ["SET", "c", "30"]]
        )


if __name__ == "__main__":
    unittest.main()
