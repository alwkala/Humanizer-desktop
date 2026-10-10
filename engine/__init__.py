"""
Humanizer Engine Package
Enterprise AI Evasion, Perplexity Sculpting, and Citation Protection Core.
"""

from .citation_masker import CitationMasker
from .text_metrics import TextMetricsEngine, TextMetricsModel
from .quality_gate import QualityGate
from .docx_processor import DocxProcessor, TransformationResult, EngineProgress
from .naturalizer import HumanizerEngine

__all__ = [
    "CitationMasker",
    "TextMetricsEngine",
    "TextMetricsModel",
    "QualityGate",
    "DocxProcessor",
    "TransformationResult",
    "EngineProgress",
    "HumanizerEngine",
]