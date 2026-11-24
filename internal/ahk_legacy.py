"""Python-версии пользовательских AHK-скриптов.

Модули работают через общий BaseWorker Extra Hands и поэтому корректно
останавливаются кнопкой приложения без оставшихся зажатых клавиш.
"""

import threading
import time
from typing import Optional

import pyautogui
from PyQt5.QtCore import pyqtSignal
from PyQt5.QtWidgets import QVBoxLayout, QLabel

from components.base_bot import BaseBotApp, BaseWorker
from components import hotkeys


class ConstructionWorker(BaseWorker):
    """Спам E/F/Y/H с условным удержанием Shift+W."""

    def __init__(self):
        super().__init__()
        self._controller = None
        self._listener = None
        self._pressed = set()
        self._lock = threading.Lock()
        self._movement_held = False

    def _key_name(self, key) -> Optional[str]:
        try:
            return key.char.lower() if key.char else None
        except AttributeError:
            return None

    def _on_press(self, key) -> None:
        name = self._key_name(key)
        if name in {"e", "f", "y", "h"}:
            with self._lock:
                self._pressed.add(name)

    def _on_release(self, key) -> None:
        name = self._key_name(key)
        if name in {"e", "f", "y", "h"}:
            with self._lock:
                self._pressed.discard(name)

    def run(self) -> None:
        try:
            from pynput import keyboard
            self._controller = keyboard.Controller()
            self._shift_key = keyboard.Key.shift
            self._listener = keyboard.Listener(on_press=self._on_press, on_release=self._on_release)
            self._listener.start()
        except Exception as exc:
            self.log_message.emit(f"Не удалось подключить клавиатуру: {exc}")
            return

        try:
            while self.is_running:
                with self._lock:
                    active = bool(self._pressed)
                    keys = tuple(self._pressed)

                if active:
                    if self._movement_held:
                        self._controller.release("w")
                        self._controller.release(self._shift_key)
                        self._movement_held = False
                    for key in keys:
                        self._controller.press(key)
                        self._controller.release(key)
                    self.status_updated.emit(f"спам: {', '.join(sorted(keys)).upper()}")
                else:
                    if not self._movement_held:
                        self._controller.press(self._shift_key)
                        self._controller.press("w")
                        self._movement_held = True
                        self.status_updated.emit("активно: Shift+W")
                self.msleep(10)
        finally:
            if self._controller:
                for key in ("w", self._shift_key):
                    try:
                        self._controller.release(key)
                    except Exception:
                        pass
            if self._listener:
                self._listener.stop()
            self.status_updated.emit("не активно")


class ConstructionApp(BaseBotApp):
    f4_pressed = pyqtSignal()

    def __init__(self):
        super().__init__(title="Стройка — спам клавиш", window_width=500, window_height=240,
                         has_resolution=False, has_delay=False, has_log=True, has_counter=False)
        self._f4_down = False
        self._hotkey_listener = None
        self.f4_pressed.connect(self._toggle_bot)
        hotkeys.register(self)
        try:
            from pynput import keyboard
            def on_press(key):
                if key == keyboard.Key.f4 and not self._f4_down and hotkeys.is_owner(self):
                    self._f4_down = True
                    self.f4_pressed.emit()
            def on_release(key):
                if key == keyboard.Key.f4:
                    self._f4_down = False
            self._hotkey_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
            self._hotkey_listener.start()
        except Exception as exc:
            self._add_log(f"F4 недоступна: {exc}")

    def _add_custom_settings(self, parent_layout: QVBoxLayout) -> None:
        label = QLabel("F4 запускает и останавливает.\n\nЗажмите E, F, Y или H во время работы — Shift+W временно отпустятся.")
        label.setWordWrap(True)
        parent_layout.addWidget(label)

    def _create_worker(self):
        return ConstructionWorker()

    def _start_bot(self) -> None:
        super()._start_bot()
        self._worker = self._create_worker()
        self._worker.status_updated.connect(self._update_status)
        self._worker.log_message.connect(self._add_log)
        self._worker.start()

    def closeEvent(self, event) -> None:
        if self._hotkey_listener:
            self._hotkey_listener.stop()
        hotkeys.unregister(self)
        super().closeEvent(event)


class SequenceWorker(BaseWorker):
    def __init__(self, name: str, cycles: int, sequence, pause: float):
        super().__init__()
        self.name, self.cycles, self.sequence, self.pause = name, cycles, sequence, pause

    def run(self) -> None:
        try:
            for cycle in range(self.cycles):
                if not self.is_running:
                    break
                self.status_updated.emit(f"цикл {cycle + 1}/{self.cycles}")
                for x, y, button in self.sequence:
                    if not self.is_running:
                        break
                    pyautogui.click(x, y, button=button)
                    self.safe_sleep(0.05)
                if self.is_running:
                    self.action_completed.emit()
                    self.safe_sleep(self.pause)
        finally:
            self.status_updated.emit("не активно")


class RaguApp(BaseBotApp):
    def __init__(self):
        super().__init__(title="Рагу", window_width=500, window_height=230,
                         has_resolution=False, has_delay=False, has_log=True, has_counter=True)

    def _add_custom_settings(self, parent_layout: QVBoxLayout) -> None:
        parent_layout.addWidget(QLabel("Перенос AHK: последовательность кликов по интерфейсу рагу."))

    def _create_worker(self):
        sequence = [(1080, 289, "right"), (1166, 287, "right"), (1260, 287, "right"),
                    (950, 582, "right"), (1260, 287, "right"), (816, 672, "left")]
        return SequenceWorker("Рагу", 10**9, sequence, 5.0)

    def _start_bot(self) -> None:
        super()._start_bot()
        self._worker = self._create_worker()
        self._worker.action_completed.connect(self._increment_counter)
        self._worker.status_updated.connect(self._update_status)
        self._worker.log_message.connect(self._add_log)
        self._worker.start()


class SmuziApp(BaseBotApp):
    def __init__(self):
        super().__init__(title="Смузи", window_width=500, window_height=230,
                         has_resolution=False, has_delay=False, has_log=True, has_counter=True)

    def _add_custom_settings(self, parent_layout: QVBoxLayout) -> None:
        parent_layout.addWidget(QLabel("Перенос AHK: последовательность кликов по интерфейсу смузи."))

    def _create_worker(self):
        sequence = [(1080, 289, "right"), (1166, 287, "right"),
                    (815, 582, "right"), (816, 672, "left")]
        return SequenceWorker("Смузи", 10**9, sequence, 5.0)

    def _start_bot(self) -> None:
        super()._start_bot()
        self._worker = self._create_worker()
        self._worker.action_completed.connect(self._increment_counter)
        self._worker.status_updated.connect(self._update_status)
        self._worker.log_message.connect(self._add_log)
        self._worker.start()
