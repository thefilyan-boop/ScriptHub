"""
Бот для автоматизации порта
"""

import sys
import time
import threading
from typing import Optional

import pyautogui
from PyQt5.QtWidgets import QApplication, QVBoxLayout, QFrame, QHBoxLayout, QCheckBox, QLabel
from PyQt5.QtCore import Qt, QTimer, pyqtSignal

from components.base_bot import BaseBotApp, BaseWorker
from components import hotkeys
from components.functions import check_color, press_key
from components.colors import colors
from components.coordinates import port_coordinate
from components.config_manager import config
from components.styles import FRAME_STYLES, BUTTON_STYLES, LABEL_STYLES, CHECKBOX_STYLES
from components.constants import PRESS_KEY_DURATION

# Пытаемся импортировать pydirectinput (лучше для игр)
try:
    import pydirectinput
    pydirectinput.PAUSE = 0
    INPUT_LIB = pydirectinput
except ImportError:
    INPUT_LIB = pyautogui
    INPUT_LIB.PAUSE = 0

# Пробуем разные библиотеки для глобального хука
KEYBOARD_AVAILABLE = False
KEYBOARD_LIB = None

try:
    from pynput import keyboard as pynput_keyboard
    KEYBOARD_AVAILABLE = True
    KEYBOARD_LIB = "pynput"
    print("Используется pynput для глобальных хуков")
except ImportError:
    try:
        import keyboard
        KEYBOARD_AVAILABLE = True
        KEYBOARD_LIB = "keyboard"
        print("Используется keyboard для глобальных хуков")
    except ImportError:
        print("⚠️ Ни одна библиотека для глобальных хуков не установлена")
        print("Установите: pip install pynput")
        KEYBOARD_AVAILABLE = False


class PortWorker(BaseWorker):
    """Рабочий поток для порта"""
    
    def __init__(self, resolution_mode: str):
        super().__init__()
        self._resolution_mode = resolution_mode
        self._green_color = colors.color["light_green"]
        self._last_click_time = 0  # Время последнего клика
        self._click_cooldown = 0.2  # 200 мс задержка после клика
    
    def run(self) -> None:
        """Основной цикл потока"""
        self.log_message.emit("Запуск потока порта")
        
        while self.is_running:
            try:
                if self._resolution_mode in port_coordinate:
                    coords = port_coordinate[self._resolution_mode].get("port_marker")
                    if coords and check_color(coords, self._green_color):
                        current_time = time.time()
                        
                        # Проверяем, прошло ли достаточно времени с последнего клика
                        if current_time - self._last_click_time >= self._click_cooldown:
                            press_key("e", boundary=PRESS_KEY_DURATION)
                            self.log_message.emit("Нажата клавиша E (обнаружен зелёный цвет)")
                            self.action_completed.emit()
                            self._last_click_time = current_time
                            
                            # Небольшая дополнительная задержка, чтобы избежать повторного срабатывания
                            time.sleep(0.05)
            except Exception as e:
                self.log_message.emit(f"ОШИБКА: {e}")
            
            self.msleep(10)
        
        self.log_message.emit("Поток порта остановлен")


class PortApp(BaseBotApp):
    """Приложение для автоматизации порта"""
    f4_pressed = pyqtSignal()
    
    def __init__(self):
        # Сначала создаем атрибуты
        self._auto_run_checkbox = None
        self._f4_down = False
        self._autorun_status = None
        self._status_timer = None
        
        # Состояние автобега
        self._autorun_enabled = False
        self._autorun_thread = None
        self._autorun_stop = False
        
        # Для глобальных хуков
        self._global_listener = None
        self._hook_thread = None
        
        # Вызываем родительский __init__
        super().__init__(
            title="Порт",
            window_width=550,
            window_height=500,
            has_resolution=True,
            has_delay=False,
            has_log=True,
            has_counter=True
        )
        
        # Запускаем таймер синхронизации после создания UI
        self._status_timer = QTimer()
        self._status_timer.timeout.connect(self._sync_ui_state)
        self._status_timer.start(500)
        self.f4_pressed.connect(self._toggle_bot)
        hotkeys.register(self)
        
        # Устанавливаем глобальные хуки
        self._setup_global_hooks()
    
    def _setup_global_hooks(self):
        """F4 переключает порт, когда игра находится в фокусе."""
        try:
            from pynput import keyboard
            def on_press(key):
                if key == keyboard.Key.f4 and not self._f4_down and hotkeys.is_owner(self):
                    self._f4_down = True
                    self.f4_pressed.emit()
            def on_release(key):
                if key == keyboard.Key.f4:
                    self._f4_down = False
            self._global_listener = keyboard.Listener(on_press=on_press, on_release=on_release)
            self._global_listener.start()
        except Exception as e:
            self._add_log(f"F4 недоступна: {e}")
    
    def _autorun_worker(self):
        """Поток автобега - просто зажимает клавиши"""
        try:
            INPUT_LIB.keyDown('shift')
            time.sleep(0.05)
            if self._autorun_stop:
                return
            INPUT_LIB.keyDown('w')
            while not self._autorun_stop:
                time.sleep(0.1)
        finally:
            INPUT_LIB.keyUp('w')
            INPUT_LIB.keyUp('shift')
    
    def _start_autorun(self):
        """Включить автобег"""
        self._add_log(f"🔧 _start_autorun вызван, текущее состояние: {self._autorun_enabled}")
        
        if self._autorun_enabled:
            self._add_log("ℹ️ Автобег уже включен")
            return
        
        self._autorun_enabled = True
        self._autorun_stop = False
        self._autorun_thread = threading.Thread(target=self._autorun_worker, daemon=True)
        self._autorun_thread.start()
        
        self._add_log("✅ Автобег ВКЛЮЧЕН (Shift + W зажаты)")
        self._update_autorun_status()
        
        # Синхронизируем чекбокс
        if self._auto_run_checkbox:
            self._auto_run_checkbox.blockSignals(True)
            self._auto_run_checkbox.setChecked(True)
            self._auto_run_checkbox.blockSignals(False)
    
    def _stop_autorun(self):
        """Выключить автобег"""
        self._add_log(f"🔧 _stop_autorun вызван, текущее состояние: {self._autorun_enabled}")
        
        if not self._autorun_enabled:
            self._add_log("ℹ️ Автобег уже выключен")
            return
        
        self._autorun_enabled = False
        self._autorun_stop = True
        
        if self._autorun_thread:
            self._autorun_thread.join(timeout=1.0)
            self._autorun_thread = None
        
        INPUT_LIB.keyUp('w')
        INPUT_LIB.keyUp('shift')
        
        self._add_log("✅ Автобег ВЫКЛЮЧЕН")
        self._update_autorun_status()
        
        # Синхронизируем чекбокс
        if self._auto_run_checkbox:
            self._auto_run_checkbox.blockSignals(True)
            self._auto_run_checkbox.setChecked(False)
            self._auto_run_checkbox.blockSignals(False)
    
    def _sync_ui_state(self):
        """Синхронизирует UI с состоянием автобега"""
        if self._auto_run_checkbox:
            current = self._auto_run_checkbox.isChecked()
            if current != self._autorun_enabled:
                self._auto_run_checkbox.blockSignals(True)
                self._auto_run_checkbox.setChecked(self._autorun_enabled)
                self._auto_run_checkbox.blockSignals(False)
        
        self._update_autorun_status()
    
    def _update_autorun_status(self):
        """Обновляет статус автобега в UI"""
        if not self._autorun_status:
            return
        
        if self._autorun_enabled:
            self._autorun_status.setText("● Автобег ВКЛЮЧЕН")
            self._autorun_status.setStyleSheet("color: #4CAF50; font-size: 11px; font-weight: bold;")
        else:
            self._autorun_status.setText("● Автобег выключен")
            self._autorun_status.setStyleSheet("color: #888888; font-size: 11px;")
    
    def _add_custom_settings(self, parent_layout: QVBoxLayout) -> None:
        """Добавляет фрейм автобега"""
        auto_run_frame = QFrame()
        auto_run_frame.setStyleSheet(FRAME_STYLES["frame"])
        auto_run_layout = QVBoxLayout(auto_run_frame)
        auto_run_layout.setContentsMargins(15, 10, 15, 10)
        
        # Чекбокс с горячей клавишей
        checkbox_layout = QHBoxLayout()
        self._auto_run_checkbox = QCheckBox("Автобег (Shift + W)")
        self._auto_run_checkbox.setStyleSheet(CHECKBOX_STYLES["standard"])
        self._auto_run_checkbox.stateChanged.connect(self._on_auto_run_toggled)
        checkbox_layout.addWidget(self._auto_run_checkbox)
        
        # Индикаторы горячих клавиш
        hotkeys_layout = QHBoxLayout()
        
        f4_label = QLabel("F4 — запуск / остановка порта")
        f4_label.setStyleSheet("""
            QLabel {
                background-color: #3c3c3c;
                color: #4CAF50;
                font-weight: bold;
                padding: 2px 8px;
                border-radius: 4px;
                font-size: 11px;
                font-family: monospace;
            }
        """)
        
        hotkeys_layout.addWidget(f4_label)
        hotkeys_layout.addStretch()
        
        auto_run_layout.addLayout(checkbox_layout)
        auto_run_layout.addLayout(hotkeys_layout)
        
        # Статус автобега
        self._autorun_status = QLabel("● Автобег выключен")
        self._autorun_status.setStyleSheet("color: #888888; font-size: 11px;")
        self._autorun_status.setAlignment(Qt.AlignCenter)
        auto_run_layout.addWidget(self._autorun_status)
        
        parent_layout.addWidget(auto_run_frame)
        
        # Информационная метка о боте
        info_label = QLabel("Бот будет нажимать E при обнаружении зелёного цвета")
        info_label.setStyleSheet(LABEL_STYLES["muted"])
        info_label.setAlignment(Qt.AlignCenter)
        info_label.setWordWrap(True)
        parent_layout.addWidget(info_label)
        
        # Информация о библиотеке
        if not KEYBOARD_AVAILABLE:
            warn_label = QLabel("Для F4 вне окна нужен pynput")
            warn_label.setStyleSheet("color: #ff9800; font-size: 10px; padding: 2px;")
            warn_label.setAlignment(Qt.AlignCenter)
            parent_layout.addWidget(warn_label)
        else:
            info_label = QLabel(f"✓ Глобальные хуки активны (используется {KEYBOARD_LIB})")
            info_label.setStyleSheet("color: #4CAF50; font-size: 10px; padding: 2px;")
            info_label.setAlignment(Qt.AlignCenter)
            parent_layout.addWidget(info_label)
    
    def _on_auto_run_toggled(self, state: int):
        """Обработчик чекбокса автобега"""
        enabled = (state == Qt.Checked)
        
        if enabled != self._autorun_enabled:
            if enabled:
                self._start_autorun()
            else:
                self._stop_autorun()
    
    def _get_counter_text(self) -> str:
        return "Коробок:"
    
    def _create_worker(self) -> Optional[BaseWorker]:
        return PortWorker(self._resolution_mode)
    
    def _start_bot(self) -> None:
        """Запускает бота"""
        super()._start_bot()
        
        self._worker = self._create_worker()
        if self._worker:
            self._worker.action_completed.connect(self._increment_counter)
            self._worker.log_message.connect(self._add_log)
            self._worker.status_updated.connect(self._update_status)
            self._worker.start()
            self._add_log(f"Запуск порта. Разрешение: {self._resolution_mode}")
    
    def _load_settings(self) -> None:
        """Загружает сохраненные настройки"""
        self._resolution_mode = config.get("port", "resolution_mode", "FullHD")
        auto_run = config.get("port", "auto_run", False)
        
        self._set_resolution(self._resolution_mode)
        
        if self._auto_run_checkbox:
            self._auto_run_checkbox.setChecked(auto_run)
            if auto_run:
                self._start_autorun()
        
        counter_visible = config.get("port", "counter_visible", False)
        if counter_visible and self._counter_window and self._counter_btn:
            self._counter_window.show()
            self._counter_btn.setText("Скрыть счётчик")
    
    def _save_settings(self) -> None:
        """Сохраняет текущие настройки"""
        config.set_multiple("port", {
            "resolution_mode": self._resolution_mode,
            "auto_run": self._autorun_enabled,
            "counter_visible": self._counter_window.isVisible() if self._counter_window else False
        })
    
    def closeEvent(self, event) -> None:
        """Обработчик закрытия окна"""
        if self._status_timer:
            self._status_timer.stop()
        
        self._stop_autorun()
        
        # Останавливаем глобальный слушатель
        if self._global_listener:
            try:
                self._global_listener.stop()
            except:
                pass
        hotkeys.unregister(self)
        
        super().closeEvent(event)


def main():
    app = QApplication(sys.argv)
    window = PortApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == "__main__":
    main()
