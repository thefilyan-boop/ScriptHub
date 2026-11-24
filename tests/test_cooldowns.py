import tempfile
import unittest
from pathlib import Path

from components.cooldown_core import Cooldown, CooldownStore


class CooldownTests(unittest.TestCase):
    def test_start_expire_restart_and_stop(self):
        item = Cooldown("Швея", 90)
        self.assertEqual(item.remaining(100), 0)
        item.start(100)
        self.assertEqual(item.remaining(100), 90)
        self.assertEqual(item.remaining(189.5), 1)
        self.assertEqual(item.remaining(190), 0)
        item.start(200)
        self.assertEqual(item.remaining(201), 89)
        item.stop()
        self.assertIsNone(item.ends_at)

    def test_validation(self):
        for name, seconds in (("", 60), ("x", 0), ("x", 86401)):
            with self.subTest(name=name, seconds=seconds), self.assertRaises(ValueError):
                Cooldown(name, seconds)

    def test_persistence_with_cyrillic_and_reopen(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CooldownStore(Path(directory) / "таймеры.json")
            item = Cooldown("Коровник", 600)
            item.start(1000)
            store.save([item])
            loaded = store.load()
            self.assertEqual(loaded[0].name, "Коровник")
            self.assertEqual(loaded[0].remaining(1100), 500)

    def test_corrupt_data_rejected(self):
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "data.json"
            path.write_text('{"name":"bad"}', encoding="utf-8")
            with self.assertRaises(ValueError):
                CooldownStore(path).load()
            path.write_text('[{"name":"x","duration_seconds":true}]', encoding="utf-8")
            with self.assertRaises(ValueError):
                CooldownStore(path).load()


if __name__ == "__main__":
    unittest.main()
