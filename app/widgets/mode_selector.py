"""
app/widgets/mode_selector.py
Engine execution mode toggle (Rule-Based vs Local Edge SLM) for Humanizer Desktop.
Allows selecting between ultra-fast rule processing and deep neural rewriting.
"""

import os
from typing import Optional, List
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QRadioButton, QButtonGroup, QLabel, QComboBox
)
from PySide6.QtCore import Signal, Qt

from ..i18n import LocalizationManager
from engine.slm.engine import SLMEngine


class EngineModeSelectorWidget(QWidget):
    """
    Toggle between Fast Rule-Based processing and Local Neural SLM mode.
    Discovers installed GGUF models and exposes a selection combo box.
    """

    mode_changed = Signal(bool, str)  # (enable_slm, model_path)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._enable_slm: bool = False
        self._discovered_models: List[str] = []

        self._init_ui()
        self._discover_models()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        layout = QHBoxLayout(self)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(12)

        self.lbl_mode_title = QLabel()
        self.lbl_mode_title.setStyleSheet("font-size: 13px; font-weight: 700; color: #94a3b8;")
        layout.addWidget(self.lbl_mode_title)

        self.btn_group = QButtonGroup(self)

        # Radio 1: Rule-Based
        self.radio_rule = QRadioButton()
        self.radio_rule.setChecked(True)
        self.btn_group.addButton(self.radio_rule)
        layout.addWidget(self.radio_rule)

        # Radio 2: Local SLM
        self.radio_slm = QRadioButton()
        self.btn_group.addButton(self.radio_slm)
        layout.addWidget(self.radio_slm)

        # Model Dropdown (visible when SLM active)
        self.combo_models = QComboBox()
        self.combo_models.setMinimumWidth(320)
        self.combo_models.setSizeAdjustPolicy(QComboBox.SizeAdjustPolicy.AdjustToContents)
        self.combo_models.setVisible(False)
        self.combo_models.currentIndexChanged.connect(self._on_model_changed)
        layout.addWidget(self.combo_models)

        self.radio_rule.toggled.connect(self._on_radio_toggled)
        layout.addStretch()

        self._retranslate_ui()

    def _discover_models(self) -> None:
        """Populates combo box with discovered local GGUF models."""
        self._discovered_models = SLMEngine.discover_models()
        self.combo_models.clear()
        if self._discovered_models:
            for m in self._discovered_models:
                name = os.path.basename(m)
                tier = SLMEngine.detect_model_tier(m).upper()
                self.combo_models.addItem(f"{name} [{tier}]", m)
        else:
            self.combo_models.addItem("No GGUF models found in models/", "")

    def _on_radio_toggled(self) -> None:
        is_slm = self.radio_slm.isChecked()
        self._enable_slm = is_slm
        self.combo_models.setVisible(is_slm)
        selected_model = self.combo_models.currentData() or ""
        self.mode_changed.emit(self._enable_slm, selected_model)

    def _on_model_changed(self) -> None:
        if self._enable_slm:
            selected_model = self.combo_models.currentData() or ""
            self.mode_changed.emit(True, selected_model)

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_mode_title.setText(loc.tr("mode_label"))
        self.radio_rule.setText(f"⚡ {loc.tr('mode_rule')}")
        self.radio_slm.setText(f"🧠 {loc.tr('mode_slm')}")

    @property
    def is_slm_enabled(self) -> bool:
        return self._enable_slm

    @property
    def selected_model_path(self) -> str:
        return self.combo_models.currentData() or ""

    def set_slm_enabled(self, enabled: bool) -> None:
        if enabled:
            self.radio_slm.setChecked(True)
        else:
            self.radio_rule.setChecked(True)
