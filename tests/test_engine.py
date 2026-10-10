"""
tests/test_engine.py
Comprehensive standalone test suite for Humanizer Core Engine.
Tests CitationMasker, TextMetricsEngine, QualityGate, HumanizerEngine, and DocxProcessor.
"""

import os
import sys
import tempfile
import pytest
import docx

# Add repository root to sys.path
repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.citation_masker import CitationMasker
from engine.text_metrics import TextMetricsEngine, TextMetricsModel
from engine.quality_gate import QualityGate
from engine.docx_processor import DocxProcessor, TransformationResult
from engine.naturalizer import HumanizerEngine


def test_citation_masker():
    sample = (
        "According to modern frameworks (Armstrong and Taylor, 2020, p. 45), HR must align with strategy. "
        "Furthermore, under Federal Labor Law No. 14/2020, workers are entitled to 30 days of leave."
    )
    masked, mask_map = CitationMasker.mask(sample)
    assert "__CITE_TOKEN_001__" in masked
    assert "__LEGAL_TOKEN_001__" in masked
    assert "(Armstrong and Taylor, 2020, p. 45)" not in masked

    unmasked = CitationMasker.unmask(masked, mask_map)
    assert unmasked == sample
    assert "(Armstrong and Taylor, 2020, p. 45)" in unmasked
    assert "Federal Labor Law No. 14/2020" in unmasked


def test_text_metrics_basic():
    sample = (
        "Human Resource Management is essential for modern organizations. "
        "It connects daily employee operations with strategic executive priorities. "
        "Without proper oversight, organizations experience high turnover and decreased morale."
    )
    metrics = TextMetricsEngine.analyze(sample)
    assert metrics.word_count > 20
    assert metrics.sentence_count == 3
    assert metrics.burstiness_score >= 0.0
    assert metrics.lexical_diversity_ttr > 0.5
    assert metrics.is_ai_slop_clean is True


def test_ai_slop_detection():
    dirty_text = "In today's fast-paced world, we must delve into the multifaceted tapestry of leadership."
    metrics = TextMetricsEngine.analyze(dirty_text)
    assert metrics.is_ai_slop_clean is False
    assert len(metrics.detected_ai_slop_terms) >= 3


def test_humanizer_engine_text():
    sample = (
        "In our HRM course, we learned that Strategic Human Resource Management connects workers with executive goals (Noe et al., 2021). "
        "When hiring reflects executive strategy, vertical fit is achieved."
    )
    result = HumanizerEngine.humanize_text(sample, target_score=0.20, protect_citations=True)
    assert len(result) > 20
    assert "(Noe et al., 2021)" in result


def test_quality_gate_evaluation():
    sample = (
        "Global Financial Services operates across multiple international branches. "
        "The HR department manages recruitment, compensation, and talent development. "
        "Workers receive comprehensive training to support modern banking applications."
    )
    metrics = TextMetricsEngine.analyze(sample)
    metrics.ai_detector_verdict = "human"
    metrics.ai_detector_score = 0.08  # Calibrated verified human score
    metrics.burstiness_score = 0.45
    evaluated = QualityGate.evaluate(metrics, target_level="AVERAGE", target_word_range=(10, 50))
    assert evaluated.verdict in ["PASS", "ADJUST"]
    assert evaluated.compliance_status is True


def test_docx_processor_roundtrip():
    with tempfile.TemporaryDirectory() as tmpdir:
        input_docx = os.path.join(tmpdir, "input.docx")
        output_docx = os.path.join(tmpdir, "output.docx")

        # Create input docx with eligible paragraph
        doc = docx.Document()
        doc.add_heading("1. Strategic Overview", level=1)
        doc.add_paragraph(
            "Managing large financial institutions requires specialized talent and structured workforce planning (Armstrong, 2020). "
            "Branch tellers and customer service teams must deliver high-quality client care under competitive banking pressures."
        )
        doc.save(input_docx)

        # Process docx
        progress_events = []
        result = DocxProcessor.process_docx(
            input_docx=input_docx,
            output_docx=output_docx,
            transform_func=lambda text: text + " [Verified]",
            progress_callback=lambda p: progress_events.append(p.percentage)
        )

        assert result.success is True
        assert os.path.exists(output_docx)
        assert len(progress_events) > 0
        assert 100 in progress_events

        # Verify output content
        res_doc = docx.Document(output_docx)
        full_text = "\n".join([p.text for p in res_doc.paragraphs])
        assert "1. Strategic Overview" in full_text
        assert "[Verified]" in full_text
        assert "(Armstrong, 2020)" in full_text


def test_docx_processor_cancellation():
    with tempfile.TemporaryDirectory() as tmpdir:
        input_docx = os.path.join(tmpdir, "input.docx")
        output_docx = os.path.join(tmpdir, "output.docx")

        doc = docx.Document()
        doc.add_paragraph(
            "This is an eligible test paragraph with more than twelve words designed for cancellation testing purposes."
        )
        doc.save(input_docx)

        result = DocxProcessor.process_docx(
            input_docx=input_docx,
            output_docx=output_docx,
            transform_func=lambda text: text,
            cancel_token=lambda: True  # Immediately cancel
        )

        assert result.success is False
        assert "cancelled" in result.error_message.lower()