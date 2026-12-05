"""
app/views/settings_view.py
Configuration and preferences view for Humanizer Desktop.
Provides granular toggles for all NLP layers and local edge SLM parameters.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, QPushButton,
    QComboBox, QDoubleSpinBox, QSpinBox, QCheckBox, QGroupBox, QFileDialog, QMessageBox, QScrollArea
)
from PySide6.QtCore import Qt

from ..i18n import LocalizationManager
from engine.config import EngineConfig
from engine.slm import SLMConfig, SLMEngine


class SettingsView(QWidget):
    """
    Settings screen exposing SLM hyperparameters and granular transformation toggles.
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        outer_layout = QVBoxLayout(self)
        outer_layout.setContentsMargins(0, 0, 0, 0)

        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setFrameShape(QScrollArea.Shape.NoFrame)

        container = QWidget()
        layout = QVBoxLayout(container)
        layout.setContentsMargins(24, 20, 24, 20)
        layout.setSpacing(20)

        # 1. SLM Configuration Group
        self.grp_slm = QGroupBox()
        slm_layout = QVBoxLayout(self.grp_slm)
        slm_layout.setSpacing(12)

        # Model Path
        path_layout = QHBoxLayout()
        self.lbl_path = QLabel()
        path_layout.addWidget(self.lbl_path)

        self.txt_model_path = QLineEdit()
        self.txt_model_path.setPlaceholderText("Select a .gguf model file...")
        path_layout.addWidget(self.txt_model_path, stretch=1)

        self.btn_browse = QPushButton()
        self.btn_browse.clicked.connect(self._browse_model)
        path_layout.addWidget(self.btn_browse)
        slm_layout.addLayout(path_layout)

        # Tier & Sampling Settings
        params_layout = QHBoxLayout()
        params_layout.setSpacing(20)

        # Tier Combo
        self.lbl_tier = QLabel()
        params_layout.addWidget(self.lbl_tier)
        self.combo_tier = QComboBox()
        self.combo_tier.addItem("auto", "auto")
        self.combo_tier.addItem("standard", "standard")
        self.combo_tier.addItem("pro", "pro")
        params_layout.addWidget(self.combo_tier)

        # Temperature
        self.lbl_temp = QLabel()
        params_layout.addWidget(self.lbl_temp)
        self.spin_temp = QDoubleSpinBox()
        self.spin_temp.setRange(0.1, 1.2)
        self.spin_temp.setSingleStep(0.05)
        self.spin_temp.setValue(0.45)
        params_layout.addWidget(self.spin_temp)

        # CPU Threads
        self.lbl_threads = QLabel()
        params_layout.addWidget(self.lbl_threads)
        self.spin_threads = QSpinBox()
        self.spin_threads.setRange(1, 32)
        self.spin_threads.setValue(4)
        params_layout.addWidget(self.spin_threads)

        params_layout.addStretch()
        slm_layout.addLayout(params_layout)

        layout.addWidget(self.grp_slm)

        # 2. Granular Layer Toggles Group
        self.grp_layers = QGroupBox()
        layers_layout = QVBoxLayout(self.grp_layers)
        layers_layout.setSpacing(12)

        self.chk_citations = QCheckBox()
        self.chk_citations.setChecked(True)
        layers_layout.addWidget(self.chk_citations)

        self.chk_legal = QCheckBox()
        self.chk_legal.setChecked(True)
        layers_layout.addWidget(self.chk_legal)

        self.chk_code = QCheckBox()
        self.chk_code.setChecked(True)
        layers_layout.addWidget(self.chk_code)

        self.chk_urls = QCheckBox()
        self.chk_urls.setChecked(True)
        layers_layout.addWidget(self.chk_urls)

        self.chk_dialogue = QCheckBox()
        self.chk_dialogue.setChecked(True)
        layers_layout.addWidget(self.chk_dialogue)

        self.chk_slop = QCheckBox()
        self.chk_slop.setChecked(True)
        layers_layout.addWidget(self.chk_slop)

        self.chk_burstiness = QCheckBox()
        self.chk_burstiness.setChecked(True)
        layers_layout.addWidget(self.chk_burstiness)

        layout.addWidget(self.grp_layers)

        # 3. Save Button
        self.btn_save = QPushButton()
        self.btn_save.setObjectName("primaryButton")
        self.btn_save.clicked.connect(self._save_settings)
        layout.addWidget(self.btn_save, alignment=Qt.AlignmentFlag.AlignRight)

        layout.addStretch()
        scroll.setWidget(container)
        outer_layout.addWidget(scroll)

        self._retranslate_ui()

    def _browse_model(self) -> None:
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Select GGUF Model",
            "models",
            "GGUF Models (*.gguf);;All Files (*.*)"
        )
        if file_path:
            self.txt_model_path.setText(file_path)

    def _save_settings(self) -> None:
        loc = LocalizationManager.get_instance()
        QMessageBox.information(
            self,
            loc.tr("settings_title"),
            loc.tr("settings_saved")
        )

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.grp_slm.setTitle(loc.tr("settings_slm_title"))
        self.lbl_path.setText(loc.tr("settings_model_path"))
        self.btn_browse.setText(loc.tr("settings_browse"))
        self.lbl_tier.setText(loc.tr("settings_tier"))
        self.lbl_temp.setText(loc.tr("settings_temp"))
        self.lbl_threads.setText(loc.tr("settings_threads"))

        self.grp_layers.setTitle(loc.tr("layers_title"))
        self.chk_citations.setText(loc.tr("layer_citations"))
        self.chk_legal.setText(loc.tr("layer_legal"))
        self.chk_code.setText(loc.tr("layer_code"))
        self.chk_urls.setText(loc.tr("layer_urls"))
        self.chk_dialogue.setText(loc.tr("layer_dialogue"))
        self.chk_slop.setText(loc.tr("layer_slop"))
        self.chk_burstiness.setText(loc.tr("layer_burstiness"))

        self.btn_save.setText(f"💾 {loc.tr('btn_save_settings')}")
