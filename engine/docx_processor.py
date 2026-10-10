"""
engine/docx_processor.py
Safe Word document parser and paragraph re-assembler.
Operates via shadow copy in %TEMP%\\Humanizer\\ to prevent file locks,
honors paragraph threshold settings, and supports clean cancellation.
"""

import os
import shutil
import tempfile
import uuid
from typing import Callable, Optional
from dataclasses import dataclass
import docx
from .config import EngineConfig


@dataclass
class EngineProgress:
    percentage: int = 0
    current_step: str = "ready"
    paragraphs_done: int = 0
    total_paragraphs: int = 0
    cancelled: bool = False


@dataclass
class TransformationResult:
    success: bool = False
    output_path: str = ""
    word_count: int = 0
    burstiness_score: float = 0.0
    initial_ai_score: float = 0.0
    final_ai_score: float = 0.0
    citations_preserved: int = 0
    error_message: Optional[str] = None


class DocxProcessor:
    """Safe Word document parser and generator with shadow copy handling."""

    @staticmethod
    def get_temp_work_dir() -> str:
        temp_dir = os.path.join(tempfile.gettempdir(), "Humanizer")
        os.makedirs(temp_dir, exist_ok=True)
        return temp_dir

    @classmethod
    def process_docx(
        cls,
        input_docx: str,
        output_docx: str,
        transform_func: Callable[[str], str],
        config: Optional[EngineConfig] = None,
        cancel_token: Optional[Callable[[], bool]] = None,
        progress_callback: Optional[Callable[[EngineProgress], None]] = None
    ) -> TransformationResult:
        cfg = config or EngineConfig.universal()

        if not os.path.isfile(input_docx):
            return TransformationResult(
                success=False,
                output_path=output_docx,
                error_message=f"Input file not found: {input_docx}"
            )

        temp_work_dir = cls.get_temp_work_dir()
        temp_shadow_in = os.path.join(temp_work_dir, f"shadow_in_{uuid.uuid4().hex}.docx")
        temp_shadow_out = os.path.join(temp_work_dir, f"shadow_out_{uuid.uuid4().hex}.docx")

        try:
            # 1. Create shadow copy to prevent file locking if Word is open
            shutil.copy2(input_docx, temp_shadow_in)

            # Check cancellation
            if cancel_token and cancel_token():
                return TransformationResult(
                    success=False,
                    output_path=output_docx,
                    error_message="Cancelled by user"
                )

            # 2. Open document from shadow copy
            doc = docx.Document(temp_shadow_in)

            # Collect non-empty paragraphs matching word threshold
            target_paras = []
            for p in doc.paragraphs:
                text = p.text.strip()
                if not text:
                    continue
                words = text.split()
                if len(words) >= cfg.min_paragraph_words:
                    target_paras.append(p)

            total_paras = len(target_paras)

            # 3. Process paragraph-by-paragraph
            for idx, p in enumerate(target_paras):
                if cancel_token and cancel_token():
                    return TransformationResult(
                        success=False,
                        output_path=output_docx,
                        error_message="Cancelled by user"
                    )

                original_text = p.text
                transformed_text = transform_func(original_text)
                p.text = transformed_text

                percent = int(((idx + 1) / total_paras) * 100) if total_paras > 0 else 100
                if progress_callback:
                    prog = EngineProgress(
                        percentage=percent,
                        current_step=f"Processing paragraph {idx + 1}/{total_paras}",
                        paragraphs_done=idx + 1,
                        total_paragraphs=total_paras
                    )
                    progress_callback(prog)

            # Check cancellation before saving
            if cancel_token and cancel_token():
                return TransformationResult(
                    success=False,
                    output_path=output_docx,
                    error_message="Cancelled by user"
                )

            # 4. Save to temporary output
            doc.save(temp_shadow_out)

            # 5. Move shadow output to final destination
            os.makedirs(os.path.dirname(os.path.abspath(output_docx)), exist_ok=True)
            shutil.move(temp_shadow_out, output_docx)

            if progress_callback:
                progress_callback(EngineProgress(
                    percentage=100,
                    current_step="Completed",
                    paragraphs_done=total_paras,
                    total_paragraphs=total_paras
                ))

            # Calculate word count of final document
            final_words = sum(len(p.text.split()) for p in doc.paragraphs)

            return TransformationResult(
                success=True,
                output_path=output_docx,
                word_count=final_words,
                citations_preserved=0
            )

        except Exception as e:
            return TransformationResult(
                success=False,
                output_path=output_docx,
                error_message=str(e)
            )

        finally:
            # Clean up shadow files
            for temp_f in [temp_shadow_in, temp_shadow_out]:
                if os.path.exists(temp_f):
                    try:
                        os.remove(temp_f)
                    except Exception:
                        pass
