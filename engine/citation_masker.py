"""
engine/citation_masker.py
Masks academic citations and statutory legal entities before text transformation,
and restores them with 100% fidelity afterwards.
"""

import re
from typing import Tuple, Dict

# Regex matching Harvard/APA style citations: (Author et al., 2021) or (Author, 2021, p.45)
CITATION_PATTERN = re.compile(
    r"\([A-Z][a-zA-Z\s]+(?:et\s+al\.)?,\s*\d{4}[a-z]?(?:,\s*(?:p\.|pp\.)\s*\d+(?:-\d+)?)?\)"
)

# Regex matching legal statutes, labor laws, and decrees
LEGAL_ENTITY_PATTERN = re.compile(
    r"\b(?:(?:Kuwait\s+)?Labor\s+Law\s+No\.\s*\d+/\d+|Law\s+No\.\s*\d+/\d+|Private\s+Sector\s+Labor\s+Law|Decree\s+No\.\s*\d+/\d+)\b",
    re.IGNORECASE
)


class CitationMasker:
    """Safely masks and unmasks academic citations and legal tokens to prevent AI corruption."""

    @classmethod
    def mask(cls, text: str) -> Tuple[str, Dict[str, str]]:
        if not text:
            return "", {}

        mask_map: Dict[str, str] = {}
        masked_text = text

        # 1. Mask Harvard / Academic Citations
        cite_counter = 0
        def cite_repl(match):
            nonlocal cite_counter
            cite_counter += 1
            token = f"__CITE_TOKEN_{cite_counter:03d}__"
            mask_map[token] = match.group(0)
            return token

        masked_text = CITATION_PATTERN.sub(cite_repl, masked_text)

        # 2. Mask Statutory and Legal Entities
        legal_counter = 0
        def legal_repl(match):
            nonlocal legal_counter
            legal_counter += 1
            token = f"__LEGAL_TOKEN_{legal_counter:03d}__"
            mask_map[token] = match.group(0)
            return token

        masked_text = LEGAL_ENTITY_PATTERN.sub(legal_repl, masked_text)

        return masked_text, mask_map

    @classmethod
    def unmask(cls, text: str, mask_map: Dict[str, str]) -> str:
        if not text or not mask_map:
            return text

        unmasked = text
        for token, original in mask_map.items():
            unmasked = unmasked.replace(token, original)
        return unmasked