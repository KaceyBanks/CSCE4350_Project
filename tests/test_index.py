import unittest
from index import Index


class TestIndex(unittest.TestCase):

    def setUp(self):
        self.index = Index()

    def test_set_and_get(self):
        self.index.set("name", "Alice")
        self.assertEqual(self.index.get("name"), "Alice")

    def test_update(self):
        self.index.set("name", "Alice")
        self.index.set("name", "Bob")
        self.assertEqual(self.index.get("name"), "Bob")

    def test_missing_key(self):
        self.assertIsNone(self.index.get("missing"))

    def test_delete(self):
        self.index.set("name", "Alice")
        self.assertTrue(self.index.delete("name"))
        self.assertIsNone(self.index.get("name"))

    def test_exists(self):
        self.index.set("name", "Alice")
        self.assertTrue(self.index.exists("name"))
        self.assertFalse(self.index.exists("missing"))

    def test_clear(self):
        self.index.set("name", "Alice")
        self.index.set("age", "21")
        self.index.clear()
        self.assertEqual(len(self.index.entries), 0)


if __name__ == "__main__":
    unittest.main()
