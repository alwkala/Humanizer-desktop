"""
app/workers/humanizer_worker.py
Non-blocking background processing worker (QThread) for Humanizer Desktop.
Ensures the UI thread remains 100% fluid and responsive during heavy NLP and SLM passes.
Adheres strictly to the Pure Engine Isolation Invariant.
"""

import os
import time
from typing import Optional, Dict, Any
from PySide6.QtCore import QThread, Signal

from engine.config import EngineConfig
from engine.naturalizer import HumanizerEngine
from engine.docx_processor import DocxProcessor, EngineProgress, TransformationResult
from engine.text_metrics import TextMetricsModel


class HumanizerWorker(QThread):
    """
    Dedicated QThread worker orchestrating text naturalization, Word document batching,
    and SLM neural generation without blocking the main event loop.
    """

    # Signals
    started = Signal()
    progress_changed = Signal(int, str)                # (percentage 0-100, step description)
    text_processed = Signal(str, object)               # (transformed_text, metrics_model)
    docx_processed = Signal(str, object)               # (output_docx_path, transformation_result)
    error_occurred = Signal(str)                       # (error message)
    finished = Signal()

    def __init__(
        self,
        text: Optional[str] = None,
        file_path: Optional[str] = None,
        output_path: Optional[str] = None,
        config: Optional[EngineConfig] = None,
        profile: str = "universal",
        parent: Optional[Any] = None
    ):
        super().__init__(parent)
        self.text = text
        self.file_path = file_path
        self.output_path = output_path
        self.config = config or EngineConfig.universal()
        self.profile = profile
        self._is_cancelled = False

    def cancel(self) -> None:
        """Requests cooperative cancellation of the running job."""
        self._is_cancelled = True

    def is_cancelled(self) -> bool:
        """Cancellation token callback passed to engine."""
        return self._is_cancelled

    def run(self) -> None:
        """Executes the requested transformation in this dedicated thread."""
        self.started.emit()
        self.progress_changed.emit(5, "Initializing transformation pipeline...")

        try:
            # Mode A: Document File (.docx) Transformation
            if self.file_path and self.file_path.lower().endswith(".docx"):
                self._process_docx()

            # Mode B: Plain Text / In-Memory Transformation
            elif self.text is not None:
                self._process_text()

            # Mode C: Plain Text File (.txt, .md) Transformation
            elif self.file_path:
                self._process_text_file()

            else:
                self.error_occurred.emit("No input text or document was provided.")

        except Exception as ex:
            self.error_occurred.emit(str(ex))
        finally:
            self.finished.emit()

    def _process_text(self) -> None:
        """Processes raw text string."""
        if not self.text or not self.text.strip():
            self.error_occurred.emit("Input text is empty.")
            return

        self.progress_changed.emit(25, "Analyzing structure and applying protection masks...")

        if self.is_cancelled():
            return

        self.progress_changed.emit(50, "Synthesizing natural rhythm and elevating burstiness...")

        transformed_text, metrics = HumanizerEngine.humanize_text_with_metrics(
            text=self.text,
            profile=self.profile,
            config=self.config,
            cancel_token=self.is_cancelled
        )

        if self.is_cancelled():
            return

        self.progress_changed.emit(100, "Transformation complete!")
        self.text_processed.emit(transformed_text, metrics)

    def _process_text_file(self) -> None:
        """Processes a .txt or .md file."""
        if not os.path.exists(self.file_path):
            self.error_occurred.emit(f"File not found: {self.file_path}")
            return

        with open(self.file_path, "r", encoding="utf-8", errors="ignore") as f:
            content = f.read()

        self.text = content
        self._process_text()

    def _process_docx(self) -> None:
        """Processes a Word (.docx) document with shadow copying and paragraph reporting."""
        if not os.path.exists(self.file_path):
            self.error_occurred.emit(f"Word document not found: {self.file_path}")
            return

        # Determine target output path if not specified
        out_path = self.output_path
        if not out_path:
            base, ext = os.path.splitext(self.file_path)
            out_path = f"{base}_naturalized{ext}"

        def on_docx_progress(prog: EngineProgress):
            if self.is_cancelled():
                return
            pct = max(5, min(95, prog.percentage))
            self.progress_changed.emit(pct, f"Paragraph {prog.paragraphs_done}/{prog.total_paragraphs}: {prog.current_step}")

        result: TransformationResult = HumanizerEngine.humanize_docx(
            input_docx=self.file_path,
            output_docx=out_path,
            profile=self.profile,
            config=self.config,
            progress_callback=on_docx_progress,
            cancel_token=self.is_cancelled
        )

        if self.is_cancelled():
            return

        if not result.success:
            self.error_occurred.emit(result.error_message or "Document transformation failed.")
        else:
            self.progress_changed.emit(100, "Document transformation complete!")
            self.docx_processed.emit(out_path, result)
