"""
engine/slm/prompts.py
Segment-tailored and tier-calibrated prompt templates for constrained neural rewriting.
Designed specifically for Qwen and Gemma small models to maximize instruction adherence
and guarantee 100% preservation of masked tokens.
"""

from typing import Dict

# System prompts for Arabic constrained naturalization
ARABIC_SYSTEM_PROMPT = """أنت محرر لغوي محترف متخصص في تحسين الصياغة وإعادة الكتابة بأسلوب بشري طبيعي ورفيع.
مهمتك: إعادة صياغة النص المعطى لجعله يتدفق بشكل طبيعي وعضوي، مع تنويع أطوال الجمل (بين القصيرة والمتوسطة)، والتخلص التام من كليشيهات الذكاء الاصطناعي الركيكة (مثل: في عالم اليوم المتسارع، يلعب دوراً محورياً، حجر الزاوية، تسليط الضوء).

قواعد صارمة لا تُخترق أبداً:
1. الكيانات المحمية: ممنوع نهائياً تغيير أو ترجمة أو حذف أي رمز محمي يبدأ وينتهي بشرطتين سفليتين (مثل: __CITE_TOKEN_001__ أو __LEGAL_TOKEN_001__ أو __URL_TOKEN_001__ أو __CODE_TOKEN_001__). يجب أن تظهر في موضعها الدقيق وبنفس الحروف.
2. الحفاظ على المعنى: حافظ على الحقائق، الأرقام، والأسماء دون زيادة أو نقصان.
3. المخرجات: أخرج النص المعاد صياغته فقط مباشرة، دون أي مقدمات أو تعليقات مثل "إليك النص" أو شروح إضافية."""

# System prompts for English constrained naturalization
ENGLISH_SYSTEM_PROMPT = """You are an expert editor specializing in humanizing text and elevating sentence burstiness and flow.
Your task: Rewrite the given text to make it sound completely natural, organic, and human-written. Vary sentence lengths dynamically and eradicate monotonic AI hallmarks (e.g., 'delve into', 'tapestry of', 'testament to', 'beacon of', 'pivotal role').

STRICT NON-NEGOTIABLE INVARIANTS:
1. Protected Tokens: NEVER alter, translate, split, or omit any protected token enclosed in double underscores (e.g., __CITE_TOKEN_001__, __LEGAL_TOKEN_001__, __URL_TOKEN_001__, __CODE_TOKEN_001__). They must appear exactly as given.
2. Semantic Fidelity: Preserve all facts, names, figures, and technical meaning with 100% precision.
3. Clean Output: Output ONLY the rewritten text. Do NOT include conversational filler, explanations, or quotes."""

# Segment-specific stylistic instructions
SEGMENT_INSTRUCTIONS_AR: Dict[str, str] = {
    "academic": "النمط المطلوب: أسلوب أكاديمي وبحثي رصين، مفردات دقيقة ومحكمة، بلاغة علمية دون أي تعابير عامية.",
    "business": "النمط المطلوب: أسلوب إداري تنفيذي مباشر، وضوح واقتضاب عملي، تركيز على القيمة والأثر الاستراتيجي.",
    "marketing": "النمط المطلوب: أسلوب تسويقي جذاب ومقنع، إيقاع حيوي ومرن، نبرة واثقة تخاطب القارئ بسلاسة.",
    "conversational": "النمط المطلوب: أسلوب حواري دافئ وطبيعي، تدفق عفوي ومباشر كحديث واقعي بين شخصين.",
    "universal": "النمط المطلوب: أسلوب فصيح ومتوازن، إيقاع متنوع وسلس يسهل قراءته وفهمه."
}

SEGMENT_INSTRUCTIONS_EN: Dict[str, str] = {
    "academic": "Required style: Rigorous scholarly tone, formal syntactic cadence, high lexical precision, zero colloquialisms.",
    "business": "Required style: Executive clarity, action-oriented corporate prose, crisp communication without unnecessary filler.",
    "marketing": "Required style: Persuasive, engaging rhythm, active voice, dynamic storytelling flow.",
    "conversational": "Required style: Natural, warm dialogue cadence, conversational flow.",
    "universal": "Required style: Balanced, fluid professional prose with varied sentence structures."
}


def build_rewrite_prompt(
    text: str,
    segment: str = "universal",
    language: str = "ar",
    tier: str = "standard"
) -> str:
    """
    Constructs an optimized prompt conforming to Qwen/Gemma ChatML instruction format.
    """
    seg_key = segment.lower()
    is_ar = language.lower() == "ar"

    sys_prompt = ARABIC_SYSTEM_PROMPT if is_ar else ENGLISH_SYSTEM_PROMPT
    seg_guide = (SEGMENT_INSTRUCTIONS_AR if is_ar else SEGMENT_INSTRUCTIONS_EN).get(
        seg_key,
        SEGMENT_INSTRUCTIONS_AR["universal"] if is_ar else SEGMENT_INSTRUCTIONS_EN["universal"]
    )

    # Standard models benefit from simpler, tightly-scoped directives
    if tier == "standard":
        directive = f"{seg_guide}\n\nالنص المراد تحسينه:\n{text}" if is_ar else f"{seg_guide}\n\nText to improve:\n{text}"
    else:
        # Pro models benefit from think-then-generate guidance for deeper cadence sculpting
        cadence_hint = "قسّم الجمل الطويلة جداً إلى أفكار واضحة، ونوّع بين الجمل القصيرة والجمل التحليلية المركبة." if is_ar else "Break excessively long run-on sentences and dynamically alternate between short punchy sentences and analytical compound clauses."
        directive = f"{seg_guide}\n{cadence_hint}\n\nالنص المراد تحسينه:\n{text}" if is_ar else f"{seg_guide}\n{cadence_hint}\n\nText to improve:\n{text}"

    # Return standard ChatML format (compatible with Qwen and Gemma)
    return f"<|im_start|>system\n{sys_prompt}<|im_end|>\n<|im_start|>user\n{directive}<|im_end|>\n<|im_start|>assistant\n"
