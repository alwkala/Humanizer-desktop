"""
engine/citation_masker.py
Universal entity protection and restoration engine.
Safeguards citations, statutes, code blocks, URLs, emails, and dialogue tags
before text transformation, and restores them with 100% fidelity afterwards.
"""

import re
from typing import Tuple, Dict, Optional
from .config import EngineConfig

# Regex matching Harvard/APA style citations
CITATION_PATTERN = re.compile(
    r"\([A-Z][a-zA-Z0-9\s\-'\.&]+(?:et\s+al\.)?,\s*\d{4}[a-z]?(?:,\s*(?:p\.|pp\.)\s*\d+(?:-\d+)?)?\)"
)

# Regex matching universal legal statutes, acts, decrees, and codified laws
LEGAL_ENTITY_PATTERN = re.compile(
    r"\b(?:(?:Federal|State|Public|Civil|Commercial|Labor|Criminal|Administrative|Regulatory|Decree)?\s*Law\s+No\.\s*\d+[\d/]*|"
    r"(?:Public\s+|Royal\s+|Executive\s+|Administrative\s+)?Decree\s+No\.\s*\d+[\d/]*|"
    r"Statute\s+No\.\s*\d+[\d/]*|Act\s+of\s+\d{4}|Article\s+\d+(?:-\w+)?)\b",
    re.IGNORECASE
)

# Regex matching code blocks (triple backticks) and inline code (single backticks)
CODE_BLOCK_PATTERN = re.compile(r"```[\s\S]*?```|`[^`\n]+`")

# Regex matching URLs and email addresses
URL_EMAIL_PATTERN = re.compile(
    r"\bhttps?://[a-zA-Z0-9\-\._~:/?#\[\]@!$&'()*+,;=%]+|\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}\b"
)

# Regex matching dialogue speaker tags (e.g., "Alice:", "Interviewer:", "User:")
DIALOGUE_SPEAKER_PATTERN = re.compile(
    r"(?m)^(?:[A-Z][a-zA-Z0-9\s]{1,20}|User|Assistant|Agent|Interviewer|Interviewee|Speaker\s*\d+):"
)


# Regex matching quoted text ("...", '...', «...», “...”)
# Negative lookahead ensures it never swallows previously masked tokens
QUOTE_PATTERN = re.compile(
    r'["“«](?![^"”»\n]*__[A-Z]+_TOKEN_)[^"”»\n]{2,200}["”»]|'
    r"(?:^|(?<=[\s(]))\'(?![^\'\n]*__[A-Z]+_TOKEN_)[^\'\n]{2,100}\'(?=[.,!?;:\s)]|$)"
)

# Regex matching numbers, percentages, currency metrics
NUMBER_METRIC_PATTERN = re.compile(
    r'(?<![a-zA-Z0-9_\u0621-\u064A])\d+(?:[.,]\d+)?(?:\s*(?:%|٪|\$|€|£|¥|LE|EGP|SAR|AED))?(?![a-zA-Z0-9_\u0621-\u064A])'
)


# Regex matching Arabic & bilingual citations (e.g. (الغامدي، 2020), (Smith et al., 2023))
AR_CITATION_PATTERN = re.compile(
    r"\([^()\n]{2,60}?[،,]\s*\d{4}[a-z]?(?:[،,]\s*ص{1,2}\.?\s*\d+(?:-\d+)?)?\)"
)

# Regex matching Arabic legal statutes, decrees, acts, regulations, and articles
AR_LEGAL_ENTITY_PATTERN = re.compile(
    r"(?:(?:القانون|المرسوم(?:\s+بقانون)?|القرار|اللائحة|الأمر\s+الملكي)\s+رقم\s+\(?\d+[\d/]*\)?(?:\s+لسنة\s+\d{4})?|"
    r"المادة\s+\(?\d+(?:[\s-][أ-يa-zA-Z\d]+)?\)?)"
)

# Regex matching Arabic dialogue speaker tags (e.g. "المحاور:", "الباحث:", "المتحدث 1:", "س:")
# Negative lookahead protects document headings and numbered lists (الهدف:, النتيجة:, المسار الأول:, أولاً:)
AR_DIALOGUE_SPEAKER_PATTERN = re.compile(
    r"(?m)^(?![\s]*(?:الهدف|النتيجة|ملاحظة|الملاحظة|تنبيه|أولاً|ثانياً|ثالثاً|رابعاً|خامساً|"
    r"سادساً|سابعاً|ثامناً|تاسعاً|عاشراً|المطلب|المبحث|الفصل|الباب|تمهيد|خلاصة|الخلاصة|"
    r"المسار|الحل|الاستراتيجية|الخيار|البديل|المرحلة|الخطوة|المحور|الجانب|العنصر|القسم|"
    r"الجزء|النوع|الصنف|السبب|الشرط|الميزة|المميزات|العيوب|المدخلات|المخرجات|التوصية|التوصيات|"
    r"التعريف|المفهوم|السؤال|الجواب)(?:\s+[\u0621-\u064A\d]+){0,3}\s*:)"
    r"[\s]*(?:(?:المحاور|المتحدث|الباحث|السائل|المجيب|العميل|المرشح|المذيع|الراوي)(?:\s+[\dأ-يa-zA-Z]+|\s*\([\dأ-يa-zA-Z]+\))?|"
    r"[سج]|(?:[\u0621-\u064A]{2,15}(?:\s+[\u0621-\u064A]{2,15}){0,2}))\s*:"
)


class CitationMasker:
    """Safely masks and unmasks sensitive text entities across academic, dialogue, and general contexts."""

    @classmethod
    def mask(cls, text: str, config: Optional[EngineConfig] = None) -> Tuple[str, Dict[str, str]]:
        if not text:
            return "", {}

        cfg = config or EngineConfig.universal()
        mask_map: Dict[str, str] = {}
        masked_text = text

        counters: Dict[str, int] = {}

        def make_repl(prefix: str):
            def repl(match):
                counters[prefix] = counters.get(prefix, 0) + 1
                token = f"__{prefix}_{counters[prefix]:03d}__"
                mask_map[token] = match.group(0)
                return token
            return repl

        # 1. Code blocks protection
        if cfg.enable_code_masking:
            masked_text = CODE_BLOCK_PATTERN.sub(make_repl("CODE_TOKEN"), masked_text)

        # 2. URLs and Emails protection
        if cfg.enable_url_masking:
            masked_text = URL_EMAIL_PATTERN.sub(make_repl("URL_TOKEN"), masked_text)

        # 3. Quoted Text Protection (runs before citations to protect quoted citations atomically)
        if getattr(cfg, "enable_quote_masking", False):
            masked_text = QUOTE_PATTERN.sub(make_repl("QUOTE_TOKEN"), masked_text)

        # 4. Dialogue Speaker protection (English & Arabic)
        if cfg.enable_dialogue_protection:
            masked_text = DIALOGUE_SPEAKER_PATTERN.sub(make_repl("SPEAKER_TOKEN"), masked_text)
            masked_text = AR_DIALOGUE_SPEAKER_PATTERN.sub(make_repl("SPEAKER_TOKEN"), masked_text)

        # 5. Academic Citations (English & Arabic)
        if cfg.enable_citation_masking:
            masked_text = CITATION_PATTERN.sub(make_repl("CITE_TOKEN"), masked_text)
            masked_text = AR_CITATION_PATTERN.sub(make_repl("CITE_TOKEN"), masked_text)

        # 6. Statutory and Legal Entities (English & Arabic)
        if cfg.enable_legal_masking:
            masked_text = LEGAL_ENTITY_PATTERN.sub(make_repl("LEGAL_TOKEN"), masked_text)
            masked_text = AR_LEGAL_ENTITY_PATTERN.sub(make_repl("LEGAL_TOKEN"), masked_text)

        # 7. Numbers and Metrics Protection (explicit toggle only)
        if getattr(cfg, "enable_number_masking", False):
            masked_text = NUMBER_METRIC_PATTERN.sub(make_repl("NUM_TOKEN"), masked_text)

        return masked_text, mask_map

    @staticmethod
    def tokens_intact(text: str, mask_map: Dict[str, str]) -> bool:
        """
        Verifies that all protected entity tokens exist in the transformed text.
        Tokens nested inside another mask's value are excluded from the direct count.
        """
        if not mask_map:
            return True
        nested = {t for v in mask_map.values() for t in mask_map if t in v}
        return all(text.count(token) == 1 for token in mask_map if token not in nested)

    @classmethod
    def unmask(cls, text: str, mask_map: Dict[str, str]) -> str:
        """
        Unmasks tokens in reverse insertion order (most recent / outer first),
        ensuring cleanly expanded nested quotes and citations.
        """
        if not text or not mask_map:
            return text

        unmasked = text
        for token in reversed(list(mask_map.keys())):
            unmasked = unmasked.replace(token, mask_map[token])
        return unmasked


# Backward-compatible alias
EntityProtector = CitationMasker
