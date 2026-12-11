import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from sanor import memory


class MemoryTests(unittest.TestCase):
    def test_add_list_delete(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(memory, "DB_PATH", Path(d) / "memory.db"):
                saved = memory.add_memory(memory.MemoryInput(content="Kullanıcı tercih notu"))
                self.assertTrue(saved["saved"])
                items = memory.list_memories()
                self.assertEqual(items["count"], 1)
                self.assertEqual(items["items"][0]["content"], "Kullanıcı tercih notu")
                self.assertEqual(memory.get_memory_context(), "Kullanıcı tercih notu")
                self.assertTrue(memory.delete_memory(saved["id"])["deleted"])
                self.assertEqual(memory.list_memories()["count"], 0)
                self.assertEqual(memory.get_memory_context(), "")

    def test_memory_context_is_bounded_and_newest_first(self):
        with tempfile.TemporaryDirectory() as d:
            with patch.object(memory, "DB_PATH", Path(d) / "memory.db"):
                memory.add_memory(memory.MemoryInput(content="older"))
                memory.add_memory(memory.MemoryInput(content="newer"))
                self.assertEqual(memory.get_memory_context(limit=2), "newer\nolder")
                self.assertEqual(len(memory.get_memory_context(max_chars=3)), 3)


if __name__ == "__main__":
    unittest.main()
