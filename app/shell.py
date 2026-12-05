"""
app/shell.py
Main application window shell for Humanizer Desktop.
Hosts the top navigation bar, language switcher, and view stack.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QStackedWidget, QStatusBar, QApplication
)
from PySide6.QtCore import Qt

from .i18n import LocalizationManager
from .views import EditorView, SettingsView


class HumanizerShell(QMainWindow):
    """
    Primary desktop shell managing high-level view transitions,
    instant bilingual RTL/LTR switching, and system status indicators.
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setWindowTitle("Humanizer Desktop")
        self.setMinimumSize(1050, 720)
        self.resize(1200, 800)

        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._on_language_changed)

    def _init_ui(self) -> None:
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        root_layout = QVBoxLayout(central_widget)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.setSpacing(0)

        # 1. Shell Top Header Bar
        self.header = QWidget()
        self.header.setObjectName("shellHeader")
        header_layout = QHBoxLayout(self.header)
        header_layout.setContentsMargins(20, 12, 20, 12)
        header_layout.setSpacing(16)

        # Branding
        branding_layout = QVBoxLayout()
        branding_layout.setSpacing(2)

        self.lbl_title = QLabel("Humanizer Desktop")
        self.lbl_title.setObjectName("appTitle")
        branding_layout.addWidget(self.lbl_title)

        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setObjectName("appSubtitle")
        branding_layout.addWidget(self.lbl_subtitle)

        header_layout.addLayout(branding_layout)
        header_layout.addStretch()

        # View Switcher Tabs
        nav_layout = QHBoxLayout()
        nav_layout.setSpacing(8)

        self.btn_nav_editor = QPushButton()
        self.btn_nav_editor.clicked.connect(lambda: self.switch_view(0))
        nav_layout.addWidget(self.btn_nav_editor)

        self.btn_nav_settings = QPushButton()
        self.btn_nav_settings.clicked.connect(lambda: self.switch_view(1))
        nav_layout.addWidget(self.btn_nav_settings)

        header_layout.addLayout(nav_layout)
        header_layout.addSpacing(16)

        # Language Toggle Button (AR / EN)
        self.btn_lang = QPushButton()
        self.btn_lang.setStyleSheet("border-color: #38bdf8; color: #38bdf8; font-weight: 700; min-width: 80px;")
        self.btn_lang.clicked.connect(self._toggle_language)
        header_layout.addWidget(self.btn_lang)

        root_layout.addWidget(self.header)

        # 2. Central Stacked Views
        self.stack = QStackedWidget()
        self.view_editor = EditorView()
        self.view_settings = SettingsView()

        self.stack.addWidget(self.view_editor)
        self.stack.addWidget(self.view_settings)

        root_layout.addWidget(self.stack, stretch=1)

        # 3. Status Bar
        self.status_bar = QStatusBar()
        self.setStatusBar(self.status_bar)

        self.lbl_status_left = QLabel()
        self.lbl_status_left.setContentsMargins(12, 0, 12, 0)
        self.status_bar.addWidget(self.lbl_status_left)

        self.lbl_status_version = QLabel("v0.5.0 | 100% Offline-First")
        self.lbl_status_version.setStyleSheet("color: #64748b; font-weight: 600; padding-left: 12px; padding-right: 12px;")
        self.status_bar.addPermanentWidget(self.lbl_status_version)

        self._retranslate_ui()

    def switch_view(self, index: int) -> None:
        """Transitions between views."""
        self.stack.setCurrentIndex(index)
        self.btn_nav_editor.setStyleSheet("color: #38bdf8; border-color: #38bdf8;" if index == 0 else "")
        self.btn_nav_settings.setStyleSheet("color: #38bdf8; border-color: #38bdf8;" if index == 1 else "")

    def _toggle_language(self) -> None:
        LocalizationManager.get_instance().toggle_language()

    def _on_language_changed(self, lang_code: str) -> None:
        loc = LocalizationManager.get_instance()
        QApplication.setLayoutDirection(loc.layout_direction())
        self.setLayoutDirection(loc.layout_direction())
        self._retranslate_ui()

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.setWindowTitle("Humanizer Desktop v0.5.0")
        self.lbl_title.setText(loc.tr("app_title"))
        self.lbl_subtitle.setText(loc.tr("app_subtitle"))
        self.btn_nav_editor.setText(f"📝 {loc.tr('tab_editor')}")
        self.btn_nav_settings.setText(f"⚙️ {loc.tr('tab_settings')}")
        self.btn_lang.setText(f"🌐 {loc.tr('lang_toggle')}")
        self.lbl_status_left.setText(loc.tr("status_ready"))
