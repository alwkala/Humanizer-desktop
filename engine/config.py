"""
engine/config.py
Granular configuration and toggle registry for HumanizerEngine and QualityGate.
Provides 100% toggleability across every layer to give maximum control to UI and users.
"""

from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class EngineConfig:
    """
    Granular configuration for HumanizerEngine, DocxProcessor, and QualityGate.
    Every transformation layer is individually toggleable.
    """
    # 1. Masking & Protection Toggles
    enable_citation_masking: bool = True     # Harvard / APA style citations (Author, Year)
    enable_legal_masking: bool = True        # Statutory laws, decrees, and commercial codes
    enable_code_masking: bool = True         # Inline code and markdown code blocks (`...`, ```...```)
    enable_url_masking: bool = True          # URLs and email addresses
    enable_dialogue_protection: bool = True  # Dialogue speaker tags (e.g. "Alice:", "User:")
    enable_quote_masking: bool = False       # Quoted text ("...", '...', «...», “...”) (Off by default)
    enable_number_masking: bool = False      # Numeric quantities and percentages (Off by default)

    # 2. Cleansing & Naturalization Toggles
    enable_ai_slop_cleansing: bool = True    # Replaces banned AI hallmarks (delve, tapestry, etc.)
    enable_burstiness_sculpting: bool = True # Adjusts sentence cadence and rhythm variance
    target_burstiness: float = 0.50          # Target standard deviation / mean sentence length
    enable_neural_optimization: bool = True  # Adversarial neural reweighting via texthumanize

    # 3. Authentic Flaw Injection Layer (Optional - Off by default)
    inject_human_flaws: bool = False         # Simulates human/ESL imperfections
    flaw_intensity: float = 0.0              # 0.0 (none) to 1.0 (heavy)
    student_tier: Optional[str] = None       # "WEAK", "AVERAGE", "EXCELLENT" (if in simulation mode)

    # 4. Document & Paragraph Processing
    min_paragraph_words: int = 1             # Process paragraphs with >= min_words (1 means any text)
    preserve_empty_lines: bool = True        # Keep line breaks and whitespace formatting intact

    # 5. Quality Gate Evaluation
    enable_quality_gate: bool = True         # Run QualityGate evaluation
    quality_gate_mode: str = "UNIVERSAL"     # "UNIVERSAL", "STUDENT_SIMULATION", "METRICS_ONLY", "DISABLED"
    target_word_range: Optional[Tuple[int, int]] = None  # None for unconstrained length

    # 6. Profile & Segment Tag
    profile: str = "universal"               # "universal", "academic", "business", "marketing", "conversational", "student_simulation"

    # 7. Local Edge SLM Toggles (Phase 2)
    enable_local_slm: bool = False           # Toggles local neural SLM rewriting (Qwen/Gemma)
    slm_model_path: Optional[str] = None     # Explicit path to .gguf model file
    slm_model_tier: str = "auto"             # "auto", "standard", "pro"

    # -------------------------------------------------------------------------
    # Factory Presets for Instant UI and CLI Switching
    # -------------------------------------------------------------------------
    @classmethod
    def universal(cls) -> "EngineConfig":
        """Default pure universal preset for any text: chat, article, email, memo."""
        return cls(
            profile="universal",
            quality_gate_mode="UNIVERSAL",
            inject_human_flaws=False,
            min_paragraph_words=1
        )

    @classmethod
    def conversational(cls) -> "EngineConfig":
        """Optimized for chat logs, interviews, dialogues, and emails."""
        return cls(
            profile="conversational",
            quality_gate_mode="UNIVERSAL",
            enable_dialogue_protection=True,
            enable_citation_masking=False,
            enable_legal_masking=False,
            min_paragraph_words=1
        )

    @classmethod
    def academic(cls) -> "EngineConfig":
        """Optimized for research papers, thesis chapters, literature reviews."""
        return cls(
            profile="academic",
            quality_gate_mode="UNIVERSAL",
            enable_citation_masking=True,
            enable_legal_masking=True,
            enable_quote_masking=True,
            enable_ai_slop_cleansing=True,
            enable_burstiness_sculpting=True
        )

    @classmethod
    def business(cls) -> "EngineConfig":
        """Optimized for executive communications, proposals, reports."""
        return cls(
            profile="business",
            quality_gate_mode="UNIVERSAL",
            enable_citation_masking=True,
            enable_ai_slop_cleansing=True,
            enable_burstiness_sculpting=True,
            target_burstiness=0.52
        )

    @classmethod
    def marketing(cls) -> "EngineConfig":
        """Optimized for persuasive copy, brand content, and social media."""
        return cls(
            profile="marketing",
            quality_gate_mode="UNIVERSAL",
            enable_citation_masking=False,
            enable_ai_slop_cleansing=True,
            enable_burstiness_sculpting=True,
            target_burstiness=0.58
        )

    @classmethod
    def student_simulation(
        cls, tier: str = "AVERAGE", word_range: Tuple[int, int] = (1500, 2500)
    ) -> "EngineConfig":
        """Specialized preset for grading calibration datasets with error budgets."""
        tier_upper = tier.upper()
        intensity = 0.5 if tier_upper == "AVERAGE" else (0.8 if tier_upper == "WEAK" else 0.1)
        return cls(
            profile="student_simulation",
            quality_gate_mode="STUDENT_SIMULATION",
            inject_human_flaws=True,
            flaw_intensity=intensity,
            student_tier=tier_upper,
            target_word_range=word_range
        )

    @classmethod
    def metrics_only(cls) -> "EngineConfig":
        """Runs transformation and outputs metrics without pass/fail blocking."""
        return cls(
            profile="metrics_only",
            quality_gate_mode="METRICS_ONLY"
        )

