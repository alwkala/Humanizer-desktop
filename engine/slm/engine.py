"""
engine/slm/engine.py
Unified Local Edge SLM inference engine with model auto-discovery,
tier calibration (Standard Sub-1B vs Pro 1.5B+), and seamless fallback.
"""

import os
import re
import glob
from typing import Optional, Dict, Any, List
from .config import SLMConfig
from .base import BaseModelInference
from .prompts import build_rewrite_prompt

try:
    from llama_cpp import Llama  # type: ignore
    HAS_LLAMA_CPP = True
except (ImportError, Exception):
    HAS_LLAMA_CPP = False
    Llama = None


class SLMEngine(BaseModelInference):
    """
    Local Edge SLM inference orchestrator.
    Manages GGUF model lifecycle, prompt synthesis, and token mask integrity.
    """

    _instance: Optional["SLMEngine"] = None

    def __init__(self, default_config: Optional[SLMConfig] = None):
        self.config = default_config or SLMConfig()
        self._llm: Optional[Any] = None
        self._loaded_model_path: Optional[str] = None
        self._active_tier: str = "standard"

    @classmethod
    def get_instance(cls) -> "SLMEngine":
        """Singleton accessor for engine instance."""
        if cls._instance is None:
            cls._instance = cls()
        return cls._instance

    @staticmethod
    def discover_models(search_dirs: Optional[List[str]] = None) -> List[str]:
        """
        Discovers all available GGUF model files across search paths,
        including local project directories and user LM Studio libraries.
        """
        dirs_to_check = search_dirs or [
            "models",
            os.path.expandvars(r"%LOCALAPPDATA%\Humanizer\models"),
            os.path.expanduser("~/.lmstudio/models"),
            os.path.expanduser("~/.cache/lm-studio/models")
        ]

        found_models: List[str] = []
        for d in dirs_to_check:
            expanded = os.path.expanduser(os.path.expandvars(d))
            if os.path.exists(expanded):
                # Search recursively for .gguf files
                matches = glob.glob(os.path.join(expanded, "**/*.gguf"), recursive=True)
                found_models.extend(matches)

        return sorted(list(set(found_models)))

    @staticmethod
    def detect_model_tier(model_path: str) -> str:
        """
        Infers model tier (Standard vs Pro) based on filename or parameter count.
        Sub-1B (0.5B, 0.6B, 0.8B) -> 'standard'
        1.5B–2B+ (1.5B, 1.7B, 2B, 3B, E2B) -> 'pro'
        """
        lower = os.path.basename(model_path).lower()
        if any(tag in lower for tag in ["0.5b", "0.6b", "0.8b", "sub-1b"]):
            return "standard"
        elif any(tag in lower for tag in ["1.5b", "1.7b", "2b", "3b", "4b", "e2b", "gemma-4"]):
            return "pro"
        
        # Check by file size (if < 700MB -> standard, else pro)
        try:
            size_mb = os.path.getsize(model_path) / (1024 * 1024)
            return "standard" if size_mb < 700 else "pro"
        except Exception:
            return "standard"

    def is_available(self) -> bool:
        """Returns True if llama-cpp runtime is installed and a model is loaded."""
        return HAS_LLAMA_CPP and self._llm is not None

    def load_model(self, config: Optional[SLMConfig] = None) -> bool:
        """Loads the GGUF model into memory."""
        cfg = config or self.config

        if not HAS_LLAMA_CPP:
            return False

        # 1. Determine model path
        target_path = cfg.model_path
        if not target_path or not os.path.exists(target_path):
            discovered = self.discover_models(cfg.search_directories)
            if discovered:
                # Prioritize Qwen3-0.6B as official default baseline
                qwen3_matches = [m for m in discovered if "qwen3-0.6b" in os.path.basename(m).lower()]
                target_path = qwen3_matches[0] if qwen3_matches else discovered[0]

        if not target_path or not os.path.exists(target_path):
            return False

        try:
            self.unload()
            n_threads = cfg.n_threads or max(1, os.cpu_count() or 4)

            self._llm = Llama(
                model_path=target_path,
                n_ctx=cfg.n_ctx,
                n_threads=n_threads,
                n_gpu_layers=cfg.n_gpu_layers,
                verbose=False
            )
            self._loaded_model_path = target_path

            # Auto-detect tier or use configured tier
            if cfg.model_tier != "auto":
                self._active_tier = cfg.model_tier
            else:
                self._active_tier = self.detect_model_tier(target_path)

            return True
        except Exception:
            self._llm = None
            self._loaded_model_path = None
            return False

    def rewrite(
        self,
        text: str,
        segment: str = "universal",
        language: str = "ar",
        config: Optional[SLMConfig] = None
    ) -> str:
        """
        Executes constrained neural rewriting with strict mask token preservation.
        Falls back seamlessly to Phase 1 rule adapters if SLM is unavailable.
        """
        if not text or not text.strip():
            return text

        cfg = config or self.config

        # If model is loaded, execute neural inference
        if self.is_available() and self._llm is not None:
            try:
                # 1. Build segment and tier-calibrated prompt
                prompt = build_rewrite_prompt(
                    text=text,
                    segment=segment,
                    language=language,
                    tier=self._active_tier
                )

                # 2. Run local inference
                response = self._llm(
                    prompt,
                    max_tokens=cfg.max_tokens,
                    temperature=cfg.temperature,
                    top_p=cfg.top_p,
                    repeat_penalty=cfg.repeat_penalty,
                    stop=[
                        "<|im_end|>",
                        "<|endoftext|>",
                        "\n\nالشرح:",
                        "\nالشرح:",
                        "\n\nالتوضيح:",
                        "\nالتوضيح:",
                        "\n\nملاحظة:",
                        "\n\nExplanation:",
                        "\n\n\n"
                    ]
                )

                output = response["choices"][0]["text"].strip()

                # Clean reasoning think blocks if present (Qwen3 / DeepSeek reasoning models)
                if "</think>" in output:
                    output = output.split("</think>", 1)[1].strip()

                # Clean potential residual assistant artifacts
                output = re.sub(r"^<\|im_start\|>assistant\s*", "", output)
                output = re.sub(r"<\|im_end\|>$", "", output).strip()

                # Clean common Arabic & English model introductory chatter
                preamble_patterns = [
                    r"^(?:النص\s*(?:المراد\s*تحسينه|المُعاد\s*صياغته|المعاد\s*صياغته|المحسّن|المُحسّم|المحسن|بعد\s*التحسين|الجديد)?\s*[:：]\s*)",
                    r"^(?:إليك\s*(?:النص|الصياغة|إعادة\s*الصياغة)\s*(?:المقترحة|المعدلة|الجديدة)?\s*[:：]\s*)",
                    r"^(?:Here\s+is\s+the\s+(?:rewritten|improved|naturalized)\s+text\s*[:：]\s*)",
                ]
                for pat in preamble_patterns:
                    output = re.sub(pat, "", output, flags=re.IGNORECASE).strip()

                # Truncate trailing explanations if model generated them despite stop tokens
                for cutoff in ["\n\nالشرح:", "\nالشرح:", "\n\nالتوضيح:", "\n\nملاحظة:", "\n\nExplanation:"]:
                    if cutoff in output:
                        output = output.split(cutoff, 1)[0].strip()

                # Clean surrounding or internal bold markdown (e.g. **text**) if not in source
                if "**" not in text:
                    output = re.sub(r"\*\*(.*?)\*\*", r"\1", output).replace("**", "").strip()

                # Strip outer quotation marks if the model wrapped the entire output in quotes
                if (output.startswith('"') and output.endswith('"')) or (output.startswith('«') and output.endswith('»')):
                    output = output[1:-1].strip()

                # Re-attach leading mask token if dropped by the model
                leading_mask = re.match(r"^(__[A-Z]+_TOKEN_\d+__\s*)", text)
                if leading_mask:
                    token_str = leading_mask.group(1)
                    if token_str.strip() not in output:
                        output = token_str + output

                # 3. Mask integrity check
                if cfg.verify_mask_integrity:
                    required_masks = re.findall(r"__[A-Z]+_TOKEN_\d+__", text)
                    for mask in required_masks:
                        if mask not in output:
                            # If model dropped an internal mask token, abort to avoid corrupting citations
                            return text

                if output and len(output.split()) >= max(3, int(len(text.split()) * 0.4)):
                    return output
            except Exception:
                pass

        # Fallback to Phase 1 rule-based transformation
        if cfg.fallback_to_rules:
            from ..adapters.router import LanguageRouter
            from ..config import EngineConfig
            engine_cfg = EngineConfig.universal()
            return LanguageRouter.route_and_transform(text, config=engine_cfg, profile=segment)

        return text

    def get_model_info(self) -> Dict[str, Any]:
        """Returns details about the active SLM model."""
        return {
            "has_runtime": HAS_LLAMA_CPP,
            "is_loaded": self.is_available(),
            "model_path": self._loaded_model_path,
            "model_tier": self._active_tier,
            "model_name": os.path.basename(self._loaded_model_path) if self._loaded_model_path else None
        }

    def unload(self) -> None:
        """Unloads model weights from memory."""
        if self._llm is not None:
            del self._llm
            self._llm = None
        self._loaded_model_path = None
