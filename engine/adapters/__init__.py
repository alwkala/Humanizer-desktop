"""
engine/adapters/__init__.py
Public exports for bilingual language adapters and language routing.
"""

from .base_adapter import BaseLanguageAdapter
from .ar_adapter import ArabicAdapter
from .en_adapter import EnglishAdapter
from .router import LanguageRouter

__all__ = [
    "BaseLanguageAdapter",
    "ArabicAdapter",
    "EnglishAdapter",
    "LanguageRouter"
]
