"""
engine/adapters/ar_adapter.py
Arabic Language Naturalization Adapter.
Handles Arabic-specific slop purging, conjunction rebalancing,
segment-aware vocabulary enrichment, and rhythm/burstiness sculpting.
"""

import re
from typing import Optional, List
import hashlib
from .base_adapter import BaseLanguageAdapter
from ..config import EngineConfig
from ..lexicons.slop_lexicon import SLOP_REPLACEMENTS
from ..lexicons.arabic_synonyms import (
    ARABIC_REPETITIVE_CONNECTORS,
    PROFILE_VOCABULARY_MAP,
    ARABIC_SYNTACTIC_RESTRUCTURING,
    _VERB_RULE_REGEX,
    _verb_replacer,
)
from ..lexicons.registry import StyleRegistry

# Compiled regex guards with explicit word boundaries to prevent false friends (e.g., إنتاج، لوحة)
_COND_PATTERN = re.compile(
    r"^[وف]?(?:إذا|إذ|لو|إن|لئن|طالما|حينما|كلما|مهما|بما\s+أن|حيث\s+أن|نظراً\s+لأن)(?=\s|$)"
)
_APOD_PATTERN = re.compile(
    r"^[وف]?(?:فإن|فقد|فهو|فهي|فلن|فلا|فليس|فمن)(?=\s|$)"
)
_ELLIPTIC_PATTERN = re.compile(
    r"^[وف]?(?:[يتنأ][\u0621-\u064A]{2,}|[\u0621-\u064A]{3,})\s+(?:إلى|على|في|من|عن|مع|لدى|نحو|حتى|بأن|بما|أن|أنه|أنها|قد|ثم|كي|لكي|به|بها|بهم|بذلك|بهذا|له|لها|لهم|لذلك|لهذا)\b"
)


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

    def rebalance_connectors(
        self,
        text: str,
        tracker: Optional[object] = None
    ) -> str:
        """
        Rebalances repetitive AI discourse connectors (e.g., 'بالإضافة إلى ذلك')
        by alternating with authentic, diverse Arabic transitional expressions.
        Preserves the first natural occurrence (keep_first=True) and uses a
        deterministic MD5 seed to guarantee 100% reproducible execution.
        Supports cross-paragraph DiscourseSessionTracker for document-wide coherence.
        """
        if not text:
            return text

        result = text
        words_count = len(text.split())
        # Deterministic seed using MD5 hash (immune to Python process-level hash salting)
        seed = int(hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16)
        _GENUINE_FAA_ROOTS = ("فضلاً", "في", "فقط", "فترة")

        for pattern_str, alternatives in ARABIC_REPETITIVE_CONNECTORS:
            matches = list(re.finditer(pattern_str, result))
            density_per_100 = (len(matches) / max(1, words_count)) * 100

            has_prior = tracker is not None and getattr(tracker, "get_count", lambda k: 0)(pattern_str) > 0
            if not has_prior:
                if len(matches) <= 1 or (words_count > 150 and density_per_100 < 0.6):
                    if tracker is not None and len(matches) == 1:
                        getattr(tracker, "register_occurrence", lambda k: 1)(pattern_str)
                    continue

            # Keep 1st occurrence intact; rotate alternatives for subsequent occurrences
            offset = 0
            alt_idx = seed % len(alternatives)
            for i, m in enumerate(matches):
                if tracker is not None:
                    occ_num = getattr(tracker, "register_occurrence", lambda k: 1)(pattern_str)
                    if occ_num == 1:
                        continue  # keep_first across whole document session
                    alt_idx = (seed + occ_num) % len(alternatives)
                else:
                    if i == 0:
                        continue  # keep_first guarantee within paragraph

                start, end = m.start() + offset, m.end() + offset
                prefix = m.group(1) if m.re.groups >= 1 and m.group(1) else ""

                # Grammar awareness: filter out alternatives that require a following noun if next word is a verb
                after_slice = result[end:].lstrip(" ،,")
                next_word = after_slice.split(" ", 1)[0] if after_slice else ""
                is_noun = next_word.startswith("ال") or next_word.startswith("هذ")

                candidates = [
                    alt for alt in alternatives
                    if is_noun or alt not in ["كما أن", "والواقع أن", "كما يتضح أن"]
                ]
                if not candidates:
                    candidates = ["كذلك", "فضلاً عن ذلك", "إلى جانب ذلك"]

                chosen = candidates[alt_idx % len(candidates)]
                alt_idx += 1

                # Cleanly attach clitic prefix without producing double conjunctions (e.g. avoid فوالواقع)
                # Protect words with genuine root/semantic Faa (فضلاً، في، فقط) from being stripped!
                if prefix:
                    if chosen.startswith("و"):
                        replacement = prefix + chosen[1:]
                    elif chosen.startswith("ف") and not any(chosen.startswith(root) for root in _GENUINE_FAA_ROOTS):
                        replacement = prefix + chosen[1:]
                    else:
                        if prefix == "ف" and chosen.startswith("فضلاً"):
                            replacement = chosen
                        elif prefix == "ف" and chosen.startswith("في "):
                            replacement = "ففي " + chosen[3:]
                        elif prefix == "و" and chosen.startswith("في "):
                            replacement = "وفي " + chosen[3:]
                        else:
                            replacement = prefix + chosen
                else:
                    replacement = chosen

                # Check if original was followed by a comma, and clean up if alternative needs a clause
                has_comma_after = (end < len(result) and result[end:end+2] in [", ", "، "])
                if has_comma_after and chosen in ["كما أن", "والواقع أن", "يُضاف إلى هذا"]:
                    # Absorb the comma so we don't output "كما أن، X"
                    result = result[:start] + replacement + " " + result[end+2:].lstrip()
                    offset += (len(replacement) + 1) - (m.end() + 2 - m.start())
                else:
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
        Breaks excessively long clauses connected by commas while strictly protecting:
          - Conditional and causal clauses (_COND_PATTERN / _APOD_PATTERN)
          - Elliptical subject clauses where the second clause has a covert subject (_ELLIPTIC_PATTERN)
        Avoids redundant splitting if sentence length variance (CV) already meets target_burstiness.
        """
        if not text or not config.enable_burstiness_sculpting:
            return text

        sentences = re.split(r"(?<=[.!?؟])\s+", text)
        if len(sentences) < 2 and len(text.split()) < 18:
            return text

        # Check existing burstiness variance (CV = standard_dev / mean)
        sentence_lens = [len(x.split()) for x in sentences if x.strip()]
        if len(sentence_lens) >= 2:
            from statistics import mean, pstdev
            cv = pstdev(sentence_lens) / max(1e-6, mean(sentence_lens))
            target_b = getattr(config, "target_burstiness", 0.40)
            if cv >= target_b:
                return text  # Natural sentence length variance already sufficient

        result: List[str] = []
        for s in sentences:
            words = s.split()
            # If sentence is long (>= 18 words) and has an Arabic comma or connective pause
            if len(words) >= 18 and "، " in s:
                parts = s.split("، ", 1)
                first_part = parts[0].strip()
                second_part = parts[1].strip()

                # Guard 1: Conditional/Apodosis clauses
                is_conditional = (
                    bool(_COND_PATTERN.search(first_part)) or
                    bool(_APOD_PATTERN.search(second_part))
                )

                # Guard 2: Elliptical subject (verb starting clause whose subject was in first clause)
                is_elliptic = bool(_ELLIPTIC_PATTERN.match(second_part))

                # Add a full stop to first clause only if it forms an independent coherent thought
                if not is_conditional and not is_elliptic and len(first_part.split()) >= 7 and len(second_part.split()) >= 7:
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

        # 1. Apply unified morphological verbalization table
        result = _VERB_RULE_REGEX.sub(_verb_replacer, text)

        # 2. Apply syntactic copula and clitic rules
        for pattern, replacement in ARABIC_SYNTACTIC_RESTRUCTURING:
            result = re.sub(pattern, replacement, result)

        return result

    def naturalize(
        self,
        text: str,
        config: EngineConfig,
        profile: str = "universal",
        target_score: float = 0.15,
        tracker: Optional[object] = None
    ) -> str:
        """
        Executes metric-driven Arabic naturalization pipeline in 3 cleanly decoupled stages:
          - Stage A: AI Slop Cleansing & Discourse Connector Rebalancing.
          - Stage B: Syntactic Restructuring & Domain Register Adaptation (ALWAYS executed per profile).
          - Stage C: Rhythm & Burstiness Modulation (governed by target_burstiness).
        """
        if not text:
            return text

        transformed = text

        # Stage A: AI Slop Cleansing & Connector Rebalancing
        if config.enable_ai_slop_cleansing:
            transformed = self.clean_slop(transformed, config)

        transformed = self.rebalance_connectors(transformed, tracker=tracker)

        # Stage B: Syntactic Verbalization & Register Adaptation (NEVER skipped!)
        transformed = self.restructure_syntax(transformed)
        transformed = self.apply_profile_vocabulary(transformed, profile_id=profile)

        # Stage C: Rhythm & Burstiness Modulation (Guided by target_burstiness)
        if config.enable_burstiness_sculpting:
            transformed = self.sculpt_burstiness(transformed, config)

        return transformed
