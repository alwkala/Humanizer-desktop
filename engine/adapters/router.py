"""
engine/adapters/router.py
Language Router and Dispatcher.
Detects language distribution (Arabic, English, Mixed) and dispatches text
to appropriate language adapters while guaranteeing 100% token mask integrity.
"""

import re
from typing import Optional, Dict
from .base_adapter import BaseLanguageAdapter
from .ar_adapter import ArabicAdapter
from .en_adapter import EnglishAdapter
from ..config import EngineConfig


class LanguageRouter:
    """Intelligent language detector and bilingual dispatcher."""

    _ar_adapter = ArabicAdapter()
    _en_adapter = EnglishAdapter()

    @classmethod
    def detect_language(cls, text: str) -> str:
        """
        Detects primary language of text: 'ar', 'en', or 'mixed'.
        Excludes masked token identifiers from character count calculation.
        """
        if not text or not text.strip():
            return "universal"

        # Strip internal mask tokens before calculating language ratios
        clean = re.sub(r"__(?:CITE|LEGAL|URL|CODE|DIALOGUE|ENT)_TOKEN_\d+__", "", text)
        clean = re.sub(r"__\w+__", "", clean)

        ar_count = len(re.findall(r"[\u0600-\u06FF]", clean))
        en_count = len(re.findall(r"[A-Za-z]", clean))
        total = ar_count + en_count

        if total == 0:
            return "universal"

        ar_ratio = ar_count / total

        if ar_ratio >= 0.60:
            return "ar"
        elif ar_ratio <= 0.20:
            return "en"
        else:
            return "mixed"

    @classmethod
    def get_adapter(cls, lang_code: str) -> BaseLanguageAdapter:
        """Returns the specialized adapter for the requested language code."""
        if lang_code == "ar":
            return cls._ar_adapter
        return cls._en_adapter

    @classmethod
    def route_and_transform(
        cls,
        text: str,
        config: EngineConfig,
        profile: str = "universal",
        target_score: float = 0.15,
        tracker: Optional[object] = None
    ) -> str:
        """
        Routes text through the appropriate language adapter(s).
        Preserves paragraph formatting, token masks, and supports discourse state tracking.
        """
        if not text:
            return text

        primary_lang = cls.detect_language(text)

        if primary_lang == "ar":
            return cls._ar_adapter.naturalize(
                text, config=config, profile=profile, target_score=target_score, tracker=tracker
            )
        elif primary_lang == "en":
            return cls._en_adapter.naturalize(text, config=config, profile=profile, target_score=target_score)
        else:
            # Mixed language content: process paragraph by paragraph
            paragraphs = text.split("\n\n")
            transformed_paras = []
            for p in paragraphs:
                if not p.strip():
                    transformed_paras.append(p)
                    continue

                p_lang = cls.detect_language(p)
                if p_lang == "ar":
                    transformed_paras.append(
                        cls._ar_adapter.naturalize(
                            p, config=config, profile=profile, target_score=target_score, tracker=tracker
                        )
                    )
                elif p_lang == "en":
                    transformed_paras.append(
                        cls._en_adapter.naturalize(p, config=config, profile=profile, target_score=target_score)
                    )
                else:
                    # In a single mixed paragraph, apply Arabic slop + English slop
                    res = cls._ar_adapter.clean_slop(p, config)
                    res = cls._en_adapter.clean_slop(res, config)
                    res = cls._ar_adapter.rebalance_connectors(res, tracker=tracker)
                    transformed_paras.append(res)

            return "\n\n".join(transformed_paras)
