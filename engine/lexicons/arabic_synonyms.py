"""
engine/lexicons/arabic_synonyms.py
Curated contextual Arabic synonym banks and discourse connectives.
Separated by segment profile: Academic, Content Creator, Marketing, and Business.
"""

from typing import Dict, List, Tuple

# AI Arabic repetitive connectors that signal mechanical translation or LLM generation
ARABIC_REPETITIVE_CONNECTORS: List[Tuple[str, List[str]]] = [
    # AI constantly repeats "بالإضافة إلى ذلك" -> provide varied, natural connectors
    (
        r"\bبالإضافة\s+إلى\s+ذلك\b",
        ["كذلك", "كما أن", "والواقع أن", "يُضاف إلى هذا", "فضلاً عن ذلك"]
    ),
    # "علاوة على ذلك"
    (
        r"\bعلاوة\s+على\s+ذلك\b",
        ["كذلك", "إلى جانب ذلك", "كما يتضح أن", "وفضلاً عن هذا"]
    ),
    # "ومن ناحية أخرى"
    (
        r"\bومن\s+ناحية\s+أخرى\b",
        ["في المقابل", "بالمقابل", "غير أن", "وعلى نحو موازٍ"]
    ),
    # "من أجل"
    (
        r"\bمن\s+أجل\s+(?=تحقيق|الوصول|تطوير|بناء|تعزيز|تحسين)\b",
        ["بغية ", "سعياً إلى ", "قصد "]
    ),
    # "بشكل كبير" / "بصورة واضحة" (AI adverbial crutches)
    (
        r"\bبشكل\s+كبير\b",
        ["إلى حد بعيد", "جوهرياً", "ملحوظاً"]
    ),
    (
        r"\bبصورة\s+واضحة\b",
        ["جلياً", "بوضوح", "على نحو ظاهر"]
    ),
    (
        r"\bبشكل\s+فعال\b",
        ["بفاعلية", "على نحو ناجع"]
    ),
]

# Segment-calibrated vocabulary adaptations
PROFILE_VOCABULARY_MAP: Dict[str, List[Tuple[str, str]]] = {
    "academic": [
        (r"\bأشياء\b", "عناصر"),
        (r"\bطريقة\s+كويسة\b", "منهجية ملائمة"),
        (r"\bنتائج\s+حلوة\b", "مخرجات دالة"),
        (r"\bكلام\s+كثير\b", "طروحات مستفيضة"),
        (r"\bفكرة\s+بسيطة\b", "فرضية أولية"),
        (r"\bيساعد\s+في\b", "يسهم في"),
    ],
    "business": [
        (r"\bنعمل\s+على\b", "نستهدف"),
        (r"\bتوفير\s+فلوس\b", "ترشيد النفقات"),
        (r"\bشغل\s+كبير\b", "مبادرة استراتيجية"),
        (r"\bزيادة\s+البيع\b", "تعظيم الإيرادات"),
        (r"\bمشاكل\s+كثيرة\b", "تحديات تشغيلية"),
    ],
    "marketing": [
        (r"\bيمكنك\s+أن\s+تقوم\s+بـ\b", "جرّب أن"),
        (r"\bيجب\s+عليك\b", "اكتشف كيف"),
        (r"\bمن\s+المهم\s+أن\s+تعرف\b", "السر يكمن في"),
        (r"\bهذا\s+المنتج\s+يساعدك\b", "يمنحك حلاً مباشراً لـ"),
    ]
}
