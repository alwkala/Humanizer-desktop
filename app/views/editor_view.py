"""
app/views/editor_view.py
Primary interactive editor workspace view for Humanizer Desktop.
Combines preset selectors, drop zones, dual-diff editors, progress bars, and metrics.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QPushButton, QProgressBar, QLabel, QMessageBox, QFileDialog, QFrame
)
from PySide6.QtCore import Qt

from ..i18n import LocalizationManager
from ..widgets import (
    DropZoneWidget, MetricsGaugeWidget, DualDiffViewWidget,
    PresetSelectorWidget, EngineModeSelectorWidget
)
from ..workers import HumanizerWorker
from engine.config import EngineConfig


class EditorView(QWidget):
    """
    Main transformation workspace view coordinating user input,
    background worker execution, and real-time metrics updates.
    """

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._worker: Optional[HumanizerWorker] = None
        self._active_file_path: Optional[str] = None
        self._engine_config = EngineConfig.universal()

        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(20, 16, 20, 16)
        main_layout.setSpacing(14)

        # 1. Top Controls Card (Presets on Row 1, Processing Engine on Row 2)
        top_container = QFrame()
        top_container.setObjectName("controlsCard")
        top_container.setStyleSheet("""
            #controlsCard {
                background-color: #1e293b;
                border: 1px solid #334155;
                border-radius: 12px;
                padding: 10px 14px;
            }
        """)
        top_layout = QVBoxLayout(top_container)
        top_layout.setContentsMargins(12, 8, 12, 8)
        top_layout.setSpacing(10)

        # Row 1: Presets
        row_preset = QHBoxLayout()
        row_preset.setContentsMargins(0, 0, 0, 0)
        self.preset_selector = PresetSelectorWidget()
        self.preset_selector.preset_changed.connect(self._on_preset_changed)
        row_preset.addWidget(self.preset_selector)
        row_preset.addStretch()
        top_layout.addLayout(row_preset)

        # Subtle separator
        sep = QFrame()
        sep.setFrameShape(QFrame.Shape.HLine)
        sep.setStyleSheet("color: #334155; background-color: #334155; max-height: 1px;")
        top_layout.addWidget(sep)

        # Row 2: Engine Mode & Model Selection
        row_mode = QHBoxLayout()
        row_mode.setContentsMargins(0, 0, 0, 0)
        self.mode_selector = EngineModeSelectorWidget()
        self.mode_selector.mode_changed.connect(self._on_mode_changed)
        row_mode.addWidget(self.mode_selector)
        row_mode.addStretch()
        top_layout.addLayout(row_mode)

        main_layout.addWidget(top_container)

        # 2. Document Drop Zone
        self.drop_zone = DropZoneWidget()
        self.drop_zone.file_selected.connect(self._on_file_selected)
        self.drop_zone.file_cleared.connect(self._on_file_cleared)
        main_layout.addWidget(self.drop_zone)

        # 3. Middle Area: Dual Diff Editor (Left/Right) + Metrics Gauge (Side)
        editor_metrics_layout = QHBoxLayout()
        editor_metrics_layout.setSpacing(16)

        self.diff_view = DualDiffViewWidget()
        editor_metrics_layout.addWidget(self.diff_view, stretch=7)

        self.metrics_gauge = MetricsGaugeWidget()
        self.metrics_gauge.setMinimumWidth(320)
        self.metrics_gauge.setMaximumWidth(360)
        editor_metrics_layout.addWidget(self.metrics_gauge, stretch=3)

        main_layout.addLayout(editor_metrics_layout, stretch=1)

        # 4. Action & Progress Bar
        action_layout = QHBoxLayout()
        action_layout.setSpacing(12)

        self.btn_humanize = QPushButton()
        self.btn_humanize.setObjectName("primaryButton")
        self.btn_humanize.clicked.connect(self.start_transformation)
        action_layout.addWidget(self.btn_humanize)

        self.btn_cancel = QPushButton()
        self.btn_cancel.setObjectName("dangerButton")
        self.btn_cancel.setVisible(False)
        self.btn_cancel.clicked.connect(self.cancel_transformation)
        action_layout.addWidget(self.btn_cancel)

        # Progress bar and status indicator
        self.progress_bar = QProgressBar()
        self.progress_bar.setVisible(False)
        self.progress_bar.setRange(0, 100)
        action_layout.addWidget(self.progress_bar, stretch=1)

        self.lbl_status = QLabel()
        self.lbl_status.setStyleSheet("font-size: 12px; color: #94a3b8;")
        action_layout.addWidget(self.lbl_status)

        main_layout.addLayout(action_layout)

        self._retranslate_ui()

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        if self._active_file_path:
            self.btn_humanize.setText(f"🚀 {loc.tr('btn_humanize_file')}")
        else:
            self.btn_humanize.setText(f"🚀 {loc.tr('btn_humanize')}")
        self.btn_cancel.setText(loc.tr("btn_cancel"))
        self.lbl_status.setText(loc.tr("status_ready"))

    def _on_preset_changed(self, preset: str) -> None:
        self._engine_config.profile = preset

    def _on_mode_changed(self, enable_slm: bool, model_path: str) -> None:
        self._engine_config.enable_local_slm = enable_slm
        self._engine_config.slm_model_path = model_path if enable_slm else None

    def _on_file_selected(self, file_path: str) -> None:
        self._active_file_path = file_path
        loc = LocalizationManager.get_instance()
        self.btn_humanize.setText(f"🚀 {loc.tr('btn_humanize_file')}")
        if file_path.lower().endswith((".txt", ".md")):
            try:
                with open(file_path, "r", encoding="utf-8", errors="ignore") as f:
                    self.diff_view.set_input_text(f.read())
            except Exception:
                pass

    def _on_file_cleared(self) -> None:
        self._active_file_path = None
        loc = LocalizationManager.get_instance()
        self.btn_humanize.setText(f"🚀 {loc.tr('btn_humanize')}")

    def start_transformation(self) -> None:
        """Launches the transformation worker in background."""
        loc = LocalizationManager.get_instance()
        input_text = self.diff_view.get_input_text().strip()

        if not self._active_file_path and not input_text:
            QMessageBox.warning(
                self,
                loc.tr("app_title"),
                loc.tr("input_placeholder")
            )
            return

        # Prepare UI state
        self.btn_humanize.setEnabled(False)
        self.btn_cancel.setVisible(True)
        self.progress_bar.setVisible(True)
        self.progress_bar.setValue(5)
        self.lbl_status.setText(loc.tr("status_processing"))

        # Instantiate background worker
        self._worker = HumanizerWorker(
            text=input_text if not self._active_file_path else None,
            file_path=self._active_file_path,
            config=self._engine_config,
            profile=self.preset_selector.current_preset,
            parent=self
        )

        self._worker.progress_changed.connect(self._on_worker_progress)
        self._worker.text_processed.connect(self._on_text_processed)
        self._worker.docx_processed.connect(self._on_docx_processed)
        self._worker.error_occurred.connect(self._on_worker_error)
        self._worker.finished.connect(self._on_worker_finished)

        self._worker.start()

    def cancel_transformation(self) -> None:
        """Cancels running background worker."""
        if self._worker and self._worker.isRunning():
            self._worker.cancel()
            loc = LocalizationManager.get_instance()
            self.lbl_status.setText(loc.tr("status_cancelled"))

    def _on_worker_progress(self, percent: int, message: str) -> None:
        self.progress_bar.setValue(percent)
        self.lbl_status.setText(message)

    def _on_text_processed(self, transformed_text: str, metrics: object) -> None:
        self.diff_view.set_output_text(transformed_text)
        if hasattr(metrics, "ai_detector_score"):
            self.metrics_gauge.update_metrics(metrics)

    def _on_docx_processed(self, output_path: str, result: object) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_status.setText(f"{loc.tr('status_completed')} ({output_path})")
        QMessageBox.information(
            self,
            loc.tr("app_title"),
            f"{loc.tr('status_completed')}\n\nSaved to: {output_path}"
        )

    def _on_worker_error(self, err_msg: str) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_status.setText(f"{loc.tr('status_error')} {err_msg}")
        QMessageBox.critical(self, loc.tr("app_title"), err_msg)

    def _on_worker_finished(self) -> None:
        self.btn_humanize.setEnabled(True)
        self.btn_cancel.setVisible(False)
        self.progress_bar.setVisible(False)
        self._worker = None
