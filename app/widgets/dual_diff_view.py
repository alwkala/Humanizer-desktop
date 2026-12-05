"""
app/widgets/dual_diff_view.py
Dual-pane synchronized comparison editor widget for Humanizer Desktop.
Displays input source text side-by-side with the naturalized output.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QHBoxLayout, QVBoxLayout, QLabel, QPlainTextEdit, QPushButton, QFrame, QApplication
)
from PySide6.QtCore import Signal, Qt
from PySide6.QtGui import QTextCursor

from ..i18n import LocalizationManager
from ..styles.typography import get_editor_font


class DualDiffViewWidget(QWidget):
    """
    Split comparison editor displaying original vs transformed text.
    Provides word count tracking and copy-to-clipboard functionality.
    """

    text_changed = Signal(str)

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self._input_words_count = 0
        self._output_words_count = 0
        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(16)

        # 1. Left / Source Pane
        self.pane_input = self._create_editor_pane(is_input=True)
        main_layout.addWidget(self.pane_input, stretch=1)

        # 2. Right / Output Pane
        self.pane_output = self._create_editor_pane(is_input=False)
        main_layout.addWidget(self.pane_output, stretch=1)

        self._retranslate_ui()

    def _create_editor_pane(self, is_input: bool) -> QWidget:
        container = QFrame()
        container.setObjectName("editorPaneCard")
        layout = QVBoxLayout(container)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(8)

        # Header Bar
        header = QHBoxLayout()
        header.setContentsMargins(4, 0, 4, 0)

        lbl_title = QLabel()
        lbl_title.setStyleSheet("font-size: 13px; font-weight: 700; color: #38bdf8;")
        header.addWidget(lbl_title)

        header.addStretch()

        lbl_words = QLabel("0")
        lbl_words.setStyleSheet("font-size: 11px; color: #94a3b8;")
        header.addWidget(lbl_words)

        if is_input:
            btn_clear = QPushButton("🗑")
            btn_clear.setToolTip("Clear text")
            btn_clear.setFixedSize(28, 28)
            btn_clear.clicked.connect(self.clear_input)
            header.addWidget(btn_clear)
            self.btn_clear = btn_clear
        else:
            btn_copy = QPushButton("📋")
            btn_copy.setToolTip("Copy to clipboard")
            btn_copy.setFixedSize(28, 28)
            btn_copy.clicked.connect(self.copy_output)
            header.addWidget(btn_copy)
            self.btn_copy = btn_copy

        layout.addLayout(header)

        # Text Editor
        editor = QPlainTextEdit()
        editor.setFont(get_editor_font(size=11, is_arabic=True))

        if is_input:
            self.lbl_input_title = lbl_title
            self.lbl_input_words = lbl_words
            self.input_editor = editor
            editor.textChanged.connect(self._on_input_changed)
        else:
            self.lbl_output_title = lbl_title
            self.lbl_output_words = lbl_words
            self.output_editor = editor
            editor.setReadOnly(True)

        layout.addWidget(editor, stretch=1)
        return container

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        is_ar = loc.is_arabic

        self.lbl_input_title.setText(loc.tr("input_header"))
        self.input_editor.setPlaceholderText(loc.tr("input_placeholder"))
        self.lbl_input_words.setText(f"{self._input_words_count} {loc.tr('word_suffix')}")

        self.lbl_output_title.setText(loc.tr("output_header"))
        self.output_editor.setPlaceholderText(loc.tr("output_placeholder"))
        self.lbl_output_words.setText(f"{self._output_words_count} {loc.tr('word_suffix')}")

        direction = Qt.LayoutDirection.RightToLeft if is_ar else Qt.LayoutDirection.LeftToRight
        self.input_editor.setLayoutDirection(direction)
        self.output_editor.setLayoutDirection(direction)

    def _on_input_changed(self) -> None:
        loc = LocalizationManager.get_instance()
        text = self.input_editor.toPlainText()
        self._input_words_count = len(text.split()) if text.strip() else 0
        self.lbl_input_words.setText(f"{self._input_words_count} {loc.tr('word_suffix')}")
        self.text_changed.emit(text)

    def set_input_text(self, text: str) -> None:
        loc = LocalizationManager.get_instance()
        self.input_editor.setPlainText(text)
        self._input_words_count = len(text.split()) if text.strip() else 0
        self.lbl_input_words.setText(f"{self._input_words_count} {loc.tr('word_suffix')}")

    def set_output_text(self, text: str) -> None:
        loc = LocalizationManager.get_instance()
        self.output_editor.setPlainText(text)
        self._output_words_count = len(text.split()) if text.strip() else 0
        self.lbl_output_words.setText(f"{self._output_words_count} {loc.tr('word_suffix')}")

    def get_input_text(self) -> str:
        return self.input_editor.toPlainText()

    def get_output_text(self) -> str:
        return self.output_editor.toPlainText()

    def clear_input(self) -> None:
        self.input_editor.clear()
        self._input_words_count = 0
        loc = LocalizationManager.get_instance()
        self.lbl_input_words.setText(f"0 {loc.tr('word_suffix')}")

    def clear_all(self) -> None:
        self.clear_input()
        self.output_editor.clear()
        self._output_words_count = 0
        loc = LocalizationManager.get_instance()
        self.lbl_output_words.setText(f"0 {loc.tr('word_suffix')}")

    def copy_output(self) -> None:
        out_text = self.output_editor.toPlainText()
        if out_text:
            QApplication.clipboard().setText(out_text)
            loc = LocalizationManager.get_instance()
            self.btn_copy.setToolTip(loc.tr("btn_copied"))
