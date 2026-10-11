"""
engine/adapters/base_adapter.py
Abstract base protocol for language-specific text naturalization adapters.
Enforces invariant contract across all language processing implementations.
"""

from abc import ABC, abstractmethod
from typing import Optional
from ..config import EngineConfig


class BaseLanguageAdapter(ABC):
    """
    Contract for bilingual language adapters (Arabic, English, Universal).
    Must remain pure Python with zero UI dependencies.
    """
    language_code: str = "universal"

    @abstractmethod
    def can_handle(self, text: str) -> bool:
        """Determines if this adapter is applicable for the given text."""
        pass

    @abstractmethod
    def naturalize(
        self,
        text: str,
        config: EngineConfig,
        profile: str = "universal",
        target_score: float = 0.15
    ) -> str:
        """Executes full linguistic transformation for this language."""
        pass

    @abstractmethod
    def clean_slop(self, text: str, config: EngineConfig) -> str:
        """Removes language-specific AI hallmarks and clichés."""
        pass

    @abstractmethod
    def sculpt_burstiness(self, text: str, config: EngineConfig) -> str:
        """Modulates sentence rhythm and length variance appropriate for this language."""
        pass
