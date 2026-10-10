"""
engine/naturalizer.py
HumanizerEngine: Enterprise adversarial naturalization, perplexity sculpting,
and AI-detection evasion engine with 100% academic citation protection.
"""

import os
import logging
from typing import Optional, Dict, Any, Callable
from .citation_masker import CitationMasker
from .docx_processor import DocxProcessor, TransformationResult, EngineProgress
from .text_metrics import TextMetricsEngine, TextMetricsModel

logger = logging.getLogger(__name__)


class HumanizerEngine:
    """
    Enterprise humanization engine that breaks AI syntactic patterns, elevates burstiness,
    and applies PHANTOM™ adversarial optimization to bypass neural detectors (GPTZero, Turnitin)
    while strictly protecting all academic and legal citations.
    """

    @classmethod
    def humanize_text(
        cls,
        text: str,
        target_score: float = 0.15,
        protect_citations: bool = True,
        profile: str = "academic",
        max_attempts: int = 5
    ) -> str:
        """Adversarially humanizes text until neural AI score drops below target_score."""
        if not text or not text.strip():
            return text

        mask_map: Dict[str, str] = {}
        target_text = text

        # 1. Protect citations and legal statutes
        if protect_citations:
            target_text, mask_map = CitationMasker.mask(target_text)

        # 2. Multi-pass humanization
        try:
            import texthumanize
            res = texthumanize.humanize_until_human(
                target_text,
                target_score=target_score,
                profile=profile,
                max_attempts=max_attempts,
                strategy="adaptive"
            )
            humanized_text = res.text if hasattr(res, "text") else str(res)
        except Exception as e:
            logger.warning(f"Humanization fallback: {e}")
            humanized_text = target_text

        # 3. Restore protected tokens
        if protect_citations and mask_map:
            humanized_text = CitationMasker.unmask(humanized_text, mask_map)

        return humanized_text

    @classmethod
    def sculpt_student_prose(
        cls,
        text: str,
        intensity: float = 0.65,
        protect_citations: bool = True
    ) -> str:
        """Sculpts text to break AI syntactic patterns and boost perplexity variance."""
        if not text or not text.strip():
            return text

        mask_map: Dict[str, str] = {}
        target_text = text

        if protect_citations:
            target_text, mask_map = CitationMasker.mask(target_text)

        try:
            import texthumanize
            sculpted = texthumanize.sculpt_perplexity(target_text, intensity=intensity)
            step_text = sculpted.text if hasattr(sculpted, "text") else str(sculpted)

            res = texthumanize.humanize_until_human(
                step_text,
                target_score=0.18,
                profile="academic",
                max_attempts=4
            )
            naturalized_text = res.text if hasattr(res, "text") else str(res)
        except Exception as e:
            logger.warning(f"Sculpting fallback: {e}")
            naturalized_text = target_text

        if protect_citations and mask_map:
            naturalized_text = CitationMasker.unmask(naturalized_text, mask_map)

        return naturalized_text

    @classmethod
    def humanize_docx(
        cls,
        input_docx: str,
        output_docx: Optional[str] = None,
        target_score: float = 0.15,
        profile: str = "academic",
        protect_citations: bool = True,
        progress_callback: Optional[Callable[[EngineProgress], None]] = None,
        cancel_token: Optional[Callable[[], bool]] = None
    ) -> TransformationResult:
        """Processes an entire Word (.docx) document with shadow copying and progress reporting."""
        dest_path = output_docx or input_docx

        def _transform_paragraph(p_text: str) -> str:
            return cls.humanize_text(
                p_text,
                target_score=target_score,
                protect_citations=protect_citations,
                profile=profile
            )

        return DocxProcessor.process_docx(
            input_docx=input_docx,
            output_docx=dest_path,
            transform_func=_transform_paragraph,
            target_score=target_score,
            protect_citations=protect_citations,
            progress_callback=progress_callback,
            cancel_token=cancel_token
        )

    @classmethod
    def detect_ai(cls, text: str) -> Dict[str, Any]:
        """Runs neural AI detection on text."""
        try:
            import texthumanize
            return texthumanize.detect_ai(text)
        except Exception as e:
            return {"score": 0.0, "verdict": "unknown", "error": str(e)}

    @classmethod
    def analyze_metrics(cls, text: str, target_level: str = "AVERAGE") -> TextMetricsModel:
        """Calculates comprehensive text metrics and burstiness scores."""
        return TextMetricsEngine.analyze(text, target_level=target_level)