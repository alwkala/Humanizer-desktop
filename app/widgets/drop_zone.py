"""
app/widgets/drop_zone.py
Interactive drag & drop target widget supporting Microsoft Word (.docx),
plain text (.txt), and Markdown (.md) documents.
"""

import os
from typing import Optional
from PySide6.QtWidgets import QWidget, QVBoxLayout, QLabel, QPushButton, QHBoxLayout
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QDragEnterEvent, QDropEvent

from ..i18n import LocalizationManager


class DropZoneWidget(QWidget):
    """
    Drag and drop target area for document files.
    Emits file_selected signal when a valid document is dropped or chosen.
    """

    file_selected = Signal(str)
    file_cleared = Signal()

    SUPPORTED_EXTENSIONS = [".docx", ".txt", ".md"]

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setAcceptDrops(True)
        self.setObjectName("dropZoneCard")
        self._current_file: Optional[str] = None

        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setContentsMargins(16, 20, 16, 20)
        layout.setSpacing(8)

        # Title / Instruction
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 15px; font-weight: 700; color: #38bdf8;")
        self.lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_title)

        # Subtitle
        self.lbl_subtitle = QLabel()
        self.lbl_subtitle.setStyleSheet("font-size: 12px; color: #94a3b8;")
        self.lbl_subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.lbl_subtitle)

        # File Status Card (hidden initially)
        self.file_card = QWidget()
        file_card_layout = QHBoxLayout(self.file_card)
        file_card_layout.setContentsMargins(12, 6, 12, 6)

        self.lbl_file_info = QLabel()
        self.lbl_file_info.setStyleSheet("font-weight: 600; color: #10b981;")
        file_card_layout.addWidget(self.lbl_file_info)

        file_card_layout.addStretch()

        self.btn_clear_file = QPushButton("✕")
        self.btn_clear_file.setFixedSize(24, 24)
        self.btn_clear_file.setStyleSheet("padding: 0; border-radius: 12px;")
        self.btn_clear_file.clicked.connect(self.clear_file)
        file_card_layout.addWidget(self.btn_clear_file)

        self.file_card.setVisible(False)
        layout.addWidget(self.file_card)

        self._retranslate_ui()

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_title.setText(loc.tr("drop_title"))
        self.lbl_subtitle.setText(loc.tr("drop_subtitle"))
        if self._current_file:
            self._update_file_label()

    def _update_file_label(self) -> None:
        if not self._current_file:
            return
        loc = LocalizationManager.get_instance()
        name = os.path.basename(self._current_file)
        size_kb = os.path.getsize(self._current_file) / 1024
        prefix = loc.tr("drop_file_loaded")
        self.lbl_file_info.setText(f"📄 {prefix} {name} ({size_kb:.1f} KB)")

    def dragEnterEvent(self, event: QDragEnterEvent) -> None:
        if event.mimeData().hasUrls():
            urls = event.mimeData().urls()
            if any(any(url.toLocalFile().lower().endswith(ext) for ext in self.SUPPORTED_EXTENSIONS) for url in urls):
                event.acceptProposedAction()
                self.setStyleSheet("#dropZoneCard { background-color: rgba(14, 165, 233, 0.15); border-color: #38bdf8; }")
                return
        event.ignore()

    def dragLeaveEvent(self, event) -> None:
        self.setStyleSheet("")
        event.accept()

    def dropEvent(self, event: QDropEvent) -> None:
        self.setStyleSheet("")
        for url in event.mimeData().urls():
            file_path = url.toLocalFile()
            if any(file_path.lower().endswith(ext) for ext in self.SUPPORTED_EXTENSIONS):
                self.set_file(file_path)
                event.acceptProposedAction()
                return
        event.ignore()

    def set_file(self, file_path: str) -> None:
        """Sets the active file and updates card view."""
        self._current_file = file_path
        self._update_file_label()
        self.file_card.setVisible(True)
        self.lbl_subtitle.setVisible(False)
        self.file_selected.emit(file_path)

    def clear_file(self) -> None:
        """Clears file selection."""
        self._current_file = None
        self.file_card.setVisible(False)
        self.lbl_subtitle.setVisible(True)
        self.file_cleared.emit()

    @property
    def current_file(self) -> Optional[str]:
        return self._current_file
