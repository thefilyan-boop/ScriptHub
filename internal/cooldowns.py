"""Configurable GTA 5RP cooldown reminders."""

from PyQt5.QtCore import QTimer
from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QListWidget,
    QLineEdit, QSpinBox, QPushButton,
)

from components.cooldown_core import Cooldown, CooldownStore


class CooldownsApp(QWidget):
    def __init__(self, store: CooldownStore | None = None):
        super().__init__()
        self.store = store or CooldownStore()
        self.items: list[Cooldown] = []
        self.setWindowTitle("Таймеры GTA 5RP")
        self.setFixedSize(540, 460)
        self.setStyleSheet("""
            QWidget { background: #101927; color: #edf3fa; font: 11pt 'Segoe UI'; }
            QListWidget, QLineEdit, QSpinBox { background: #1a293b; color: #edf3fa;
                border: 1px solid #334a65; border-radius: 6px; padding: 6px; }
            QPushButton { background: #203b59; color: #edf3fa; border: 1px solid #416286;
                border-radius: 7px; padding: 8px 12px; }
            QPushButton:hover { background: #2e547a; }
        """)
        layout = QVBoxLayout(self)
        layout.addWidget(QLabel("Таймеры откатов"))
        layout.addWidget(QLabel("Задайте длительность для своего сервера. Таймеры сохраняются после закрытия."))
        self.list_widget = QListWidget()
        layout.addWidget(self.list_widget)

        form = QHBoxLayout()
        self.name_entry = QLineEdit()
        self.name_entry.setPlaceholderText("Название действия")
        form.addWidget(self.name_entry, 3)
        self.hours_entry = QSpinBox()
        self.hours_entry.setRange(0, 24)
        self.hours_entry.setSuffix(" ч")
        form.addWidget(self.hours_entry)
        self.minutes_entry = QSpinBox()
        self.minutes_entry.setRange(0, 59)
        self.minutes_entry.setSuffix(" мин")
        form.addWidget(self.minutes_entry)
        layout.addLayout(form)

        actions = QHBoxLayout()
        for caption, handler in (
            ("Добавить", self._add), ("Старт / заново", self._start),
            ("Сбросить", self._stop), ("Удалить", self._delete),
        ):
            button = QPushButton(caption)
            button.clicked.connect(handler)
            actions.addWidget(button)
        layout.addLayout(actions)
        self.status = QLabel("")
        layout.addWidget(self.status)
        try:
            self.items = self.store.load()
        except (OSError, ValueError, TypeError) as exc:
            self.status.setText(f"Не удалось загрузить таймеры: {exc}")
        self._refresh()
        self.timer = QTimer(self)
        self.timer.timeout.connect(self._refresh)
        self.timer.start(1000)

    def _selected_index(self) -> int:
        return self.list_widget.currentRow()

    def _refresh(self) -> None:
        selected = self._selected_index()
        self.list_widget.clear()
        for item in self.items:
            remaining = item.remaining()
            if item.ends_at is None:
                suffix = "не запущен"
            elif remaining:
                hours, rem = divmod(remaining, 3600)
                minutes, seconds = divmod(rem, 60)
                suffix = f"{hours:02d}:{minutes:02d}:{seconds:02d}"
            else:
                suffix = "готово"
            self.list_widget.addItem(f"{item.name}  ·  {suffix}")
        if 0 <= selected < len(self.items):
            self.list_widget.setCurrentRow(selected)

    def _save(self) -> None:
        try:
            self.store.save(self.items)
            self.status.setText("Сохранено")
        except OSError as exc:
            self.status.setText(f"Не удалось сохранить: {exc}")

    def _add(self) -> None:
        name = self.name_entry.text().strip()
        duration = self.hours_entry.value() * 3600 + self.minutes_entry.value() * 60
        try:
            if any(item.name.casefold() == name.casefold() for item in self.items):
                raise ValueError("Таймер с таким названием уже существует")
            self.items.append(Cooldown(name, duration))
        except ValueError as exc:
            self.status.setText(str(exc))
            return
        self._refresh()
        self.list_widget.setCurrentRow(len(self.items) - 1)
        self._save()

    def _start(self) -> None:
        index = self._selected_index()
        if index < 0:
            self.status.setText("Выберите таймер")
            return
        self.items[index].start()
        self._refresh()
        self._save()

    def _stop(self) -> None:
        index = self._selected_index()
        if index < 0:
            self.status.setText("Выберите таймер")
            return
        self.items[index].stop()
        self._refresh()
        self._save()

    def _delete(self) -> None:
        index = self._selected_index()
        if index < 0:
            self.status.setText("Выберите таймер")
            return
        del self.items[index]
        self._refresh()
        self._save()

    def closeEvent(self, event) -> None:
        self.timer.stop()
        super().closeEvent(event)
