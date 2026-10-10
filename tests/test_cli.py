"""
tests/test_cli.py
Unit tests for the standalone CLI interface.
"""

import os
import sys
import json
import pytest
from io import StringIO
import docx

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.cli import main


def test_cli_help(capsys):
    with pytest.raises(SystemExit) as exc:
        main(["--help"])
    assert exc.value.code == 0
    captured = capsys.readouterr()
    assert "Humanizer Desktop" in captured.out
    assert "--preset" in captured.out


def test_cli_analyze_text(capsys):
    text = "In today's fast-paced world, we must delve into the multifaceted tapestry of leadership."
    code = main(["-a", text, "--quiet"])
    assert code == 0
    captured = capsys.readouterr()
    assert "TRANSFORMATION METRICS SUMMARY" in captured.out
    assert "Slop Detected:" in captured.out


def test_cli_analyze_json(capsys):
    text = "Strategic management aligns organizational talent with business goals."
    code = main(["-a", text, "--json"])
    assert code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert "burstiness_score" in data
    assert "word_count" in data
    assert data["word_count"] > 5


def test_cli_transform_text(capsys):
    text = (
        "According to research (Armstrong and Taylor, 2020), HR strategy is vital. "
        "In today's fast-paced world, leaders must delve into team dynamics."
    )
    code = main(["-t", text, "--preset", "universal", "--quiet"])
    assert code == 0
    captured = capsys.readouterr()
    assert "(Armstrong and Taylor, 2020)" in captured.out
    assert "delve into" not in captured.out


def test_cli_transform_json(capsys):
    text = "We must delve into this tapestry."
    code = main(["-t", text, "--json"])
    assert code == 0
    captured = capsys.readouterr()
    data = json.loads(captured.out)
    assert data["success"] is True
    assert "delve" not in data["transformed_text"]
    assert "metrics" in data


def test_cli_docx_roundtrip(tmp_path, capsys):
    # Create temporary docx
    doc_path = str(tmp_path / "sample_input.docx")
    out_path = str(tmp_path / "sample_output.docx")

    doc = docx.Document()
    doc.add_heading("Executive Summary", level=1)
    doc.add_paragraph("In today's fast-paced world, organizations must delve into strategic alignment (Porter, 2018).")
    doc.save(doc_path)

    code = main([doc_path, "-o", out_path, "--quiet"])
    assert code == 0
    assert os.path.exists(out_path)

    # Verify content in generated docx
    res_doc = docx.Document(out_path)
    paras = [p.text for p in res_doc.paragraphs if p.text.strip()]
    assert len(paras) == 2
    assert "(Porter, 2018)" in paras[1]
    assert "delve into" not in paras[1]
