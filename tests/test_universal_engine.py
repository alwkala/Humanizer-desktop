"""
test_universal_engine.py
Tests for Pure Universal Engine capabilities and granular layer toggles.
"""

import os
import sys
import pytest

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.config import EngineConfig
from engine.citation_masker import CitationMasker
from engine.text_metrics import TextMetricsEngine
from engine.quality_gate import QualityGate
from engine.naturalizer import HumanizerEngine


def test_conversational_chat_log():
    chat_input = (
        "Interviewer: Welcome to the team. Could you delve into your primary motivation?\\n"
        "Applicant: Thank you. In today's fast-paced world, I focus on building reliable systems.\\n"
        "Interviewer: That is fantastic. Let's start Monday."
    )
    cfg = EngineConfig.conversational()
    # Conversational protects dialogue speakers and cleans AI slop
    output, metrics = HumanizerEngine.humanize_text_with_metrics(chat_input, config=cfg)

    # Speakers preserved
    assert "Interviewer:" in output
    assert "Applicant:" in output
    # Slop cleaned
    assert "delve into" not in output
    assert "fast-paced world" not in output
    # Quality gate in universal mode passes
    assert metrics.verdict == "PASS"
    assert metrics.compliance_status is True


def test_business_email_and_memo():
    email_text = (
        "Dear Team,\\n\\n"
        "Please review the attached quarterly metrics report at https://company.internal/reports/q3.\\n"
        "Our strategic objective is fostering an environment where customer satisfaction remains high.\\n\\n"
        "Best regards,\\nSarah Jenkins (sarah.j@company.org)"
    )
    cfg = EngineConfig.universal()
    output, metrics = HumanizerEngine.humanize_text_with_metrics(email_text, config=cfg)

    # URL and Email preserved
    assert "https://company.internal/reports/q3" in output
    assert "sarah.j@company.org" in output
    # Slop cleaned
    assert "fostering an environment" not in output
    assert metrics.verdict == "PASS"


def test_code_and_markdown_snippets():
    code_text = (
        "Here is the database migration script:\\n"
        "```python\\n"
        "def connect_db():\\n"
        "    return sqlite3.connect('app.db')\\n"
        "```\\n"
        "You can run `pytest tests/` to verify the execution."
    )
    cfg = EngineConfig.universal()
    output, _ = HumanizerEngine.humanize_text_with_metrics(code_text, config=cfg)

    # Code block and inline code untouched
    assert "```python\\ndef connect_db():\\n    return sqlite3.connect('app.db')\\n```" in output
    assert "`pytest tests/`" in output


def test_ultra_short_text():
    short_text = "Good morning!"
    output, metrics = HumanizerEngine.humanize_text_with_metrics(short_text)
    assert len(output) > 0
    assert metrics.word_count == 2
    assert metrics.verdict == "PASS"


def test_toggle_citation_masking():
    sample = "Prior studies (Smith and Johnson, 2022) established standard benchmarks."

    # When enabled (default):
    cfg_on = EngineConfig(enable_citation_masking=True)
    masked_on, map_on = CitationMasker.mask(sample, config=cfg_on)
    assert "__CITE_TOKEN_001__" in masked_on
    assert "(Smith and Johnson, 2022)" not in masked_on

    # When disabled:
    cfg_off = EngineConfig(enable_citation_masking=False)
    masked_off, map_off = CitationMasker.mask(sample, config=cfg_off)
    assert len(map_off) == 0
    assert "(Smith and Johnson, 2022)" in masked_off


def test_toggle_ai_slop_cleansing():
    sample = "We must delve into this tapestry."

    # Cleansing enabled:
    cfg_clean = EngineConfig(enable_ai_slop_cleansing=True, enable_neural_optimization=False)
    out_clean, _ = HumanizerEngine.humanize_text_with_metrics(sample, config=cfg_clean)
    assert "delve" not in out_clean

    # Cleansing disabled:
    cfg_raw = EngineConfig(enable_ai_slop_cleansing=False, enable_neural_optimization=False)
    out_raw, _ = HumanizerEngine.humanize_text_with_metrics(sample, config=cfg_raw)
    assert "delve" in out_raw


def test_toggle_human_flaw_injection():
    sample = "Moreover, the strategic plan was completed, and also reviewed by the director. Furthermore, the results were validated."

    # Flaws disabled (default):
    cfg_clean = EngineConfig.universal()
    cfg_clean.enable_neural_optimization = False
    out_clean, _ = HumanizerEngine.humanize_text_with_metrics(sample, config=cfg_clean)
    assert "Moreover," in out_clean or "Furthermore," in out_clean

    # Flaws enabled (simulating human/student):
    cfg_flaws = EngineConfig(inject_human_flaws=True, flaw_intensity=1.0, enable_neural_optimization=False)
    out_flaws, _ = HumanizerEngine.humanize_text_with_metrics(sample, config=cfg_flaws)
    assert len(out_flaws) > 10


def test_quality_gate_modes():
    clean_sample = "This is a clean and well-structured report demonstrating strong organizational principles."
    metrics = TextMetricsEngine.analyze(clean_sample)

    # 1. Universal Mode (Default): PASS without demanding student error budgets
    cfg_uni = EngineConfig.universal()
    eval_uni = QualityGate.evaluate(metrics, config=cfg_uni)
    assert eval_uni.verdict == "PASS"

    # 2. Metrics Only Mode: INFO verdict without pass/fail blocking
    cfg_metrics = EngineConfig.metrics_only()
    eval_met = QualityGate.evaluate(metrics, config=cfg_metrics)
    assert eval_met.verdict == "INFO"

    # 3. Disabled Mode: Bypasses quality gate
    cfg_dis = EngineConfig(quality_gate_mode="DISABLED")
    eval_dis = QualityGate.evaluate(metrics, config=cfg_dis)
    assert eval_dis.verdict == "PASS"
