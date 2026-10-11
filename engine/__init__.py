"""
engine/__init__.py
Public API exports for the HumanizerEngine desktop processing subsystem.
"""

from .config import EngineConfig
from .citation_masker import CitationMasker, EntityProtector
from .text_metrics import TextMetricsEngine, TextMetricsModel
from .quality_gate import QualityGate
from .docx_processor import DocxProcessor, EngineProgress, TransformationResult
from .naturalizer import HumanizerEngine
from .adapters import BaseLanguageAdapter, ArabicAdapter, EnglishAdapter, LanguageRouter
from .lexicons import StyleRegistry, StyleProfile
from .slm import SLMEngine, SLMConfig, BaseModelInference
from .discourse_tracker import DiscourseSessionTracker

__all__ = [
    "EngineConfig",
    "CitationMasker",
    "EntityProtector",
    "TextMetricsEngine",
    "TextMetricsModel",
    "QualityGate",
    "DocxProcessor",
    "EngineProgress",
    "TransformationResult",
    "HumanizerEngine",
    "BaseLanguageAdapter",
    "ArabicAdapter",
    "EnglishAdapter",
    "LanguageRouter",
    "StyleRegistry",
    "StyleProfile",
    "SLMEngine",
    "SLMConfig",
    "BaseModelInference",
    "DiscourseSessionTracker",
    "__version__",
]

__version__ = "0.4.3"
