"""
app/widgets/preset_selector.py
Segment profile selector widget for Humanizer Desktop.
Exposes Universal, Academic, Business, Marketing, and Conversational profiles.
"""

from typing import Optional, Dict
from PySide6.QtWidgets import QWidget, QHBoxLayout, QPushButton, QLabel, QButtonGroup
from PySide6.QtCore import Signal, Qt

from ..i18n import LocalizationManager


class PresetSelectorWidget(QWidget):
    """
    Profile selector chip bar allowing single-click switching between style registers.
    Emits preset_changed signal when the active segment changes.
    """

    preset_changed = Signal(str)

    PRESETS = [
        ("universal", "🌐", "preset_universal"),
        ("academic", "🎓", "preset_academic"),
        ("business", "💼", "preset_business"),
        ("marketing", "🚀", "preset_marketing"),
        ("conversational", "💬", "preset_conversational"),
    ]

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._active_preset = "universal"
        self._buttons: Dict[str, QPushButton] = {}
        self._btn_group = QButtonGroup(self)
        self._btn_group.setExclusive(True)

        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        self.lbl_label = QLabel()
        self.lbl_label.setStyleSheet("font-size: 13px; font-weight: 700; color: #94a3b8;")
        layout.addWidget(self.lbl_label)

        for key, icon, i18n_key in self.PRESETS:
            btn = QPushButton()
            btn.setCheckable(True)
            btn.setProperty("preset_key", key)
            btn.setProperty("i18n_key", i18n_key)
            btn.setProperty("icon_symbol", icon)

            btn.clicked.connect(lambda checked, k=key: self._on_btn_clicked(k))
            self._btn_group.addButton(btn)
            self._buttons[key] = btn
            layout.addWidget(btn)

        self._buttons["universal"].setChecked(True)
        layout.addStretch()
        self._retranslate_ui()

    def _on_btn_clicked(self, key: str) -> None:
        if key != self._active_preset:
            self._active_preset = key
            self.preset_changed.emit(self._active_preset)

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_label.setText(loc.tr("preset_label"))

        for key, btn in self._buttons.items():
            icon = btn.property("icon_symbol")
            i18n_key = btn.property("i18n_key")
            text = loc.tr(i18n_key)
            btn.setText(f"{icon} {text}")

    @property
    def current_preset(self) -> str:
        return self._active_preset

    def set_preset(self, key: str) -> None:
        if key in self._buttons:
            self._buttons[key].setChecked(True)
            self._active_preset = key
