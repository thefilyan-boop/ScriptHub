import os
import sys
import tempfile
import unittest
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "internal"))

from PyQt5.QtWidgets import QApplication

from components.cooldown_core import CooldownStore
from cooldowns import CooldownsApp


class CooldownWindowTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def test_add_duplicate_start_stop_reopen(self):
        with tempfile.TemporaryDirectory() as directory:
            store = CooldownStore(Path(directory) / "timers.json")
            window = CooldownsApp(store)
            window.name_entry.setText("Швея")
            window.minutes_entry.setValue(10)
            window._add()
            self.assertEqual(len(window.items), 1)
            window._add()
            self.assertEqual(len(window.items), 1)
            self.assertIn("уже существует", window.status.text())
            window._start()
            self.assertGreater(window.items[0].remaining(), 0)
            window.close()

            reopened = CooldownsApp(store)
            self.assertEqual(len(reopened.items), 1)
            self.assertGreater(reopened.items[0].remaining(), 0)
            reopened.list_widget.setCurrentRow(0)
            reopened._stop()
            self.assertIsNone(reopened.items[0].ends_at)
            reopened.close()

    def test_invalid_duration_and_no_selection(self):
        with tempfile.TemporaryDirectory() as directory:
            window = CooldownsApp(CooldownStore(Path(directory) / "timers.json"))
            window.name_entry.setText("Почта")
            window._add()
            self.assertEqual(window.items, [])
            window._start()
            self.assertIn("Выберите", window.status.text())
            window.close()


if __name__ == "__main__":
    unittest.main()
