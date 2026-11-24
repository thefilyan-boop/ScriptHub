import sys
import os
from pathlib import Path

_project_root = Path(__file__).resolve().parent
_modules_dir = _project_root / "internal"
sys.path.insert(0, str(_modules_dir))

# Qt 5 on Windows can fail to load qwindows.dll from a Cyrillic user profile.
# Prefer the ASCII-only runtime installed for this project when available.
_qt_runtime = Path("C:/ScriptHubRuntime313")
if _qt_runtime.is_dir():
    sys.path.insert(0, str(_qt_runtime))
    os.environ["QT_QPA_PLATFORM_PLUGIN_PATH"] = str(_qt_runtime / "PyQt5" / "Qt5" / "plugins" / "platforms")
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, 
                             QHBoxLayout, QPushButton, QLabel, QFrame, QGridLayout,
                             QMessageBox, QDialog, QScrollArea, QCheckBox,
                             QStackedWidget, QGraphicsBlurEffect, QGraphicsOpacityEffect)
from PyQt5.QtCore import Qt, QPropertyAnimation, QEasingCurve, QParallelAnimationGroup
from PyQt5.QtGui import QFont, QPalette, QColor, QIcon, QPixmap

# Импортируем все модули
from builder import BuilderApp
from cooking import CookingBotApp
from gym import GymApp
from lucky_wheel import LuckyWheelApp
from mining import MiningBotApp
from port import PortApp
from antiafk import MainWindow as AntiAFKWindow
from turner import TurnerApp
from seamstress import SeamstressApp
from catch_pda import CatchPDAApp
from farm_cows import FarmCowsApp
from components.config_manager import config
from ahk_legacy import ConstructionApp, RaguApp, SmuziApp
from cooldowns import CooldownsApp


class SettingsDialog(QDialog):
    """Диалоговое окно настроек видимости модулей"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.parent = parent
        self.initUI()
        self.load_settings()
    
    def initUI(self):
        self.setWindowTitle("Настройка ботов")
        self.setFixedSize(400, 450)
        self.setStyleSheet("""
            QDialog {
                background-color: #2b2b2b;
            }
            QLabel {
                color: #ffffff;
                font-size: 13px;
                font-weight: bold;
                padding: 8px;
            }
            QCheckBox {
                color: #cccccc;
                font-size: 12px;
                spacing: 6px;
            }
            QCheckBox::indicator {
                width: 16px;
                height: 16px;
            }
            QPushButton {
                background-color: #00adb5;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 6px 12px;
                font-size: 11px;
                font-weight: bold;
                min-width: 70px;
            }
            QPushButton:hover {
                background-color: #0098a0;
            }
            QPushButton#close_btn {
                background-color: #555555;
            }
            QPushButton#close_btn:hover {
                background-color: #666666;
            }
        """)
        
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)
        layout.setSpacing(10)
        
        # Заголовок
        title_label = QLabel("Выберите отображаемые боты")
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        # Область прокрутки для чекбоксов
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                background-color: #3c3c3c;
                width: 10px;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical {
                background-color: #00adb5;
                border-radius: 5px;
                min-height: 20px;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        # Контейнер для чекбоксов
        checkbox_container = QWidget()
        checkbox_layout = QVBoxLayout(checkbox_container)
        checkbox_layout.setContentsMargins(5, 5, 5, 5)
        checkbox_layout.setSpacing(6)
        
        # Список модулей с их идентификаторами и отображаемыми названиями
        self.modules = [
            ("afk", "🎮 AFK+"),
            ("lucky_wheel", "🎡 Колесо удачи"),
            ("cooking", "👨‍🍳 Готовка"),
            ("gym", "💪 Тренажерный зал"),
            ("builder", "🏗️ Стройка"),
            ("port", "⚓ Порт"),
            ("mining", "⛏️ Шахта"),
            ("farm_cows", "🐄 Коровник"),
            ("turner", "🔧 Токарь"),
            ("seamstress", "🧵 Швея"),
            ("catch_pda", "🎣 Ловля PDA"),
            ("construction_spam", "⌨️ Стройка — спам"),
            ("ragu", "🍲 Рагу"),
            ("smuzi", "🥤 Смузи"),
            ("cooldowns", "Таймеры откатов"),
        ]
        
        self.checkboxes = {}
        
        for module_id, display_name in self.modules:
            checkbox = QCheckBox(display_name)
            checkbox.setProperty("module_id", module_id)
            checkbox_layout.addWidget(checkbox)
            self.checkboxes[module_id] = checkbox
        
        checkbox_layout.addStretch()
        scroll_area.setWidget(checkbox_container)
        layout.addWidget(scroll_area)
        
        # Кнопки управления
        buttons_layout = QHBoxLayout()
        buttons_layout.setSpacing(8)
        
        select_all_btn = QPushButton("Выбрать все")
        select_all_btn.clicked.connect(self.select_all)
        buttons_layout.addWidget(select_all_btn)
        
        deselect_all_btn = QPushButton("Снять все")
        deselect_all_btn.clicked.connect(self.deselect_all)
        buttons_layout.addWidget(deselect_all_btn)
        
        buttons_layout.addStretch()
        
        save_btn = QPushButton("Сохранить")
        save_btn.clicked.connect(self.save_settings)
        buttons_layout.addWidget(save_btn)
        
        close_btn = QPushButton("Закрыть")
        close_btn.setObjectName("close_btn")
        close_btn.clicked.connect(self.close)
        buttons_layout.addWidget(close_btn)
        
        layout.addLayout(buttons_layout)
    
    def load_settings(self):
        """Загружает настройки видимости модулей"""
        for module_id, checkbox in self.checkboxes.items():
            visible = config.get("main_window", f"show_{module_id}", True)
            checkbox.setChecked(visible)
    
    def save_settings(self):
        """Сохраняет настройки видимости модулей"""
        for module_id, checkbox in self.checkboxes.items():
            config.set("main_window", f"show_{module_id}", checkbox.isChecked())
        
        # Обновляем главное окно
        if self.parent:
            self.parent.rebuild_modules_grid()
        
        self.close()
    
    def select_all(self):
        """Выбирает все чекбоксы"""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(True)
    
    def deselect_all(self):
        """Снимает все чекбоксы"""
        for checkbox in self.checkboxes.values():
            checkbox.setChecked(False)


class MainApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.open_windows = []  # Список открытых окон
        self.modules_frame = None  # Фрейм с модулями
        self.modules_layout = None  # Layout модулей
        self.initUI()
        
    def initUI(self):
        self.setWindowTitle("ScriptHub")
        self.setGeometry(100, 100, 1180, 760)

        self.setStyleSheet("""
            QMainWindow, QWidget { background-color: #071216; color: #edf8f6; }
            QLabel { color: #edf8f6; }
            QScrollArea { border: none; background: transparent; }
            QPushButton#settings_btn {
                background-color: rgba(146, 197, 192, 0.08);
                color: #c4d8d6;
                border: 1px solid rgba(173, 221, 214, 0.18);
                border: none;
                border-radius: 10px;
                padding: 6px 12px;
                font-size: 14px;
            }
            QPushButton#settings_btn:hover {
                background-color: rgba(146, 197, 192, 0.18);
            }
        """)

        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        self.background_label = QLabel(central_widget)
        self.background_label.setPixmap(QPixmap(str(_project_root / "assets" / "hero_background.png")))
        self.background_label.setScaledContents(True)
        blur = QGraphicsBlurEffect(self.background_label)
        blur.setBlurRadius(9.0)
        self.background_label.setGraphicsEffect(blur)
        self.background_label.lower()

        self.background_overlay = QFrame(central_widget)
        self.background_overlay.setStyleSheet("background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1, stop: 0 rgba(7, 28, 31, 112), stop: 0.55 rgba(5, 14, 18, 76), stop: 1 rgba(2, 8, 12, 148));")

        self.pages_view = QScrollArea(central_widget)
        self.pages_view.setFrameShape(QFrame.NoFrame)
        self.pages_view.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pages_view.setVerticalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        self.pages_view.setWidgetResizable(False)
        self.pages_view.setStyleSheet("background: transparent; border: none;")
        self.pages = QWidget()
        self.pages.setStyleSheet("background: transparent;")
        self.pages_view.setWidget(self.pages)
        self.pages_view.raise_()
        self.background_overlay.raise_()
        self.pages_view.raise_()
        self.transitioning = False
        self.current_page = 0

        landing = QWidget()
        landing.setStyleSheet("background: transparent;")
        landing_layout = QVBoxLayout(landing)
        landing_layout.setContentsMargins(44, 42, 44, 32)
        landing_layout.addStretch(2)

        eyebrow = QLabel("AUTOMATION SUITE  /  GTA 5 RP")
        eyebrow.setAlignment(Qt.AlignCenter)
        eyebrow.setStyleSheet("color: #9ac8c1; letter-spacing: 3px; font: 600 10pt 'Segoe UI';")
        landing_layout.addWidget(eyebrow)

        title = QLabel("ScriptHub")
        title.setAlignment(Qt.AlignCenter)
        title.setFont(QFont("Georgia", 64, QFont.Bold))
        title.setStyleSheet("color: #f3fbf8; background: transparent; padding: 8px;")
        landing_layout.addWidget(title)

        tagline = QLabel("Скрипты, которые держат ритм игры.")
        tagline.setAlignment(Qt.AlignCenter)
        tagline.setStyleSheet("color: #c0d6d2; font: 18px 'Segoe UI';")
        landing_layout.addWidget(tagline)
        landing_layout.addSpacing(28)

        self.scripts_btn = QPushButton("СКРИПТЫ")
        self.scripts_btn.setCursor(Qt.PointingHandCursor)
        self.scripts_btn.setFixedSize(238, 54)
        self.scripts_btn.setStyleSheet("""
            QPushButton { color: #071216; background: #d5eee7; border: none; border-radius: 27px;
                font: 700 10pt 'Segoe UI'; letter-spacing: 1px; }
            QPushButton:hover { background: #ffffff; }
            QPushButton:pressed { background: #a8d9ce; }
        """)
        landing_layout.addWidget(self.scripts_btn, 0, Qt.AlignCenter)

        chevrons = QLabel("⌄\n⌄")
        chevrons.setAlignment(Qt.AlignCenter)
        chevrons.setStyleSheet("color: #d5eee7; font: 22px 'Segoe UI'; line-height: 12px;")
        landing_layout.addWidget(chevrons)
        landing_layout.addStretch(3)

        signature = QLabel("quiet tools / clear focus")
        signature.setAlignment(Qt.AlignCenter)
        signature.setStyleSheet("color: rgba(213, 238, 231, 0.55); font: 10px 'Segoe UI'; letter-spacing: 2px;")
        landing_layout.addWidget(signature)
        self.pages_layout = QVBoxLayout(self.pages)
        self.pages_layout.setContentsMargins(0, 0, 0, 0)
        self.pages_layout.setSpacing(0)
        self.pages_layout.addWidget(landing)

        scripts_page = QWidget()
        scripts_page.setStyleSheet("background: qlineargradient(x1: 0, y1: 0, x2: 1, y2: 1, stop: 0 rgba(8, 29, 32, 238), stop: 0.58 rgba(7, 18, 22, 232), stop: 1 rgba(19, 29, 37, 242));")
        page_layout = QVBoxLayout(scripts_page)
        page_layout.setContentsMargins(30, 24, 30, 20)
        page_layout.setSpacing(14)
        topbar = QHBoxLayout()
        back_btn = QPushButton("‹  На главную")
        back_btn.setCursor(Qt.PointingHandCursor)
        back_btn.setStyleSheet("QPushButton { color: #b7d9d3; background: transparent; border: none; font: 13px 'Segoe UI'; } QPushButton:hover { color: #ffffff; }")
        back_btn.clicked.connect(self.show_landing)
        topbar.addWidget(back_btn)
        topbar.addStretch()
        page_title = QLabel("Скрипты")
        page_title.setFont(QFont("Georgia", 28, QFont.Bold))
        page_title.setStyleSheet("color: #f3fbf8;")
        topbar.addWidget(page_title)
        topbar.addStretch()
        self.settings_btn = QPushButton("Настроить разделы")
        self.settings_btn.setObjectName("settings_btn")
        self.settings_btn.setCursor(Qt.PointingHandCursor)
        self.settings_btn.clicked.connect(self.open_settings)
        topbar.addWidget(self.settings_btn)
        page_layout.addLayout(topbar)

        self.modules_frame = QWidget()
        self.modules_frame.setStyleSheet("background: transparent; border: none;")
        self.modules_layout = QVBoxLayout(self.modules_frame)
        self.modules_layout.setSpacing(16)
        self.modules_layout.setContentsMargins(0, 0, 0, 0)
        self._group_animations = {}
        self.rebuild_modules_grid()
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setWidget(self.modules_frame)
        page_layout.addWidget(scroll_area, 1)

        footer = QHBoxLayout()
        self.windows_label = QLabel("Открытые окна: 0")
        self.windows_label.setStyleSheet("color: #8ca8a4; font-size: 11px;")
        footer.addWidget(self.windows_label)
        footer.addStretch()
        self.close_all_btn = QPushButton("Закрыть все окна")
        self.close_all_btn.setCursor(Qt.PointingHandCursor)
        self.close_all_btn.setStyleSheet("QPushButton { color: #f3d3d3; background: rgba(159, 57, 57, 0.34); border: 1px solid rgba(245, 150, 150, 0.25); border-radius: 10px; padding: 8px 16px; font-weight: bold; } QPushButton:hover { background: rgba(189, 63, 63, 0.5); } QPushButton:disabled { color: #73827f; background: rgba(80, 90, 89, 0.25); border-color: transparent; }")
        self.close_all_btn.clicked.connect(self.close_all_windows)
        self.close_all_btn.setEnabled(False)
        footer.addWidget(self.close_all_btn)
        page_layout.addLayout(footer)
        self.pages_layout.addWidget(scripts_page)
        self.landing_page = landing
        self.scripts_page = scripts_page
        self.scripts_btn.clicked.connect(self.show_scripts)
        self.pages_view.setGeometry(0, 0, self.width(), self.height())

    def show_scripts(self):
        """Свайп-переход к меню скриптов."""
        self.slide_to(self.height())

    def show_landing(self):
        """Свайп-переход обратно на стартовый экран."""
        self.slide_to(0)

    def slide_to(self, value):
        if self.transitioning:
            return
        self.transitioning = True
        self.current_page = 1 if value else 0
        animation = QPropertyAnimation(self.pages_view.verticalScrollBar(), b"value", self)
        animation.setDuration(620)
        animation.setStartValue(self.pages_view.verticalScrollBar().value())
        animation.setEndValue(value)
        animation.setEasingCurve(QEasingCurve.OutCubic)
        animation.finished.connect(lambda: setattr(self, "transitioning", False))
        self._slide_animation = animation
        animation.start()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        if hasattr(self, "background_label"):
            self.background_label.setGeometry(self.rect())
            self.background_overlay.setGeometry(self.rect())
            self.pages_view.setGeometry(self.rect())
            self.pages.setFixedSize(self.width(), self.height() * 2)
            self.landing_page.setFixedSize(self.width(), self.height())
            self.scripts_page.setFixedSize(self.width(), self.height())
            self.pages_view.verticalScrollBar().setValue(self.current_page * self.height())
    
    def open_settings(self):
        """Открывает окно настроек отображения ботов"""
        dialog = SettingsDialog(self)
        dialog.exec_()
    
    def rebuild_modules_grid(self):
        """Перестраивает сетку модулей на основе сохранённых настроек"""
        # Очищаем текущие модули
        if self.modules_layout:
            while self.modules_layout.count():
                item = self.modules_layout.takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
        
        # Список модулей для сетки
        all_modules = [
            ("afk", "AFK+", self.open_antiafk, "🎮"),
            ("lucky_wheel", "Колесо удачи", self.open_lucky_wheel, "🎡"),
            ("cooking", "Готовка", self.open_cooking, "👨‍🍳"),
            ("gym", "Тренажерный зал", self.open_gym, "💪"),
            ("builder", "Стройка", self.open_builder, "🏗️"),
            ("construction_spam", "Стройка — спам", self.open_construction, "⌨️"),
            ("ragu", "Рагу", self.open_ragu, "🍲"),
            ("smuzi", "Смузи", self.open_smuzi, "🥤"),
            ("port", "Порт", self.open_port, "⚓"),
            ("mining", "Шахта", self.open_mining, "⛏️"),
            ("farm_cows", "Коровник", self.open_farm_cows, "🐄"),
            ("turner", "Токарь", self.open_turner, "🔧"),
            ("seamstress", "Швея", self.open_seamstress, "🧵"),
            ("catch_pda", "Ловля PDA", self.open_catch_pda, "🎣"),
            ("cooldowns", "Таймеры откатов", self.open_cooldowns, ""),
        ]
        
        # Фильтруем модули по настройкам видимости
        visible_modules = []
        for module_id, title, callback, icon in all_modules:
            if config.get("main_window", f"show_{module_id}", True):
                visible_modules.append((module_id, title, callback, icon))
        
        groups = [
            ("Работа", {"builder", "construction_spam", "port", "mining", "farm_cows", "turner", "seamstress", "catch_pda"}),
            ("Зал", {"gym"}),
            ("Готовка", {"cooking", "ragu", "smuzi"}),
            ("Прочее", {"afk", "lucky_wheel", "cooldowns"}),
        ]
        for group_name, ids in groups:
            modules = [module for module in visible_modules if module[0] in ids]
            if not modules:
                continue
            heading = QPushButton(f"▸  {group_name}")
            heading.setCheckable(True)
            heading.setFixedHeight(52)
            heading.setStyleSheet("""
                QPushButton { text-align: left; padding: 0 18px; color: #e6f4f0;
                    font: bold 14pt 'Segoe UI'; background: rgba(31, 70, 70, 0.72);
                    border: 1px solid rgba(153, 211, 201, 0.25); border-radius: 12px; }
                QPushButton:hover { background: rgba(53, 105, 101, 0.82); border-color: #a9e1d5; }
                QPushButton:checked { background: rgba(40, 93, 88, 0.92); border-color: #a9e1d5; }
            """)
            self.modules_layout.addWidget(heading)
            content = QWidget()
            grid = QGridLayout(content)
            grid.setContentsMargins(6, 4, 6, 4)
            grid.setSpacing(12)
            for index, (module_id, title, callback, icon) in enumerate(modules):
                grid.addWidget(self.create_module_card(icon, title, callback, module_id), index // 4, index % 4)
            content.setMaximumHeight(0)
            content.setVisible(False)
            opacity = QGraphicsOpacityEffect(content)
            opacity.setOpacity(0.0)
            content.setGraphicsEffect(opacity)
            self._group_animations[group_name] = (content, opacity)
            heading.toggled.connect(lambda checked, panel=content, button=heading, name=group_name:
                                    self.animate_group(checked, panel, button, name))
            self.modules_layout.addWidget(content)
        self.modules_layout.addStretch()

    def animate_group(self, checked, panel, button, name):
        """Плавно раскрывает или сворачивает кнопки группы."""
        content, opacity = self._group_animations.get(name, (panel, panel.graphicsEffect()))
        previous = getattr(self, "_group_animation_objects", {}).get(name)
        if previous:
            previous.stop()

        button.setText(f"{'▾' if checked else '▸'}  {name}")
        if checked:
            panel.setVisible(True)
            panel.setMaximumHeight(0)
            opacity.setOpacity(0.0)
            target_height = max(panel.sizeHint().height(), 1)
            start_height, end_height = 0, target_height
            start_opacity, end_opacity = 0.0, 1.0
        else:
            start_height, end_height = panel.height(), 0
            start_opacity, end_opacity = opacity.opacity(), 0.0

        height_animation = QPropertyAnimation(panel, b"maximumHeight")
        height_animation.setDuration(420)
        height_animation.setStartValue(start_height)
        height_animation.setEndValue(end_height)
        height_animation.setEasingCurve(QEasingCurve.OutCubic if checked else QEasingCurve.InCubic)

        opacity_animation = QPropertyAnimation(opacity, b"opacity")
        opacity_animation.setDuration(320)
        opacity_animation.setStartValue(start_opacity)
        opacity_animation.setEndValue(end_opacity)
        opacity_animation.setEasingCurve(QEasingCurve.OutCubic if checked else QEasingCurve.InCubic)

        animation = QParallelAnimationGroup(self)
        animation.addAnimation(height_animation)
        animation.addAnimation(opacity_animation)
        if not checked:
            animation.finished.connect(lambda: panel.setVisible(False))
        self._group_animation_objects = getattr(self, "_group_animation_objects", {})
        self._group_animation_objects[name] = animation
        animation.start()
    
    def create_module_card(self, icon, title, callback, module_id):
        """Создает компактную карточку модуля"""
        card = QPushButton()
        card.setProperty("module_id", module_id)
        card.setMinimumSize(185, 60)
        card.setMaximumHeight(64)
        card.setText(title)
        card.setFont(QFont("Segoe UI", 11, QFont.DemiBold))
        card.setStyleSheet("""
            QPushButton {
                background-color: rgba(18, 37, 42, 0.86);
                border: 1px solid rgba(160, 205, 198, 0.18);
                border-radius: 12px;
                text-align: center;
                color: #dcefeb;
            }
            QPushButton:hover {
                background-color: rgba(35, 75, 76, 0.92);
                border: 1px solid #a9e1d5;
            }
            QPushButton:pressed {
                background-color: rgba(52, 112, 107, 0.95);
                border: 1px solid #d5eee7;
            }
        """)
        
        card.setToolTip(f"Нажмите, чтобы открыть {title}")
        card.clicked.connect(callback)
        
        return card
    
    def create_empty_card(self):
        """Создает пустую карточку-заполнитель"""
        card = QWidget()
        card.setMinimumSize(180, 100)
        card.setMaximumSize(220, 120)
        card.setStyleSheet("""
            QWidget {
                background-color: transparent;
                border: none;
            }
        """)
        return card
    
    def open_farm_cows(self):
        window = FarmCowsApp()
        self.setup_window(window, "Коровник")

    def open_turner(self):
        window = TurnerApp()
        self.setup_window(window, "Токарь")
    
    def open_seamstress(self):
        window = SeamstressApp()
        self.setup_window(window, "Швея")
    
    def open_builder(self):
        window = BuilderApp()
        self.setup_window(window, "Стройка")

    def open_construction(self):
        window = ConstructionApp()
        self.setup_window(window, "Стройка — спам клавиш")

    def open_ragu(self):
        window = RaguApp()
        self.setup_window(window, "Рагу")

    def open_smuzi(self):
        window = SmuziApp()
        self.setup_window(window, "Смузи")
    
    def open_cooking(self):
        window = CookingBotApp()
        self.setup_window(window, "Готовка")
    
    def open_gym(self):
        window = GymApp()
        self.setup_window(window, "Тренажерный зал")
    
    def open_lucky_wheel(self):
        window = LuckyWheelApp()
        self.setup_window(window, "Колесо удачи")
    
    def open_mining(self):
        window = MiningBotApp()
        self.setup_window(window, "Шахта")
    
    def open_port(self):
        window = PortApp()
        self.setup_window(window, "Порт")
    
    def open_antiafk(self):
        window = AntiAFKWindow()
        self.setup_window(window, "Anti-AFK")

    def open_cooldowns(self):
        window = CooldownsApp()
        self.setup_window(window, "Таймеры откатов")
    
    def open_catch_pda(self):
        window = CatchPDAApp()
        self.setup_window(window, "Catch PDA")
    
    def setup_window(self, window, title):
        """Настраивает и показывает окно"""
        original_close = window.closeEvent
        
        def custom_close(event):
            if window in self.open_windows:
                self.open_windows.remove(window)
                self.update_windows_counter()
            if original_close:
                original_close(event)
        
        window.closeEvent = custom_close
        
        def on_destroyed():
            if window in self.open_windows:
                self.open_windows.remove(window)
                self.update_windows_counter()
        
        window.destroyed.connect(on_destroyed)
        
        self.open_windows.append(window)
        window.setWindowTitle(f"{title} — ScriptHub")
        window.show()
        self.update_windows_counter()
    
    def update_windows_counter(self):
        count = len(self.open_windows)
        self.windows_label.setText(f"Открытые окна: {count}")
        self.close_all_btn.setEnabled(count > 0)
    
    def close_all_windows(self):
        for window in self.open_windows[:]:
            if window and hasattr(window, 'close'):
                try:
                    window.close()
                except:
                    pass
        
        self.open_windows.clear()
        self.update_windows_counter()
    
    def closeEvent(self, event):
        self.close_all_windows()
        event.accept()


def main():
    app = QApplication(sys.argv)
    app.setStyle('Fusion')
    
    # Темная палитра
    palette = QPalette()
    palette.setColor(QPalette.Window, QColor(30, 30, 30))
    palette.setColor(QPalette.WindowText, Qt.white)
    palette.setColor(QPalette.Base, QColor(25, 25, 25))
    palette.setColor(QPalette.AlternateBase, QColor(30, 30, 30))
    palette.setColor(QPalette.ToolTipBase, Qt.white)
    palette.setColor(QPalette.ToolTipText, Qt.white)
    palette.setColor(QPalette.Text, Qt.white)
    palette.setColor(QPalette.Button, QColor(60, 60, 60))
    palette.setColor(QPalette.ButtonText, Qt.white)
    palette.setColor(QPalette.BrightText, Qt.red)
    palette.setColor(QPalette.Link, QColor(42, 130, 218))
    palette.setColor(QPalette.Highlight, QColor(42, 130, 218))
    palette.setColor(QPalette.HighlightedText, Qt.black)
    app.setPalette(palette)
    
    app.setStyleSheet("""
        QToolTip {
            color: #ffffff;
            background-color: #2b2b2b;
            border: 1px solid #555555;
            padding: 5px;
            border-radius: 3px;
        }
    """)
    
    window = MainApp()
    window.show()
    sys.exit(app.exec_())


if __name__ == '__main__':
    main()
