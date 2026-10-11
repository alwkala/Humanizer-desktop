"""
engine/slm/base.py
Abstract contract for Edge SLM neural inference backends.
Enforces pure Python isolation with zero UI/Qt dependencies.
"""

from abc import ABC, abstractmethod
from typing import Optional, Dict, Any
from .config import SLMConfig


class BaseModelInference(ABC):
    """Protocol for local Small Language Model inference backends."""

    @abstractmethod
    def is_available(self) -> bool:
        """Returns True if the backend runtime and model file are ready for inference."""
        pass

    @abstractmethod
    def load_model(self, config: SLMConfig) -> bool:
        """Loads the quantized GGUF weights into memory."""
        pass

    @abstractmethod
    def rewrite(
        self,
        text: str,
        segment: str = "universal",
        language: str = "ar",
        config: Optional[SLMConfig] = None
    ) -> str:
        """Executes constrained neural rewriting respecting editorial segment and entity masks."""
        pass

    @abstractmethod
    def get_model_info(self) -> Dict[str, Any]:
        """Returns metadata regarding active model tier, parameter count, and memory."""
        pass

    @abstractmethod
    def unload(self) -> None:
        """Releases memory and unloads model weights."""
        pass
