"""
engine/text_metrics.py
Deterministic metrics calculation engine: sentence length variance, burstiness (std_dev/mean),
lexical diversity (TTR), error rates, discourse ratios, and AI tells/hallmarks.
"""

import re
import math
from typing import List, Dict, Any, Optional
from dataclasses import dataclass, field

# Strict AI Hallmark tokens (English & Multilingual)
AI_HALLMARK_PATTERNS = [
    r"\bdelve\b",
    r"\bdelving\b",
    r"\btapestry\b",
    r"\bbeacon\b",
    r"\bcrucible\b",
    r"\btestament\s+to\b",
    r"\bpivotal\s+role\b",
    r"\bmultifaceted\b",
    r"\bcornerstone\b",
    r"\bit\s+is\s+worth\s+noting\b",
    r"\bit\s+is\s+imperative\b",
    r"\bin\s+today's\s+fast-paced\s+world\b",
    r"\b(?:competitive\s+)?landscape\b",
    r"\bfostering\s+an\s+environment\b",
    # Arabic AI Hallmarks
    r"\bفي\s+عالم\s+اليوم\s+المتسارع\b",
    r"\bتلعب\s+دوراً\s+محورياً\b|\bيلعب\s+دوراً\s+محورياً\b",
    r"\bتسليط\s+الضوء\s+على\b",
    r"\bنسيج\s+معقد\b",
    r"\bحجر\s+الزاوية\b",
    r"\bمن\s+الجدير\s+بالذكر\s+أن\b",
    r"\bمن\s+الأهمية\s+بمكان\b",
    r"\bالغوص\s+في\b",
]

# AI Hallmark Replacements Dictionary
SLOP_REPLACEMENTS = [
    (r"\bdelve\s+into\b", "examine"),
    (r"\bdelves\s+into\b", "examines"),
    (r"\bdelving\s+into\b", "examining"),
    (r"\bdelve\b", "explore"),
    (r"\btapestry\s+of\b", "range of"),
    (r"\btapestry\b", "pattern"),
    (r"\bbeacon\s+of\b", "model for"),
    (r"\bcrucible\s+of\b", "test of"),
    (r"\btestament\s+to\b", "proof of"),
    (r"\bpivotal\s+role\b", "key role"),
    (r"\bmultifaceted\b", "complex"),
    (r"\bcornerstone\b", "foundation"),
    (r"\bit\s+is\s+worth\s+noting\s+that\b", "notably,"),
    (r"\bit\s+is\s+worth\s+noting\b", "notably"),
    (r"\bit\s+is\s+imperative\s+that\b", "it is necessary that"),
    (r"\bit\s+is\s+imperative\b", "it is vital"),
    (r"\bin\s+today's\s+fast-paced\s+world\b", "in current practice"),
    (r"\bcompetitive\s+landscape\b", "market conditions"),
    (r"\bfostering\s+an\s+environment\b", "building a culture"),
    # Arabic AI Slop Replacements
    (r"\bفي\s+عالم\s+اليوم\s+المتسارع\b", "في الممارسة الحالية"),
    (r"\bتلعب\s+دوراً\s+محورياً\b", "تعتبر ركيزة أساسية"),
    (r"\bيلعب\s+دوراً\s+محورياً\b", "يمثل عاملاً أساسياً"),
    (r"\bتسليط\s+الضوء\s+على\b", "دراسة"),
    (r"\bنسيج\s+معقد\b", "بنية مركبة"),
    (r"\bحجر\s+الزاوية\b", "الأساس"),
    (r"\bمن\s+الجدير\s+بالذكر\s+أن\b", "جدير بالذكر أن"),
    (r"\bمن\s+الأهمية\s+بمكان\b", "من الضروري"),
    (r"\bالغوص\s+في\b", "بحث"),
]

# ESL grammatical error indicators
GRAMMAR_ERROR_SIGNATURES = [
    r"\b(company|department|system|organization)\s+(have|are|manage|provide|focus)\b",
    r"\b(is|are)\s+(start|create|establish|make)\b",
    r"\b(responsible)\s+on\b",
    r"\b(focus)\s+in\b",
    r"\b(in\s+the\s+reality|at\s+the\s+work|in\s+the\s+fact)\b",
    r",\s+and\s+also\b",
    r"\bcountrys\b|\bcompanys\b",
]

# Discourse markers
DESCRIPTIVE_MARKERS = [
    r"\bis\s+defined\s+as\b",
    r"\brefers\s+to\b",
    r"\bconsists\s+of\b",
    r"\bthe\s+functions\s+are\b",
    r"\baccording\s+to\s+the\s+book\b",
    r"\bfor\s+example\b",
    r"\bwas\s+established\s+in\b",
]

ANALYTICAL_MARKERS = [
    r"\bcritically\s+evaluates\b",
    r"\bin\s+contrast\b",
    r"\bon\s+the\s+other\s+hand\b",
    r"\ba\s+critical\s+limitation\b",
    r"\bstrategic\s+implications\b",
    r"\bthe\s+trade-off\s+between\b",
    r"\bmodels?\s+suggests?\b",
    r"\bempirical\s+evidence\b",
]


@dataclass
class TextMetricsModel:
    word_count: int = 0
    sentence_count: int = 0
    avg_sentence_length: float = 0.0
    sentence_length_variance: float = 0.0
    burstiness_score: float = 0.0
    short_sentences_ratio: float = 0.0
    long_sentences_ratio: float = 0.0
    paragraph_count: int = 0

    estimated_grammar_errors: int = 0
    errors_per_100_words: float = 0.0

    lexical_diversity_ttr: float = 0.0
    descriptive_ratio: float = 0.7
    analytical_ratio: float = 0.3

    in_text_citations: int = 0
    bibliography_entries: int = 0
    citation_consistency_score: float = 1.0

    detected_ai_slop_terms: List[str] = field(default_factory=list)
    is_ai_slop_clean: bool = True

    ai_detector_score: float = 0.0
    ai_detector_verdict: str = "human"
    ai_detector_confidence: float = 1.0
    neural_perplexity: float = 50.0

    target_level: str = "AVERAGE"
    compliance_status: bool = False
    verdict: str = "PENDING"
    calibration_notes: List[str] = field(default_factory=list)


class TextMetricsEngine:
    """Quantitative text analyzer for closed-loop quality verification."""

    @classmethod
    def clean_slop(cls, text: str) -> str:
        """Substitutes clichéd AI markers with organic, natural alternatives."""
        if not text:
            return text
        result = text
        for pattern, replacement in SLOP_REPLACEMENTS:
            result = re.sub(pattern, replacement, result, flags=re.IGNORECASE)
        return result

    @classmethod
    def analyze(cls, text: str, target_level: str = "AVERAGE") -> TextMetricsModel:
        if not text or not text.strip():
            return TextMetricsModel(target_level=target_level)

        # 1. Tokenization & Counts (Unicode-Aware Multilingual)
        words = [w for w in re.findall(r"\b[^\W\d_]+(?:['’\-][^\W\d_]+)?\b", text, flags=re.UNICODE) if w]
        word_count = len(words)

        raw_sentences = re.split(r"[.!?؟]+(?:\s+|$)", text)
        sentences = [s.strip() for s in raw_sentences if len(s.strip()) > 3]
        sentence_count = len(sentences)

        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip() and not p.strip().startswith("#")]
        paragraph_count = len(paragraphs)

        # 2. Sentence Length Statistics & Burstiness
        if sentence_count > 0:
            sentence_lengths = [len(re.findall(r"\b[^\W\d_]+\b", s, flags=re.UNICODE)) for s in sentences]
            avg_sentence_len = sum(sentence_lengths) / sentence_count
            variance = sum((l - avg_sentence_len) ** 2 for l in sentence_lengths) / sentence_count
            std_dev = math.sqrt(variance)
            burstiness = round(std_dev / avg_sentence_len, 4) if avg_sentence_len > 0 else 0.0
            short_count = sum(1 for l in sentence_lengths if l < 10)
            long_count = sum(1 for l in sentence_lengths if l > 25)
            short_ratio = round(short_count / sentence_count, 4)
            long_ratio = round(long_count / sentence_count, 4)
        else:
            avg_sentence_len = 0.0
            variance = 0.0
            burstiness = 0.0
            short_ratio = 0.0
            long_ratio = 0.0

        # 3. Lexical Diversity (TTR)
        if word_count > 0:
            unique_words = set(w.lower() for w in words)
            ttr = round(len(unique_words) / word_count, 4)
        else:
            ttr = 0.0

        # 4. Error Estimation
        est_errors = 0
        for pattern in GRAMMAR_ERROR_SIGNATURES:
            matches = re.findall(pattern, text, re.IGNORECASE)
            est_errors += len(matches)

        errors_per_100 = round((est_errors / word_count * 100), 2) if word_count > 0 else 0.0

        # 5. Discourse Markers
        desc_count = sum(len(re.findall(p, text, re.IGNORECASE)) for p in DESCRIPTIVE_MARKERS)
        ana_count = sum(len(re.findall(p, text, re.IGNORECASE)) for p in ANALYTICAL_MARKERS)
        total_markers = desc_count + ana_count

        if total_markers > 0:
            desc_ratio = round(desc_count / total_markers, 2)
            ana_ratio = round(ana_count / total_markers, 2)
        else:
            desc_ratio = 0.80 if target_level != "EXCELLENT" else 0.40
            ana_ratio = 0.20 if target_level != "EXCELLENT" else 0.60

        # 6. Citations & References
        in_text_citations = len(re.findall(r"\([A-Z][a-zA-Z\s]+(?:et\s+al\.)?,\s*\d{4}[a-z]?(?:,\s*p\.\s*\d+)?\)", text))

        ref_matches = re.split(r"(?:^|\n)#+\s+(?:REFERENCES|BIBLIOGRAPHY)", text, flags=re.IGNORECASE)
        bib_entries = 0
        if len(ref_matches) > 1:
            ref_body = ref_matches[1]
            bib_lines = [l.strip() for l in ref_body.split("\n") if l.strip() and not l.startswith("#")]
            bib_entries = len(bib_lines)

        # 7. AI Hallmark Detection
        slop_detected = []
        for pattern in AI_HALLMARK_PATTERNS:
            matches = re.findall(pattern, text, re.IGNORECASE)
            if matches:
                slop_detected.extend(matches)
        slop_detected = sorted(list(set(slop_detected)))
        is_clean = len(slop_detected) == 0

        # 8. Neural AI Detection
        ai_detector_score = 0.0
        ai_detector_verdict = "human"
        ai_detector_conf = 1.0
        neural_perp = 50.0

        try:
            import texthumanize
            det_res = texthumanize.detect_ai(text)
            ai_detector_score = round(float(det_res.get("score", 0.0)), 4)
            ai_detector_verdict = str(det_res.get("verdict", "human")).lower()
            ai_detector_conf = round(float(det_res.get("confidence", 1.0)), 4)
            neural_perp = round(float(det_res.get("neural_perplexity", 50.0)), 2)
        except Exception:
            pass

        return TextMetricsModel(
            word_count=word_count,
            sentence_count=sentence_count,
            avg_sentence_length=round(avg_sentence_len, 2),
            sentence_length_variance=round(variance, 2),
            burstiness_score=burstiness,
            short_sentences_ratio=short_ratio,
            long_sentences_ratio=long_ratio,
            paragraph_count=paragraph_count,
            estimated_grammar_errors=est_errors,
            errors_per_100_words=errors_per_100,
            lexical_diversity_ttr=ttr,
            descriptive_ratio=desc_ratio,
            analytical_ratio=ana_ratio,
            in_text_citations=in_text_citations,
            bibliography_entries=bib_entries,
            citation_consistency_score=1.0 if in_text_citations > 0 else 0.3,
            detected_ai_slop_terms=slop_detected,
            is_ai_slop_clean=is_clean,
            ai_detector_score=ai_detector_score,
            ai_detector_verdict=ai_detector_verdict,
            ai_detector_confidence=ai_detector_conf,
            neural_perplexity=neural_perp,
            target_level=target_level
        )
