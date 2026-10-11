"""
engine/adapters/ar_adapter.py
Arabic Language Naturalization Adapter.
Handles Arabic-specific slop purging, conjunction rebalancing,
segment-aware vocabulary enrichment, and rhythm/burstiness sculpting.
"""

import re
from typing import Optional, List
from .base_adapter import BaseLanguageAdapter
from ..config import EngineConfig
from ..lexicons.slop_lexicon import SLOP_REPLACEMENTS
from ..lexicons.arabic_synonyms import (
    ARABIC_REPETITIVE_CONNECTORS,
    PROFILE_VOCABULARY_MAP,
    ARABIC_SYNTACTIC_RESTRUCTURING,
)
from ..lexicons.registry import StyleRegistry


class ArabicAdapter(BaseLanguageAdapter):
    """Specialized adapter for Arabic linguistic naturalization."""
    language_code: str = "ar"

    def can_handle(self, text: str) -> bool:
        """Returns True if the text contains Arabic Unicode characters."""
        if not text:
            return False
        arabic_chars = len(re.findall(r"[\u0600-\u06FF]", text))
        return arabic_chars > 0

    def clean_slop(self, text: str, config: EngineConfig) -> str:
        """Replaces Arabic AI hallmarks and clichéd phrases with authentic prose."""
        if not text or not config.enable_ai_slop_cleansing:
            return text

        result = text
        for pattern, replacement in SLOP_REPLACEMENTS:
            if re.search(r"[\u0600-\u06FF]", pattern):
                result = re.sub(pattern, replacement, result)

        return result

    def rebalance_connectors(self, text: str) -> str:
        """
        Rebalances repetitive AI discourse connectors (e.g., 'بالإضافة إلى ذلك')
        by alternating with authentic, diverse Arabic transitional expressions.
        """
        if not text:
            return text

        result = text
        for pattern_str, alternatives in ARABIC_REPETITIVE_CONNECTORS:
            matches = list(re.finditer(pattern_str, result))
            if len(matches) <= 1:
                # If only one occurrence, keep or make concise
                continue

            # If repeated multiple times, rotate through alternatives
            alt_idx = 0
            offset = 0
            for m in matches:
                start, end = m.start() + offset, m.end() + offset
                replacement = alternatives[alt_idx % len(alternatives)]
                alt_idx += 1
                result = result[:start] + replacement + result[end:]
                offset += len(replacement) - (m.end() - m.start())

        return result

    def apply_profile_vocabulary(self, text: str, profile_id: str) -> str:
        """Applies domain-calibrated lexical alternatives (Academic, Business, Marketing)."""
        if not text:
            return text

        style_profile = StyleRegistry.get_profile(profile_id)
        vocab_map = style_profile.vocabulary_map if style_profile else PROFILE_VOCABULARY_MAP.get(profile_id.lower(), [])

        result = text
        for pattern, replacement in vocab_map:
            result = re.sub(pattern, replacement, result)

        return result

    def sculpt_burstiness(self, text: str, config: EngineConfig) -> str:
        """
        Modulates Arabic sentence rhythm and length distribution.
        Breaks excessively long clauses connected by commas or conjunctions
        to introduce natural cadence variation and elevate burstiness.
        """
        if not text or not config.enable_burstiness_sculpting:
            return text

        sentences = re.split(r"(?<=[.!?؟])\s+", text)
        if len(sentences) < 2 and len(text.split()) < 20:
            return text

        result: List[str] = []
        for s in sentences:
            words = s.split()
            # If sentence is long (>= 18 words) and has an Arabic comma or connective pause
            if len(words) >= 18 and "، " in s:
                parts = s.split("، ", 1)
                first_part = parts[0].strip()
                second_part = parts[1].strip()

                # Add a full stop to first clause if it forms a coherent thought
                if len(first_part.split()) >= 7 and len(second_part.split()) >= 7:
                    result.append(first_part + ".")
                    result.append(second_part)
                else:
                    result.append(s)
            elif len(words) >= 22 and " كما أن " in s:
                parts = s.split(" كما أن ", 1)
                result.append(parts[0].strip() + ".")
                result.append("كما أن " + parts[1].strip())
            else:
                result.append(s)

        return " ".join(result)

    def restructure_syntax(self, text: str) -> str:
        """
        Transforms weak nominal copulas, robotic passive translation-ese,
        and literal constructs into dynamic, authentic Arabic verbal syntax.
        """
        if not text:
            return text

        result = text
        for pattern, replacement in ARABIC_SYNTACTIC_RESTRUCTURING:
            result = re.sub(pattern, replacement, result)

        return result

    def naturalize(
        self,
        text: str,
        config: EngineConfig,
        profile: str = "universal",
        target_score: float = 0.15
    ) -> str:
        """Executes full Arabic naturalization pipeline."""
        if not text:
            return text

        transformed = text

        # 1. AI Slop Cleansing
        if config.enable_ai_slop_cleansing:
            transformed = self.clean_slop(transformed, config)

        # 2. Syntactic & Copula Verbalization Restructuring
        transformed = self.restructure_syntax(transformed)

        # 3. Conjunction Rebalancing
        transformed = self.rebalance_connectors(transformed)

        # 4. Domain Profile Vocabulary Calibration
        transformed = self.apply_profile_vocabulary(transformed, profile_id=profile)

        # 5. Burstiness & Cadence Sculpting
        if config.enable_burstiness_sculpting:
            transformed = self.sculpt_burstiness(transformed, config)

        return transformed
