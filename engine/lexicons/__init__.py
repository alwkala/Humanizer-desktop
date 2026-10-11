"""
engine/lexicons/__init__.py
Public exports for slop patterns, lexicons, and the extensible StyleRegistry.
"""

from .slop_lexicon import AI_HALLMARK_PATTERNS, SLOP_REPLACEMENTS
from .arabic_synonyms import PROFILE_VOCABULARY_MAP, ARABIC_REPETITIVE_CONNECTORS
from .registry import StyleRegistry, StyleProfile

__all__ = [
    "AI_HALLMARK_PATTERNS",
    "SLOP_REPLACEMENTS",
    "PROFILE_VOCABULARY_MAP",
    "ARABIC_REPETITIVE_CONNECTORS",
    "StyleRegistry",
    "StyleProfile"
]
