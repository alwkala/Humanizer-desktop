"""
engine/slm/__init__.py
Public exports for the Local Edge SLM subsystem.
"""

from .config import SLMConfig
from .base import BaseModelInference
from .prompts import build_rewrite_prompt
from .engine import SLMEngine

__all__ = [
    "SLMConfig",
    "BaseModelInference",
    "build_rewrite_prompt",
    "SLMEngine"
]
