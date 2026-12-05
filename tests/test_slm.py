"""
tests/test_slm.py
Unit tests for the Local Edge SLM subsystem (engine/slm/).
Tests SLMConfig, prompt templates, tier auto-detection, model discovery,
mask token preservation, and graceful fallback to rule-based adapters.
"""

import os
import sys
import pytest

repo_root = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if repo_root not in sys.path:
    sys.path.insert(0, repo_root)

from engine.config import EngineConfig
from engine.slm import SLMConfig, SLMEngine, build_rewrite_prompt
from engine.naturalizer import HumanizerEngine


def test_slm_config_defaults():
    cfg = SLMConfig()
    assert cfg.n_ctx == 2048
    assert cfg.temperature == 0.45
    assert cfg.fallback_to_rules is True
    assert cfg.verify_mask_integrity is True
    assert cfg.model_tier == "auto"


def test_tier_auto_detection():
    # Standard Edition candidates (Sub-1B)
    assert SLMEngine.detect_model_tier("qwen2.5-0.5b-instruct-q4_k_m.gguf") == "standard"
    assert SLMEngine.detect_model_tier("Qwen3-0.6B-Instruct-Q4_K_M.gguf") == "standard"
    assert SLMEngine.detect_model_tier("qwen3.5-0.8b-q4_k_m.gguf") == "standard"

    # Pro Edition candidates (1.5B–2B+)
    assert SLMEngine.detect_model_tier("qwen2.5-1.5b-instruct-q4_k_m.gguf") == "pro"
    assert SLMEngine.detect_model_tier("qwen3-1.7b-instruct-q4_k_m.gguf") == "pro"
    assert SLMEngine.detect_model_tier("gemma-4-e2b-q4_k_m.gguf") == "pro"
    assert SLMEngine.detect_model_tier("llama-3.2-3b-instruct-q4_k_m.gguf") == "pro"


def test_prompt_generation_arabic():
    sample_ar = "تعتبر هذه المنهجية حجر الزاوية في __CITE_TOKEN_001__ ووفق القانون __LEGAL_TOKEN_001__."

    # Academic segment
    prompt_acad = build_rewrite_prompt(sample_ar, segment="academic", language="ar", tier="pro")
    assert "<|im_start|>system" in prompt_acad
    assert "__CITE_TOKEN_001__" in prompt_acad
    assert "__LEGAL_TOKEN_001__" in prompt_acad
    assert "أكاديمي" in prompt_acad

    # Business segment
    prompt_biz = build_rewrite_prompt(sample_ar, segment="business", language="ar", tier="standard")
    assert "إداري" in prompt_biz or "تنفيذي" in prompt_biz


def test_prompt_generation_english():
    sample_en = "We must delve into strategic operations __CITE_TOKEN_001__ at https://company.org."

    prompt_en = build_rewrite_prompt(sample_en, segment="marketing", language="en", tier="standard")
    assert "<|im_start|>system" in prompt_en
    assert "__CITE_TOKEN_001__" in prompt_en
    assert "Persuasive" in prompt_en or "engaging" in prompt_en


def test_model_discovery_graceful():
    # Should safely return a list without throwing exceptions
    discovered = SLMEngine.discover_models()
    assert isinstance(discovered, list)


def test_slm_engine_fallback_behavior():
    eng = SLMEngine()
    # When no model is loaded, engine should fallback to Phase 1 rules seamlessly
    sample = "في عالم اليوم المتسارع، يلعب الذكاء الاصطناعي دوراً محورياً __CITE_TOKEN_001__."
    cfg = SLMConfig(fallback_to_rules=True)

    result = eng.rewrite(sample, segment="academic", language="ar", config=cfg)

    # Masks preserved
    assert "__CITE_TOKEN_001__" in result
    # Slop cleaned via fallback
    assert "في عالم اليوم المتسارع" not in result


def test_humanizer_engine_with_slm_toggle():
    sample = (
        "In our research __CITE_TOKEN_001__, we delve into organizational culture "
        "and statutory framework __LEGAL_TOKEN_001__."
    )
    cfg = EngineConfig.academic()
    cfg.enable_local_slm = True  # Enable SLM layer
    cfg.enable_neural_optimization = False

    out_text, metrics = HumanizerEngine.humanize_text_with_metrics(sample, config=cfg)

    # Masks preserved
    assert "__CITE_TOKEN_001__" in out_text
    assert "__LEGAL_TOKEN_001__" in out_text
    # Slop removed
    assert "delve into" not in out_text
    assert metrics.verdict == "PASS"


def test_model_info():
    eng = SLMEngine()
    info = eng.get_model_info()
    assert "has_runtime" in info
    assert "is_loaded" in info
    assert "model_tier" in info
