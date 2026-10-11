"""
tests/test_adapters.py
Unit tests for Bilingual Adapters (ArabicAdapter, EnglishAdapter),
LanguageRouter, and StyleRegistry.
"""

import os
import sys
import json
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
                {"pattern": r"\\bمن الجلي\\b", "replacement": "من الثابت"}
            ],
            "vocabulary_map": [
                {"pattern": r"\\bطرف ثاني\\b", "replacement": "الطرف الثاني"}
            ]
        }
        with open(json_path, "w", encoding="utf-8") as f:
            json.dump(pack_data, f)

        profile = StyleRegistry.load_from_json(json_path)
        assert profile.profile_id == "legal_custom"
        assert "legal_custom" in StyleRegistry.list_profiles()

        retrieved = StyleRegistry.get_profile("legal_custom")
        assert retrieved.name == "Legal Custom Pack"
