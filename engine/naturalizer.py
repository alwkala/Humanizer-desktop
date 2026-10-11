"""
engine/naturalizer.py
Core transformation orchestrator implementing HumanizerEngineProtocol
with 100% toggle control across all NLP layers.
"""

import os
import re
from typing import Tuple, Optional, Callable, Dict, Any
from .config import EngineConfig
from .citation_masker import CitationMasker
from .text_metrics import TextMetricsEngine, TextMetricsModel
from .quality_gate import QualityGate
from .docx_processor import DocxProcessor, EngineProgress, TransformationResult
from .adapters.router import LanguageRouter

try:
    import texthumanize
    HAS_TEXTHUMANIZE = True
except (ImportError, Exception):
    HAS_TEXTHUMANIZE = False


class HumanizerEngine:
    """Enterprise text naturalization and AI detection bypass engine."""

    @classmethod
    def get_neural_engine(cls):
        return texthumanize if HAS_TEXTHUMANIZE else None

    def __init__(self, default_config: Optional[EngineConfig] = None):
        self.default_config = default_config or EngineConfig.universal()

    @classmethod
    def humanize_text(
        cls,
        text: str,
        target_score: float = 0.15,
        profile: str = "universal",
        protect_citations: bool = True,
        config: Optional[EngineConfig] = None,
        cancel_token: Optional[Callable[[], bool]] = None
    ) -> str:
        """
        Conforms to HumanizerEngineProtocol returning transformed str.
        Supports any text: single sentence, chat conversation, email, or research paper.
        """
        final_text, _ = cls.humanize_text_with_metrics(
            text=text,
            target_score=target_score,
            profile=profile,
            protect_citations=protect_citations,
            config=config,
            cancel_token=cancel_token
        )
        return final_text

    @classmethod
    def humanize_text_with_metrics(
        cls,
        text: str,
        target_score: float = 0.15,
        profile: str = "universal",
        protect_citations: bool = True,
        config: Optional[EngineConfig] = None,
        cancel_token: Optional[Callable[[], bool]] = None,
        session_tracker: Optional[object] = None
    ) -> Tuple[str, TextMetricsModel]:
        """
        Full transformation pipeline returning both transformed text and detailed metrics.
        Supports cross-chunk DiscourseSessionTracker for document-wide connector memory.
        """
        if config is not None:
            cfg = config
        else:
            profile_lower = profile.lower()
            if profile_lower == "conversational":
                cfg = EngineConfig.conversational()
            elif profile_lower == "academic":
                cfg = EngineConfig.academic()
            elif profile_lower == "business":
                cfg = EngineConfig.business()
            elif profile_lower == "marketing":
                cfg = EngineConfig.marketing()
            elif profile_lower.startswith("student"):
                cfg = EngineConfig.student_simulation()
            else:
                cfg = EngineConfig.universal()

            cfg.enable_citation_masking = protect_citations

        if not text or not text.strip():
            metrics = TextMetricsEngine.analyze("")
            return text, metrics

        if cancel_token and cancel_token():
            metrics = TextMetricsEngine.analyze(text)
            return text, metrics

        # 1. Masking Layer (Protects citations, statutes, URLs, code, and dialogue tags)
        masked_text, mask_map = CitationMasker.mask(text, config=cfg)
        transformed = masked_text

        # 2. Local Neural Edge SLM Layer (Optional Phase 2 Neural Pass)
        profile_to_use = getattr(cfg, "profile", profile) or profile
        if getattr(cfg, "enable_local_slm", False):
            try:
                from .slm import SLMEngine, SLMConfig
                slm_eng = SLMEngine.get_instance()
                if cfg.slm_model_path and not slm_eng.is_available():
                    slm_cfg = SLMConfig(
                        model_path=cfg.slm_model_path,
                        model_tier=cfg.slm_model_tier
                    )
                    slm_eng.load_model(slm_cfg)

                det_lang = LanguageRouter.detect_language(transformed)
                slm_candidate = slm_eng.rewrite(
                    text=transformed,
                    segment=profile_to_use,
                    language=det_lang
                )
                if CitationMasker.tokens_intact(slm_candidate, mask_map):
                    transformed = slm_candidate
            except Exception:
                pass

        # 3. Modular Bilingual Adaptive Transformation Layer (Arabic, English, Mixed)
        routed_candidate = LanguageRouter.route_and_transform(
            text=transformed,
            config=cfg,
            profile=profile_to_use,
            target_score=target_score,
            tracker=session_tracker
        )
        if CitationMasker.tokens_intact(routed_candidate, mask_map):
            transformed = routed_candidate

        # 4. Optional Human Flaw Injection (Off by default)
        if cfg.inject_human_flaws and cfg.flaw_intensity > 0.0:
            transformed = cls._inject_human_flaws(transformed, intensity=cfg.flaw_intensity)

        # 4. Unmasking Layer (Guaranteed 100% preservation of all protected entities)
        final_text = CitationMasker.unmask(transformed, mask_map)

        # 5. Metrics & QualityGate Calibration
        metrics = TextMetricsEngine.analyze(final_text)
        metrics = QualityGate.evaluate(metrics, config=cfg)

        return final_text, metrics

    @classmethod
    def humanize_docx(
        cls,
        input_docx: str,
        output_docx: str,
        target_score: float = 0.15,
        profile: str = "universal",
        protect_citations: bool = True,
        config: Optional[EngineConfig] = None,
        progress_callback: Optional[Callable[[EngineProgress], None]] = None,
        cancel_token: Optional[Callable[[], bool]] = None
    ) -> TransformationResult:
        """Processes an entire docx document conforming to HumanizerEngineProtocol."""
        if config is not None:
            cfg = config
        else:
            profile_lower = profile.lower()
            if profile_lower == "conversational":
                cfg = EngineConfig.conversational()
            elif profile_lower == "academic":
                cfg = EngineConfig.academic()
            elif profile_lower == "business":
                cfg = EngineConfig.business()
            elif profile_lower == "marketing":
                cfg = EngineConfig.marketing()
            elif profile_lower.startswith("student"):
                cfg = EngineConfig.student_simulation()
            else:
                cfg = EngineConfig.universal()
            cfg.enable_citation_masking = protect_citations

        from .discourse_tracker import DiscourseSessionTracker
        doc_tracker = DiscourseSessionTracker()

        def para_transform(p_text: str) -> str:
            out_t, _ = cls.humanize_text_with_metrics(
                text=p_text,
                config=cfg,
                cancel_token=cancel_token,
                session_tracker=doc_tracker
            )
            return out_t

        result = DocxProcessor.process_docx(
            input_docx=input_docx,
            output_docx=output_docx,
            transform_func=para_transform,
            config=cfg,
            cancel_token=cancel_token,
            progress_callback=progress_callback
        )

        # Attach final document metrics if successful
        if result.success and os.path.exists(output_docx):
            try:
                import docx
                doc = docx.Document(output_docx)
                full_text = "\n\n".join([p.text for p in doc.paragraphs if p.text.strip()])
                metrics = TextMetricsEngine.analyze(full_text)
                result.burstiness_score = metrics.burstiness_score
                result.final_ai_score = metrics.ai_detector_score
            except Exception:
                pass

        return result

    @classmethod
    def analyze_metrics(cls, text: str) -> Dict[str, Any]:
        """Exposes standard metrics dictionary."""
        metrics = TextMetricsEngine.analyze(text)
        return {
            "word_count": metrics.word_count,
            "sentence_count": metrics.sentence_count,
            "burstiness_score": metrics.burstiness_score,
            "lexical_diversity_ttr": metrics.lexical_diversity_ttr,
            "ai_detector_verdict": metrics.ai_detector_verdict,
            "ai_detector_score": metrics.ai_detector_score,
            "is_ai_slop_clean": metrics.is_ai_slop_clean,
            "detected_ai_slop_terms": metrics.detected_ai_slop_terms
        }

    @staticmethod
    def _sculpt_burstiness(text: str) -> str:
        """Modulates sentence length distributions to break monotonic AI rhythm."""
        sentences = re.split(r"(?<=[.!?؟])\s+", text)
        if len(sentences) < 2:
            return text

        result = []
        for s in sentences:
            words = s.split()
            if len(words) >= 20 and (", " in s or "، " in s):
                if "، " in s:
                    parts = s.split("، ", 1)
                    result.append(parts[0] + ".")
                    result.append(parts[1])
                elif ", " in s:
                    parts = s.split(", ", 1)
                    result.append(parts[0] + ".")
                    result.append(parts[1].capitalize())
            else:
                result.append(s)

        return " ".join(result)

    @staticmethod
    def _inject_human_flaws(text: str, intensity: float) -> str:
        """Injects occasional subtle natural human slips when simulating student work."""
        sentences = re.split(r"(?<=[.!?])\s+", text)
        out_sentences = []

        step = max(3, int(10 / max(0.1, intensity)))
        for idx, s in enumerate(sentences):
            if idx > 0 and idx % step == 0:
                if ", and " in s:
                    s = s.replace(", and ", " and ", 1)
                elif " Moreover, " in s:
                    s = s.replace(" Moreover, ", " Also, ", 1)
                elif " Furthermore, " in s:
                    s = s.replace(" Furthermore, ", " In addition, ", 1)
            out_sentences.append(s)

        return " ".join(out_sentences)
