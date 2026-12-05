"""
engine/slm/config.py
Configuration schema for Local Edge SLM (Small Language Model) inference.
Supports automatic discovery, context window sizing, tier calibration, and fallback.
"""

from dataclasses import dataclass, field
from typing import Optional, List


@dataclass
class SLMConfig:
    """Configuration for local GGUF neural inference."""
    # Model location
    model_path: Optional[str] = None          # Explicit path to .gguf model file
    model_tier: str = "auto"                  # "auto", "standard" (sub-1B), "pro" (1.5B–2B+)
    
    # Runtime resources
    n_ctx: int = 2048                         # Context window length
    n_threads: Optional[int] = None           # CPU threads (None = auto-detect CPU cores)
    n_gpu_layers: int = 0                     # Offload layers to GPU if available (0 = pure CPU)
    
    # Sampling parameters
    temperature: float = 0.45                 # Balanced temperature for natural variety without repetition
    top_p: float = 0.90                       # Nucleus sampling
    top_k: int = 40
    repeat_penalty: float = 1.18              # Penalize repetitive phrases and AI loops
    max_tokens: int = 1024                    # Max generation tokens per paragraph
    
    # Behavioral toggles
    enable_neural_slm: bool = True            # Master toggle for neural SLM
    fallback_to_rules: bool = True            # Gracefully fallback to Phase 1 rules if model absent
    verify_mask_integrity: bool = True        # Validate that all __...__ tokens survived rewriting
    
    # Search directories for auto-discovery
    search_directories: List[str] = field(default_factory=lambda: [
        "models",
        r"%LOCALAPPDATA%\Humanizer\models",
        r"~/.lmstudio/models",
        r"~/.cache/lm-studio/models"
    ])
