"""
tests/test_adapters.py
Unit tests for Bilingual Adapters (ArabicAdapter, EnglishAdapter),
LanguageRouter, and StyleRegistry.
"""

import os
import sys
import json
import re
import tempfile
import pytest

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.config import EngineConfig
from engine.adapters import ArabicAdapter, EnglishAdapter, LanguageRouter
from engine.lexicons import StyleRegistry, StyleProfile
from engine.naturalizer import HumanizerEngine


def test_language_detection():
    # Pure Arabic
    ar_text = "تعتبر إدارة الموارد البشرية من أهم الركائز في المؤسسات المعاصرة."
    assert LanguageRouter.detect_language(ar_text) == "ar"

    # Pure English
    en_text = "Strategic Human Resource Management aligns workforce capabilities with corporate strategy."
    assert LanguageRouter.detect_language(en_text) == "en"

    # Masked tokens should not skew detection
    masked_ar = "__CITE_TOKEN_001__ يعتبر هذا النظام ركيزة أساسية __LEGAL_TOKEN_001__ في القانون."
    assert LanguageRouter.detect_language(masked_ar) == "ar"

    # Mixed text
    mixed_text = "تتضمن هذه الدراسة تحليل HRM systems وتأثيرها على الأداء الوظيفي."
    assert LanguageRouter.detect_language(mixed_text) in ["ar", "mixed"]


def test_arabic_slop_cleansing():
    adapter = ArabicAdapter()
    cfg = EngineConfig.universal()
    dirty_ar = "في عالم اليوم المتسارع، يلعب الذكاء الاصطناعي دوراً محورياً في تطوير الأنظمة، وتسليط الضوء على الحلول."
    cleaned = adapter.clean_slop(dirty_ar, cfg)

    assert "في عالم اليوم المتسارع" not in cleaned
    assert "دوراً محورياً" not in cleaned
    assert "تسليط الضوء على" not in cleaned
    assert "في الممارسة المعاصرة" in cleaned or "يمثل عاملاً أساسياً" in cleaned or "ركيزة" in cleaned


def test_arabic_conjunction_rebalancing():
    adapter = ArabicAdapter()
    text_with_repeats = (
        "قام الباحث بجمع البيانات. بالإضافة إلى ذلك تم تحليل العينات مخبرياً. "
        "بالإضافة إلى ذلك أظهرت النتائج تطابقاً تاماً مع الفرضيات."
    )
    rebalanced = adapter.rebalance_connectors(text_with_repeats)

    # At least one occurrence should be replaced by a varied connector
    assert rebalanced.count("بالإضافة إلى ذلك") < 2


def test_arabic_burstiness_sculpting():
    adapter = ArabicAdapter()
    cfg = EngineConfig(enable_burstiness_sculpting=True)
    # Long sentence with comma
    long_sentence = (
        "تعتبر استراتيجيات التحول الرقمي في المؤسسات الحديثة من أهم العوامل الدافعة للنمو المستدام، "
        "وتسهم بشكل مباشر في رفع الكفاءة التشغيلية وتحسين تجربة العملاء عبر مختلف القنوات."
    )
    sculpted = adapter.sculpt_burstiness(long_sentence, cfg)
    # Should split at comma into distinct sentences
    assert "." in sculpted


def test_arabic_profile_vocabulary():
    adapter = ArabicAdapter()
    text = "يجب فحص هذه أشياء بدقة لتحقيق نتائج ملائمة."
    academic_out = adapter.apply_profile_vocabulary(text, profile_id="academic")
    assert "عناصر" in academic_out


def test_arabic_syntactic_restructuring():
    adapter = ArabicAdapter()
    text = (
        "الاستراتيجية المثالية هنا هي تدريب نماذج لغوية مدمجة (SLMs) متفوقة في اتباع التعليمات وبناء المنطق البرمجي، "
        "باستخدام إطار عمل فائق الكفاءة في إدارة الذاكرة."
    )
    cfg = EngineConfig.business()
    out = adapter.naturalize(text, config=cfg, profile="business")

    # Copula dissolved into dynamic verb
    assert "تكمن الاستراتيجية المثلى هنا في تدريب" in out
    # Translation-ese and slop patterns eliminated
    assert "فائق الكفاءة" not in out
    assert "عالي الكفاءة" in out
    assert "بالاستناد إلى إطار عمل" in out
    assert "ترسيخ المنطق البرمجي" in out


def test_english_adapter():
    adapter = EnglishAdapter()
    cfg = EngineConfig.universal()
    cfg.enable_neural_optimization = False

    dirty_en = "We must delve into the multifaceted tapestry of modern technology."
    cleaned = adapter.clean_slop(dirty_en, cfg)
    assert "delve into" not in cleaned
    assert "examine" in cleaned
    assert "tapestry" not in cleaned


def test_bilingual_router_with_masks():
    sample_ar = (
        "أشارت دراسة حديثة __CITE_TOKEN_001__ إلى أن التحول الرقمي يلعب دوراً محورياً "
        "وفقاً للمرسوم القانوني __LEGAL_TOKEN_001__."
    )
    cfg = EngineConfig.universal()
    cfg.enable_neural_optimization = False

    output = LanguageRouter.route_and_transform(sample_ar, config=cfg)

    # Masks MUST remain 100% intact
    assert "__CITE_TOKEN_001__" in output
    assert "__LEGAL_TOKEN_001__" in output
    # Slop must be cleansed
    assert "دوراً محورياً" not in output


def test_humanizer_engine_bilingual_integration():
    sample_ar = (
        "في عالم اليوم المتسارع، تلعب التكنولوجيا دوراً محورياً في دعم التعليم الأكاديمي (Smith et al., 2023). "
        "وهذا يؤكد الحاجة الماسة إلى حلول مبتكرة وفعالة."
    )
    cfg = EngineConfig.academic()
    cfg.enable_neural_optimization = False

    out_text, metrics = HumanizerEngine.humanize_text_with_metrics(sample_ar, config=cfg)

    # Citation preserved
    assert "(Smith et al., 2023)" in out_text
    # Slop cleaned
    assert "في عالم اليوم المتسارع" not in out_text
    assert "دوراً محورياً" not in out_text
    assert metrics.verdict == "PASS"


def test_style_registry_custom_json():
    with tempfile.TemporaryDirectory() as tmpdir:
        json_path = os.path.join(tmpdir, "custom_profile.json")
        pack_data = {
            "profile_id": "legal_custom",
            "name": "Legal Custom Pack",
            "description": "Customized legal drafting style pack",
            "target_burstiness": 0.45,
            "slop_replacements": [
                {"pattern": r"\bمن الجلي\b", "replacement": "من الثابت"}
            ],
            "vocabulary_map": [
                {"pattern": r"\bطرف ثاني\b", "replacement": "الطرف الثاني"}
            ]
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(pack_data, f)

        profile = StyleRegistry.load_from_json(json_path)
        assert profile.profile_id == "legal_custom"
        assert "legal_custom" in StyleRegistry.list_profiles()

        retrieved = StyleRegistry.get_profile("legal_custom")
        assert retrieved.name == "Legal Custom Pack"

        adapter = ArabicAdapter()
        res = adapter.apply_profile_vocabulary("يقر طرف ثاني بالالتزام.", profile_id="legal_custom")
        assert "الطرف الثاني" in res


def test_arabic_clitic_connectors_and_keep_first():
    adapter = ArabicAdapter()
    # Sentence with "وبالإضافة إلى ذلك" and a repeated occurrence
    text = (
        "تسهم التقنية في خفض التكاليف. وبالإضافة إلى ذلك ترفع الإنتاجية في كافة الفروع، "
        "وبالإضافة إلى ذلك تعزز التواصل الفعال."
    )
    out = adapter.rebalance_connectors(text)
    # keep_first guarantee: first occurrence of "وبالإضافة إلى ذلك" is kept intact!
    assert "وبالإضافة إلى ذلك" in out
    # Second occurrence must be replaced with a varied alternative with prefix
    assert out.count("وبالإضافة إلى ذلك") == 1


def test_arabic_conditional_guard_burstiness():
    adapter = ArabicAdapter()
    cfg = EngineConfig(enable_burstiness_sculpting=True)
    # Long conditional sentence that must NOT be split at the comma
    conditional_text = (
        "إذا أرادت المنظومة تحقيق التحول الرقمي الشامل بنجاح، "
        "فإن الاستراتيجية تقتضي الالتزام الحاسم بتدريب الكوادر وبناء القدرات المؤسسية."
    )
    out = adapter.sculpt_burstiness(conditional_text, cfg)
    # Apodosis "فإن" must not be orphaned after a period!
    assert "فإن الاستراتيجية" in out
    assert not out.endswith(". فإن الاستراتيجية")
    assert "بنجاح، فإن" in out or "بنجاح. فإن" not in out


def test_arabic_tatweel_free_and_noun_protection():
    adapter = ArabicAdapter()
    # "يقوم بتدريب" without tatweel -> becomes "يدرّب"
    # "العمل على المشروع" -> "المشروع" must NOT happen, "العمل على المشروع" stays intact!
    # "العمل على تطوير" -> becomes "تطوير"
    text = "المستشار يقوم بتدريب الفريق. يواصل القسم العمل على المشروع الحالي، مع العمل على تطوير المنظومة."
    out = adapter.restructure_syntax(text)
    assert "يدرّب الفريق" in out
    assert "العمل على المشروع" in out  # Noun protected!
    assert "تطوير المنظومة" in out     # Verbal noun streamlined!


def test_quote_and_number_masking():
    from engine.citation_masker import CitationMasker
    cfg = EngineConfig(enable_quote_masking=True, enable_number_masking=True)
    text = 'أكد التقرير أن نسبة النمو بلغت 25.5% في عام 2024، وذكر المدير: "سنواصل التوسع الاستثماري".'
    masked, mask_map = CitationMasker.mask(text, config=cfg)
    assert '"سنواصل التوسع الاستثماري"' not in masked
    assert "25.5%" not in masked
    assert "2024" not in masked
    unmasked = CitationMasker.unmask(masked, mask_map)
    assert unmasked == text


def test_no_tatweel_leak():
    adapter = ArabicAdapter()
    out = adapter.restructure_syntax("نبدأ بالقيام بتحليل البيانات وبناء النماذج.")
    assert "ـ" not in out
    assert "بتحليل" in out


def test_semantic_phrases_untouched():
    adapter = ArabicAdapter()
    for s in ["يقوم بدور محوري", "القيام بزيارة ميدانية", "العمل على تقرير مفصل"]:
        assert adapter.restructure_syntax(s) == s


def test_conditional_false_friends():
    adapter = ArabicAdapter()
    cfg = EngineConfig(enable_burstiness_sculpting=True)
    # "إنتاج" starts with "إن" but is NOT a conditional particle, should not be falsely blocked
    s = (
        "إنتاج المصنع للمواد الخام تجاوز كافة التوقعات في الربع الأول، "
        "وتسهم خطوط التجميع الحديثة في رفع مستويات الجودة الشاملة."
    )
    out = adapter.sculpt_burstiness(s, cfg)
    # Genuine verification: comma was replaced with a period, properly splitting the clauses!
    assert "في الربع الأول." in out
    assert "وتسهم خطوط التجميع" in out


def test_deterministic_rebalancing():
    adapter = ArabicAdapter()
    t = "تسهم التقنية في خفض التكاليف. وبالإضافة إلى ذلك ترفع الإنتاجية، وبالإضافة إلى ذلك تعزز التواصل."
    assert adapter.rebalance_connectors(t) == adapter.rebalance_connectors(t)


def test_arabic_masks_and_tokens_intact():
    from engine.citation_masker import CitationMasker
    cfg = EngineConfig.academic()
    text = (
        "وفقاً لما نص عليه القانون رقم 12 لسنة 2020 والمادة (5)، "
        "أكد الباحث (الغامدي، 2020) في دراسته الميدانية: \"التحول الرقمي ركيزة أساسية\"."
    )
    masked, mask_map = CitationMasker.mask(text, config=cfg)
    assert "القانون رقم 12 لسنة 2020" not in masked
    assert "المادة (5)" not in masked
    assert "(الغامدي، 2020)" not in masked
    assert '"التحول الرقمي ركيزة أساسية"' not in masked
    assert CitationMasker.tokens_intact(masked, mask_map)
    unmasked = CitationMasker.unmask(masked, mask_map)
    assert unmasked == text


def test_nested_quote_mask_token_integrity():
    """Verifies that quotes containing citations don't swallow tokens and unmask cleanly without leaks."""
    from engine.citation_masker import CitationMasker
    cfg = EngineConfig(enable_quote_masking=True, enable_citation_masking=True)
    text = 'ذكر الباحث: "وفقاً لما ورد في (الغامدي، 2020) فإن التجربة قائمة".'
    masked, mask_map = CitationMasker.mask(text, config=cfg)
    assert CitationMasker.tokens_intact(masked, mask_map)
    unmasked = CitationMasker.unmask(masked, mask_map)
    assert unmasked == text
    assert "__CITE_TOKEN_" not in unmasked


def test_genuine_faa_not_stripped():
    """Verifies that genuine root Faa in 'فضلاً' and 'في المقابل' is never stripped into 'ضلاً' or 'ي المقابل'."""
    adapter = ArabicAdapter()
    text = (
        "تسهم التقنية في خفض التكاليف. وبالإضافة إلى ذلك ترفع الإنتاجية في كافة الفروع، "
        "وبالإضافة إلى ذلك تعزز التواصل الفعال."
    )
    out = adapter.rebalance_connectors(text)
    assert "وضلاً" not in out
    assert "وي المقابل" not in out
    assert not re.search(r"(?<!ف)ضلاً عن ذلك", out)


def test_waw_and_faa_preserved_in_verbal_restructuring():
    """Verifies that conjunction prefixes (و / ف) are strictly preserved during verbalization."""
    adapter = ArabicAdapter()
    text = "القسم يقوم بإعداد التقرير، ويقوم بتدريب الفريق، فيقوم بتنفيذ الخطة."
    out = adapter.restructure_syntax(text)
    assert "يعدّ التقرير" in out
    assert "ويدرّب الفريق" in out
    assert "فينفّذ الخطة" in out


def test_huna_preserved_and_not_hallucinated():
    """Verifies that 'هنا' is not injected when absent, and strictly preserved when present."""
    adapter = ArabicAdapter()
    # 1. No "هنا" in source -> must NOT hallucinate "هنا"
    t1 = "الاستراتيجية المثالية هي تدريب الكوادر وبناء القدرات."
    out1 = adapter.restructure_syntax(t1)
    assert "تكمن الاستراتيجية المثلى في تدريب الكوادر" in out1
    assert "هنا" not in out1

    # 2. "هنا" present in source -> must strictly preserve "هنا"
    t2 = "الهدف الأساسي هنا هو تحسين الجودة المؤسسية."
    out2 = adapter.restructure_syntax(t2)
    assert "يتمثل الهدف الأساسي هنا في تحسين الجودة" in out2


def test_dialogue_speaker_does_not_mask_headings():
    """Verifies that section headings and numbered lists ending in colons are not falsely masked as speakers."""
    from engine.citation_masker import CitationMasker
    cfg = EngineConfig(enable_dialogue_protection=True)
    text = "الهدف: بناء بنية رقمية متينة.\nالمسار الأول: اعتماد نموذج محلي.\nالخيار الثاني: حل هجين.\nأولاً: البدء بمرحلة التحليل.\nالمحاور: أهلاً بكم في هذا اللقاء."
    masked, mask_map = CitationMasker.mask(text, config=cfg)
    assert "الهدف:" in masked
    assert "المسار الأول:" in masked
    assert "الخيار الثاني:" in masked
    assert "أولاً:" in masked
    assert "المحاور:" not in masked
    assert CitationMasker.tokens_intact(masked, mask_map)


def test_cross_paragraph_discourse_tracker():
    """Verifies that DiscourseSessionTracker coordinates connector rotation across isolated paragraphs."""
    from engine.discourse_tracker import DiscourseSessionTracker
    adapter = ArabicAdapter()
    tracker = DiscourseSessionTracker()

    p1 = "بالإضافة إلى ذلك تساهم التقنية في خفض التكاليف بنسبة ملحوظة."
    p2 = "بالإضافة إلى ذلك تعزز الحلول الرقمية الإنتاجية وتدعم فرق العمل."
    p3 = "بالإضافة إلى ذلك تضمن المنظومة الاستجابة السريعة لمتطلبات السوق."

    out1 = adapter.rebalance_connectors(p1, tracker=tracker)
    out2 = adapter.rebalance_connectors(p2, tracker=tracker)
    out3 = adapter.rebalance_connectors(p3, tracker=tracker)

    # 1st paragraph keeps the original connector intact (keep_first)
    assert "بالإضافة إلى ذلك" in out1
    # 2nd and 3rd paragraphs must be rotated to alternative connectors
    assert "بالإضافة إلى ذلك" not in out2
    assert "بالإضافة إلى ذلك" not in out3


def test_no_ungrammatical_connector_verb():
    """Verifies that connectors requiring nominal complements (e.g. كما أن) are never placed before verbs."""
    adapter = ArabicAdapter()
    text = (
        "تسهم التقنية في خفض التكاليف. وبالإضافة إلى ذلك ترفع الإنتاجية، "
        "وبالإضافة إلى ذلك تعزز التواصل الفعال."
    )
    out = adapter.rebalance_connectors(text)
    assert not re.search(r"(?:كما أن|والواقع أن|كما يتضح أن)\s+[يتنأ]\w+", out)


def test_copula_only_at_sentence_start():
    """Verifies that nominal copula restructuring only triggers at sentence heads and not inside predicates preceded by كان."""
    adapter = ArabicAdapter()
    text = "أكد التقرير أن الهدف الأساسي هو التوسع الاستثماري في المنطقة."
    out = adapter.restructure_syntax(text)
    # Inside a clause preceded by "أن", it must NOT be rewritten to "يتمثل الهدف الأساسي في"
    assert "يتمثل الهدف الأساسي في" not in out
    assert "الهدف الأساسي هو التوسع" in out


def test_no_elliptical_orphan():
    """Verifies that sentences with elliptical covert subjects are preserved and not split into orphan fragments."""
    adapter = ArabicAdapter()
    cfg = EngineConfig(enable_burstiness_sculpting=True)
    text = (
        "واصل الفريق جمع العينات الميدانية بدقة متناهية وفق المعايير المعتمدة، "
        "وشرع في تحليل البيانات الإحصائية وتوثيق النتائج الشاملة."
    )
    out = adapter.sculpt_burstiness(text, cfg)
    # Clause 2 has covert subject ('شرع في'), must NOT be severed with a period
    assert "وفق المعايير المعتمدة." not in out
    assert "وشرع في تحليل" in out


def test_lexicon_lint():
    """Lints the entire Arabic lexicon ensuring zero tatweel leaks into replacements and outputs."""
    from engine.lexicons.arabic_synonyms import (
        ARABIC_REPETITIVE_CONNECTORS,
        ARABIC_SYNTACTIC_RESTRUCTURING,
        PROFILE_VOCABULARY_MAP,
    )
    for pat, alts in ARABIC_REPETITIVE_CONNECTORS:
        for alt in alts:
            assert "ـ" not in alt, f"Tatweel leak found in alternative: {alt}"

    for pat, rep in ARABIC_SYNTACTIC_RESTRUCTURING:
        assert "ـ" not in rep, f"Tatweel leak found in replacement: {rep}"

    for profile, rules in PROFILE_VOCABULARY_MAP.items():
        for pat, rep in rules:
            assert "ـ" not in rep, f"Tatweel leak found in profile replacement: {rep}"

