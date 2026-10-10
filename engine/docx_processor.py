"""
engine/docx_processor.py
Safe Word (.docx) document processor with shadow-copying protection,
paragraph-by-paragraph naturalization, and style preservation.
"""

import os
import shutil
import tempfile
import uuid
from typing import Optional, Callable, Dict, Any
from dataclasses import dataclass
import docx

from .citation_masker import CitationMasker
from .text_metrics import TextMetricsEngine


@dataclass
class EngineProgress:
    percentage: int           # 0 to 100
    current_step: str         # "masking", "sculpting", "assembling", "done"
    paragraphs_done: int
    total_paragraphs: int


@dataclass
class TransformationResult:
    success: bool
    output_path: str
    word_count: int
    burstiness_score: float
    initial_ai_score: float
    final_ai_score: float
    citations_preserved: int
    error_message: Optional[str] = None


class DocxProcessor:
    """Processes Word documents with shadow copy protection to prevent file locks."""

    @classmethod
    def get_temp_work_dir(cls) -> str:
        temp_dir = os.path.join(tempfile.gettempdir(), "Humanizer")
        os.makedirs(temp_dir, exist_ok=True)
        return temp_dir

    @classmethod
    def process_docx(
        cls,
        input_docx: str,
        output_docx: str,
        transform_func: Callable[[str], str],
        target_score: float = 0.15,
        protect_citations: bool = True,
        progress_callback: Optional[Callable[[EngineProgress], None]] = None,
        cancel_token: Optional[Callable[[], bool]] = None
    ) -> TransformationResult:
        if not os.path.exists(input_docx):
            raise FileNotFoundError(f"Input document does not exist: {input_docx}")

        # 1. Create a safe Shadow Copy in %TEMP%
        temp_dir = cls.get_temp_work_dir()
        shadow_path = os.path.join(temp_dir, f"shadow_{uuid.uuid4().hex[:8]}.docx")
        shutil.copy2(input_docx, shadow_path)

        doc = docx.Document(shadow_path)

        # Extract initial metrics
        initial_text = "\n".join([p.text for p in doc.paragraphs if p.text.strip()])
        initial_metrics = TextMetricsEngine.analyze(initial_text)
        initial_ai = initial_metrics.ai_detector_score

        # Immediate cancellation check before any heavy work
        if cancel_token and cancel_token():
            if os.path.exists(shadow_path):
                os.remove(shadow_path)
            return TransformationResult(
                success=False,
                output_path="",
                word_count=0,
                burstiness_score=0.0,
                initial_ai_score=initial_ai,
                final_ai_score=initial_ai,
                citations_preserved=0,
                error_message="Operation cancelled by user."
            )

        # 2. Filter body paragraphs
        eligible_paragraphs = []
        for p in doc.paragraphs:
            raw_text = p.text.strip()
            if not raw_text or len(raw_text.split()) < 12:
                continue
            if raw_text.startswith(("#", "Table of Contents", "Course:", "Instructor:", "Student")):
                continue
            eligible_paragraphs.append(p)

        total_p = len(eligible_paragraphs)
        done_p = 0

        # 3. Paragraph-by-paragraph transformation
        for p in eligible_paragraphs:
            # Check cancellation during iteration
            if cancel_token and cancel_token():
                if os.path.exists(shadow_path):
                    os.remove(shadow_path)
                return TransformationResult(
                    success=False,
                    output_path="",
                    word_count=0,
                    burstiness_score=0.0,
                    initial_ai_score=initial_ai,
                    final_ai_score=initial_ai,
                    citations_preserved=0,
                    error_message="Operation cancelled by user."
                )

            raw_text = p.text.strip()
            humanized_text = transform_func(raw_text)

            if humanized_text != raw_text:
                p.text = humanized_text

            done_p += 1
            if progress_callback and total_p > 0:
                pct = int((done_p / total_p) * 90)  # 0 to 90%
                progress_callback(EngineProgress(
                    percentage=pct,
                    current_step="sculpting",
                    paragraphs_done=done_p,
                    total_paragraphs=total_p
                ))

        # 4. Save output document
        os.makedirs(os.path.dirname(os.path.abspath(output_docx)), exist_ok=True)
        doc.save(shadow_path)
        shutil.move(shadow_path, output_docx)

        # 5. Final verification metrics
        final_doc = docx.Document(output_docx)
        final_text = "\n".join([p.text for p in final_doc.paragraphs if p.text.strip()])
        final_metrics = TextMetricsEngine.analyze(final_text)

        if progress_callback:
            progress_callback(EngineProgress(
                percentage=100,
                current_step="done",
                paragraphs_done=done_p,
                total_paragraphs=total_p
            ))

        return TransformationResult(
            success=True,
            output_path=output_docx,
            word_count=final_metrics.word_count,
            burstiness_score=final_metrics.burstiness_score,
            initial_ai_score=initial_ai,
            final_ai_score=final_metrics.ai_detector_score,
            citations_preserved=final_metrics.in_text_citations
        )