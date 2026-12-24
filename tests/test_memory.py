import tempfile
import unittest
from pathlib import Path

from gady.memory.sqlite_store import SQLiteMemoryStore


class SQLiteMemoryStoreTests(unittest.TestCase):
    def test_messages_are_persisted_and_returned_in_order(self):
        with tempfile.TemporaryDirectory() as directory:
            database = Path(directory) / "memory.sqlite3"
            store = SQLiteMemoryStore(str(database))
            store.add_message("chat-1", "user", "Hola")
            store.add_message("chat-1", "assistant", "¡Hola!")
            self.assertEqual(
                store.get_recent_messages("chat-1"),
                [
                    {"role": "user", "content": "Hola"},
                    {"role": "assistant", "content": "¡Hola!"},
                ],
            )

    def test_history_is_limited_to_latest_messages(self):
        store = SQLiteMemoryStore(":memory:")
        for index in range(4):
            store.add_message("chat-1", "user", str(index))
        self.assertEqual(
            store.get_recent_messages("chat-1", 2),
            [
                {"role": "user", "content": "2"},
                {"role": "user", "content": "3"},
            ],
        )

    def test_invalid_role_is_rejected(self):
        store = SQLiteMemoryStore(":memory:")
        with self.assertRaises(ValueError):
            store.add_message("chat-1", "admin", "not allowed")


if __name__ == "__main__":
    unittest.main()
