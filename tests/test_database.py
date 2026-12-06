import os
import tempfile
import unittest

from unittest.mock import patch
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

    def test_expire(self):
        self.db.set("session", "active")
        self.assertEqual(self.db.expire("session", 60), 1)

    def test_expire_missing_key(self):
        self.assertEqual(self.db.expire("missing", 60), 0)

    def test_ttl(self):
        self.db.set("session", "active")

        with patch("database.time.time", return_value=1000):
            self.db.expire("session", 60)
            self.assertEqual(self.db.ttl("session"), 60)

    def test_ttl_no_expiration(self):
        self.db.set("session", "active")
        self.assertEqual(self.db.ttl("session"), -1)

    def test_ttl_missing_key(self):
        self.assertEqual(self.db.ttl("missing"), -2)

    def test_expired_key(self):
        self.db.set("session", "active")

        with patch("database.time.time", return_value=1000):
            self.db.expire("session", 5)

        with patch("database.time.time", return_value=1006):
            self.assertIsNone(self.db.get("session"))
            self.assertEqual(self.db.exists("session"), 0)
            self.assertEqual(self.db.ttl("session"), -2)

    def test_expiration_persistence(self):
        self.db.set("session", "active")

        with patch("database.time.time", return_value=1000):
            self.db.expire("session", 60)

        with patch("database.time.time", return_value=1030):
            new_db = Database(self.filename)
            self.assertEqual(new_db.ttl("session"), 30)

        with patch("database.time.time", return_value=1061):
            new_db = Database(self.filename)
            self.assertIsNone(new_db.get("session"))

    def test_range_query(self):
        self.db.set("cherry", "red")
        self.db.set("apple", "red")
        self.db.set("banana", "yellow")
        self.db.set("grape", "purple")

        self.assertEqual(
            self.db.range_query("apple", "cherry"),
            ["apple", "banana", "cherry"]
        )

    def test_range_same_boundary(self):
        self.db.set("apple", "red")
        self.assertEqual(
            self.db.range_query("apple", "apple"),
            ["apple"]
        )

    def test_range_empty(self):
        self.db.set("apple", "red")
        self.assertEqual(self.db.range_query("x", "z"), [])

    def test_range_reversed(self):
        self.db.set("apple", "red")
        self.db.set("cherry", "red")
        self.assertEqual(self.db.range_query("cherry", "apple"), [])

    def test_range_expired_key(self):
        self.db.set("apple", "red")
        self.db.set("banana", "yellow")
        self.db.set("cherry", "red")

        self.db.expire("banana", 0)

        self.assertEqual(
            self.db.range_query("apple", "cherry"),
            ["apple", "cherry"]
        )

    def test_range_persistence(self):
        self.db.set("apple", "red")
        self.db.set("banana", "yellow")

        new_db = Database(self.filename)

        self.assertEqual(
            new_db.range_query("apple", "banana"),
            ["apple", "banana"]
        )

    def test_begin(self):
        self.assertEqual(self.db.begin(), "OK")
        self.assertTrue(self.db.in_transaction)

    def test_commit(self):
        self.db.begin()
        self.db.set("balance", "200")
        self.assertEqual(self.db.commit(), "OK")
        self.assertEqual(self.db.get("balance"), "200")
        self.assertFalse(self.db.in_transaction)

    def test_abort(self):
        self.db.set("balance", "100")
        self.db.begin()
        self.db.set("balance", "500")
        self.assertEqual(self.db.abort(), "OK")
        self.assertEqual(self.db.get("balance"), "100")

    def test_commit_persistence(self):
        self.db.begin()
        self.db.set("a", "10")
        self.db.set("b", "20")
        self.db.commit()

        new_db = Database(self.filename)

        self.assertEqual(new_db.get("a"), "10")
        self.assertEqual(new_db.get("b"), "20")

    def test_abort_persistence(self):
        self.db.set("balance", "100")
        self.db.begin()
        self.db.set("balance", "500")
        self.db.abort()

        new_db = Database(self.filename)

        self.assertEqual(new_db.get("balance"), "100")

    def test_uncommitted_transaction(self):
        self.db.set("balance", "100")
        self.db.begin()
        self.db.set("balance", "999")

        new_db = Database(self.filename)

        self.assertEqual(new_db.get("balance"), "100")

    def test_nested_transaction(self):
        self.assertEqual(self.db.begin(), "OK")
        self.assertEqual(self.db.begin(), "ERROR")

    def test_commit_without_begin(self):
        self.assertEqual(self.db.commit(), "ERROR")

    def test_abort_without_begin(self):
        self.assertEqual(self.db.abort(), "ERROR")

    def test_hset(self):
        self.assertEqual(self.db.hset("student", "name", "Alice"), 1)

    def test_hget(self):
        self.db.hset("student", "name", "Alice")
        self.assertEqual(self.db.hget("student", "name"), "Alice")

    def test_hget_missing(self):
        self.assertIsNone(self.db.hget("student", "name"))

    def test_hset_overwrite(self):
        self.db.hset("student", "name", "Alice")
        self.assertEqual(self.db.hset("student", "name", "Bob"), 0)
        self.assertEqual(self.db.hget("student", "name"), "Bob")

    def test_hgetall(self):
        self.db.hset("student", "name", "Alice")
        self.db.hset("student", "age", "21")

        self.assertEqual(
            self.db.hgetall("student"),
            [["name", "Alice"], ["age", "21"]]
        )

    def test_hgetall_missing(self):
        self.assertEqual(self.db.hgetall("missing"), [])

    def test_hash_persistence(self):
        self.db.hset("student", "name", "Alice")
        self.db.hset("student", "age", "21")

        new_db = Database(self.filename)

        self.assertEqual(new_db.hget("student", "name"), "Alice")
        self.assertEqual(new_db.hget("student", "age"), "21")

    def test_hash_commit(self):
        self.db.begin()
        self.db.hset("student", "name", "Alice")
        self.db.commit()

        new_db = Database(self.filename)

        self.assertEqual(new_db.hget("student", "name"), "Alice")

    def test_hash_abort(self):
        self.db.hset("student", "name", "Alice")
        self.db.begin()
        self.db.hset("student", "name", "Bob")
        self.db.abort()

        self.assertEqual(self.db.hget("student", "name"), "Alice")

    def test_lpush(self):
        self.assertEqual(self.db.lpush("letters", "A"), 1)
        self.assertEqual(self.db.lpush("letters", "B"), 2)
        self.assertEqual(self.db.lrange("letters", 0, -1), ["B", "A"])

    def test_rpush(self):
        self.assertEqual(self.db.rpush("letters", "A"), 1)
        self.assertEqual(self.db.rpush("letters", "B"), 2)
        self.assertEqual(self.db.lrange("letters", 0, -1), ["A", "B"])

    def test_mixed_push(self):
        self.db.rpush("letters", "B")
        self.db.lpush("letters", "A")
        self.db.rpush("letters", "C")

        self.assertEqual(
            self.db.lrange("letters", 0, -1),
            ["A", "B", "C"]
        )

    def test_lrange(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")
        self.db.rpush("letters", "C")

        self.assertEqual(self.db.lrange("letters", 1, 2), ["B", "C"])

    def test_lrange_negative(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")
        self.db.rpush("letters", "C")

        self.assertEqual(self.db.lrange("letters", -2, -1), ["B", "C"])

    def test_lrange_missing(self):
        self.assertEqual(self.db.lrange("missing", 0, -1), [])

    def test_lrange_out_of_bounds(self):
        self.db.rpush("letters", "A")
        self.assertEqual(self.db.lrange("letters", 5, 10), [])

    def test_list_persistence(self):
        self.db.rpush("letters", "B")
        self.db.lpush("letters", "A")

        new_db = Database(self.filename)

        self.assertEqual(new_db.lrange("letters", 0, -1), ["A", "B"])

    def test_list_commit(self):
        self.db.begin()
        self.db.rpush("letters", "A")
        self.db.commit()

        new_db = Database(self.filename)

        self.assertEqual(new_db.lrange("letters", 0, -1), ["A"])

    def test_list_abort(self):
        self.db.rpush("letters", "A")
        self.db.begin()
        self.db.rpush("letters", "B")
        self.db.abort()

        self.assertEqual(self.db.lrange("letters", 0, -1), ["A"])

    def test_incr(self):
        self.db.set("counter", "10")
        self.assertEqual(self.db.incr("counter"), 11)

    def test_decr(self):
        self.db.set("counter", "10")
        self.assertEqual(self.db.decr("counter"), 9)

    def test_incr_missing(self):
        self.assertEqual(self.db.incr("counter"), 1)

    def test_decr_missing(self):
        self.assertEqual(self.db.decr("counter"), -1)

    def test_counter_invalid_value(self):
        self.db.set("counter", "Alice")
        self.assertEqual(self.db.incr("counter"), "ERROR")
        self.assertEqual(self.db.decr("counter"), "ERROR")
        self.assertEqual(self.db.get("counter"), "Alice")

    def test_counter_get(self):
        self.db.set("counter", "10")
        self.db.incr("counter")
        self.assertEqual(self.db.get("counter"), "11")

    def test_counter_persistence(self):
        self.db.set("counter", "10")
        self.db.incr("counter")
        self.db.incr("counter")
        self.db.decr("counter")

        new_db = Database(self.filename)

        self.assertEqual(new_db.get("counter"), "11")

    def test_counter_commit(self):
        self.db.begin()
        self.db.incr("counter")
        self.db.commit()

        new_db = Database(self.filename)

        self.assertEqual(new_db.get("counter"), "1")

    def test_counter_abort(self):
        self.db.set("counter", "10")
        self.db.begin()
        self.db.incr("counter")
        self.db.abort()

        self.assertEqual(self.db.get("counter"), "10")

    def test_counter_expiration(self):
        with patch("database.time.time", return_value=100):
            self.db.set("counter", "10")
            self.db.expire("counter", 60)
            self.db.incr("counter")
            self.assertEqual(self.db.ttl("counter"), 60)

    def test_flushdb(self):
        self.db.set("apple", "red")
        self.db.set("banana", "yellow")

        self.assertEqual(self.db.flushdb(), "OK")
        self.assertIsNone(self.db.get("apple"))
        self.assertIsNone(self.db.get("banana"))

    def test_flushdb_all_types(self):
        self.db.set("name", "Alice")
        self.db.hset("student", "age", "21")
        self.db.rpush("letters", "A")
        self.db.incr("counter")

        self.db.flushdb()

        self.assertEqual(self.db.exists("name"), 0)
        self.assertEqual(self.db.hgetall("student"), [])
        self.assertEqual(self.db.lrange("letters", 0, -1), [])
        self.assertEqual(self.db.exists("counter"), 0)

    def test_flushdb_expirations(self):
        self.db.set("apple", "red")
        self.db.expire("apple", 60)

        self.db.flushdb()

        self.assertEqual(self.db.ttl("apple"), -2)
        self.assertEqual(len(self.db.expirations.entries), 0)

    def test_flushdb_persistence(self):
        self.db.set("apple", "red")
        self.db.flushdb()

        new_db = Database(self.filename)

        self.assertIsNone(new_db.get("apple"))

    def test_flushdb_commit(self):
        self.db.set("apple", "red")
        self.db.begin()
        self.db.flushdb()
        self.db.commit()

        new_db = Database(self.filename)

        self.assertIsNone(new_db.get("apple"))

    def test_flushdb_abort(self):
        self.db.set("apple", "red")
        self.db.begin()
        self.db.flushdb()
        self.db.abort()

        self.assertEqual(self.db.get("apple"), "red")

    def test_expired_hash_recreation(self):
        with patch("database.time.time", return_value=100):
            self.db.hset("student", "name", "Alice")
            self.db.expire("student", 5)

        with patch("database.time.time", return_value=110):
            self.db.hset("student", "age", "21")
            new_db = Database(self.filename)

            self.assertEqual(
                new_db.hgetall("student"),
                [["age", "21"]]
            )

    def test_expired_list_recreation(self):
        with patch("database.time.time", return_value=100):
            self.db.rpush("letters", "A")
            self.db.expire("letters", 5)

        with patch("database.time.time", return_value=110):
            self.db.rpush("letters", "B")
            new_db = Database(self.filename)

            self.assertEqual(
                new_db.lrange("letters", 0, -1),
                ["B"]
            )

    def test_expired_hash_after_restart(self):
        with patch("database.time.time", return_value=100):
            self.db.hset("student", "name", "Alice")
            self.db.expire("student", 5)

        with patch("database.time.time", return_value=110):
            new_db = Database(self.filename)
            new_db.hset("student", "age", "21")

            recovered_db = Database(self.filename)

            self.assertEqual(
                recovered_db.hgetall("student"),
                [["age", "21"]]
            )

    def test_expired_list_after_restart(self):
        with patch("database.time.time", return_value=100):
            self.db.rpush("letters", "A")
            self.db.expire("letters", 5)

        with patch("database.time.time", return_value=110):
            new_db = Database(self.filename)
            new_db.rpush("letters", "B")

            recovered_db = Database(self.filename)

            self.assertEqual(
                recovered_db.lrange("letters", 0, -1),
                ["B"]
            )

    def test_hash_on_string(self):
        self.db.set("name", "Alice")
        self.assertEqual(
            self.db.hset("name", "age", "21"), "ERROR"
        )
        self.assertEqual(self.db.get("name"), "Alice")

    def test_list_on_string(self):
        self.db.set("name", "Alice")
        self.assertEqual(self.db.lpush("name", "Bob"), "ERROR")
        self.assertEqual(self.db.rpush("name", "Bob"), "ERROR")

    def test_hash_on_list(self):
        self.db.rpush("letters", "A")
        self.assertEqual(
            self.db.hset("letters", "name", "Bob"), "ERROR"
        )
        self.assertEqual(self.db.lrange("letters", 0, -1), ["A"])

    def test_list_on_hash(self):
        self.db.hset("student", "name", "Alice")
        self.assertEqual(self.db.lpush("student", "Bob"), "ERROR")
        self.assertEqual(self.db.rpush("student", "Bob"), "ERROR")
        self.assertEqual(self.db.hget("student", "name"), "Alice")

    def test_mget_mixed_types(self):
        self.db.set("name", "Alice")
        self.db.hset("student", "age", "21")
        self.db.rpush("letters", "A")

        self.assertEqual(
            self.db.mget(["name", "student", "letters", "missing"]),
            ["Alice", None, None, None]
        )

    def test_lpop(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")

        self.assertEqual(self.db.lpop("letters"), "A")
        self.assertEqual(self.db.lrange("letters", 0, -1), ["B"])

    def test_rpop(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")

        self.assertEqual(self.db.rpop("letters"), "B")
        self.assertEqual(self.db.lrange("letters", 0, -1), ["A"])

    def test_pop_missing(self):
        self.assertIsNone(self.db.lpop("missing"))
        self.assertIsNone(self.db.rpop("missing"))

    def test_pop_last_item(self):
        self.db.rpush("letters", "A")
        self.assertEqual(self.db.lpop("letters"), "A")
        self.assertEqual(self.db.exists("letters"), 0)

    def test_pop_persistence(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")
        self.db.lpop("letters")

        new_db = Database(self.filename)

        self.assertEqual(new_db.lrange("letters", 0, -1), ["B"])

    def test_pop_commit(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")
        self.db.begin()
        self.db.rpop("letters")
        self.db.commit()

        new_db = Database(self.filename)

        self.assertEqual(new_db.lrange("letters", 0, -1), ["A"])

    def test_pop_abort(self):
        self.db.rpush("letters", "A")
        self.db.rpush("letters", "B")
        self.db.begin()
        self.db.lpop("letters")
        self.db.abort()

        self.assertEqual(
            self.db.lrange("letters", 0, -1), ["A", "B"]
        )

    def test_pop_wrong_type(self):
        self.db.set("name", "Alice")

        self.assertIsNone(self.db.lpop("name"))
        self.assertIsNone(self.db.rpop("name"))
        self.assertEqual(self.db.get("name"), "Alice")


if __name__ == "__main__":
    unittest.main()
