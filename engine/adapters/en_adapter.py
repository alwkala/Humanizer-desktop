"""
engine/adapters/en_adapter.py
English Language Naturalization Adapter.
Handles English-specific slop purging, sentence cadence sculpting, and neural optimization.
"""

import re
from typing import Optional
from .base_adapter import BaseLanguageAdapter
from ..config import EngineConfig
from ..lexicons.slop_lexicon import SLOP_REPLACEMENTS
from ..lexicons.registry import StyleRegistry

try:
    import texthumanize
    HAS_TEXTHUMANIZE = True
except (ImportError, Exception):
    HAS_TEXTHUMANIZE = False


class EnglishAdapter(BaseLanguageAdapter):
    """Specialized adapter for English text processing."""
    language_code: str = "en"

    def can_handle(self, text: str) -> bool:
        """Returns True if the text contains Latin/English characters."""
        if not text:
            return False
        latin_chars = len(re.findall(r"[A-Za-z]", text))
        return latin_chars > 0

    def clean_slop(self, text: str, config: EngineConfig) -> str:
        """Replaces English AI hallmarks with natural alternatives."""
        if not text or not config.enable_ai_slop_cleansing:
            return text

        result = text
        # Apply standard English slop patterns
        for pattern, replacement in SLOP_REPLACEMENTS:
            if re.search(r"[A-Za-z]", pattern):
                result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)

        return result

    def sculpt_burstiness(self, text: str, config: EngineConfig) -> str:
        """Modulates English sentence cadence by splitting rambling compound clauses."""
        if not text or not config.enable_burstiness_sculpting:
            return text

        sentences = re.split(r"(?<=[.!?])\s+", text)
        if len(sentences) < 2:
            return text

        result = []
        for s in sentences:
            words = s.split()
            if len(words) >= 20 and ", " in s:
                parts = s.split(", ", 1)
                result.append(parts[0] + ".")
                result.append(parts[1].capitalize())
            else:
                result.append(s)

        return " ".join(result)

    def naturalize(
        self,
        text: str,
        config: EngineConfig,
        profile: str = "universal",
        target_score: float = 0.15
    ) -> str:
        """Executes full English transformation pipeline."""
        if not text:
            return text

        transformed = text

        # 1. Slop Cleansing
        if config.enable_ai_slop_cleansing:
            transformed = self.clean_slop(transformed, config)

        # 2. Burstiness Sculpting
        if config.enable_burstiness_sculpting:
            transformed = self.sculpt_burstiness(transformed, config)

        # 3. Neural Adversarial Optimization (texthumanize)
        # texthumanize is unaware of internal mask tokens (__..._TOKEN_...__) and can mangle them.
        # Only run adversarial optimization if no mask tokens are present.
        if config.enable_neural_optimization and HAS_TEXTHUMANIZE:
            has_tokens = bool(re.search(r"__[A-Z]+_TOKEN_\d+__", transformed))
            if not has_tokens:
                try:
                    h_res = texthumanize.humanize(
                        transformed,
                        auto_evade=True,
                        phantom=True,
                        target_ai_score=target_score,
                        intensity=75
                    )
                    if hasattr(h_res, "text") and h_res.text:
                        transformed = h_res.text
                except Exception:
                    pass

        return transformed
