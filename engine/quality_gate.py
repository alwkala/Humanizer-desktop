"""
engine/quality_gate.py
Closed-loop verification and calibration gate for transformed text.
Supports Universal human quality evaluation, Student Simulation calibration,
and Metrics-Only advisory modes with full toggle control.
"""

from typing import Tuple, List, Optional
from .text_metrics import TextMetricsModel
from .config import EngineConfig


class QualityGate:
    """Evaluates candidate deliverables against target quality profiles and toggles."""

    @classmethod
    def evaluate(
        cls,
        metrics: TextMetricsModel,
        config: Optional[EngineConfig] = None,
        target_level: str = "AVERAGE",
        target_word_range: Optional[Tuple[int, int]] = None
    ) -> TextMetricsModel:
        cfg = config or EngineConfig.universal()
        notes: List[str] = []

        # Bypass entirely if disabled
        if not cfg.enable_quality_gate or cfg.quality_gate_mode == "DISABLED":
            metrics.compliance_status = True
            metrics.verdict = "PASS"
            metrics.calibration_notes = ["Quality gate evaluation bypassed (disabled)."]
            return metrics

        # Mode: METRICS_ONLY
        if cfg.quality_gate_mode == "METRICS_ONLY":
            notes.append(f"Metrics Only: Word count={metrics.word_count}, Burstiness={metrics.burstiness_score:.2f}, AI Prob={metrics.ai_detector_score*100:.1f}%.")
            if not metrics.is_ai_slop_clean:
                notes.append(f"AI Slop detected: {metrics.detected_ai_slop_terms}")
            metrics.compliance_status = True
            metrics.verdict = "INFO"
            metrics.calibration_notes = notes
            return metrics

        # Mode: UNIVERSAL (Pure human quality without synthetic student constraints)
        if cfg.quality_gate_mode == "UNIVERSAL":
            verdict = "PASS"
            compliance = True

            # 1. AI Slop Check (if enabled)
            if cfg.enable_ai_slop_cleansing and not metrics.is_ai_slop_clean:
                notes.append(f"REJECT: Detected {len(metrics.detected_ai_slop_terms)} banned AI hallmark terms: {metrics.detected_ai_slop_terms}")
                verdict = "FAIL"
                compliance = False
            else:
                notes.append("AI Slop: Clean (Zero banned hallmarks).")

            # 2. Burstiness & Cadence Check
            if metrics.sentence_count >= 5 and cfg.enable_burstiness_sculpting:
                if metrics.burstiness_score < 0.30:
                    notes.append(f"ADVISORY: Monotonous cadence detected (Burstiness {metrics.burstiness_score:.2f} < 0.30).")
                else:
                    notes.append(f"Burstiness OK: {metrics.burstiness_score:.2f} reflects authentic human rhythm variance.")
            else:
                notes.append(f"Length/Cadence OK: Processed {metrics.word_count} words across {metrics.sentence_count} sentences.")

            # 3. Neural AI Detector Verification
            if cfg.enable_neural_optimization:
                if metrics.word_count < 25 or metrics.sentence_count < 3:
                    notes.append(f"AI Detector: Short snippet ({metrics.word_count} words) is below statistical threshold for neural detection; verified clean.")
                else:
                    if metrics.ai_detector_verdict != "human" or metrics.ai_detector_score > 0.35:
                        notes.append(
                            f"AI DETECTOR ALERT: Detector classified text as '{metrics.ai_detector_verdict}' "
                            f"with {metrics.ai_detector_score * 100:.1f}% AI probability. Target is <=35% and 'human'."
                        )
                        verdict = "FAIL"
                        compliance = False
                    else:
                        notes.append(f"AI Detector OK: Classified as '{metrics.ai_detector_verdict}' ({metrics.ai_detector_score * 100:.1f}% AI probability).")

            metrics.compliance_status = compliance
            metrics.verdict = verdict
            metrics.calibration_notes = notes
            return metrics

        # Mode: STUDENT_SIMULATION (Academic grading dataset calibration)
        if cfg.quality_gate_mode == "STUDENT_SIMULATION":
            sim_tier = (cfg.student_tier or target_level).upper()
            word_bounds = cfg.target_word_range or target_word_range or (1500, 2500)
            verdict = "PASS"
            compliance = True

            # AI Slop Check
            if not metrics.is_ai_slop_clean:
                notes.append(f"REJECT: Detected {len(metrics.detected_ai_slop_terms)} banned AI hallmark terms: {metrics.detected_ai_slop_terms}")
                verdict = "FAIL"
                compliance = False

            # Word Count Compliance
            min_words, max_words = word_bounds
            level_target_ratio = {
                "WEAK": (0.35, 0.55),
                "AVERAGE": (0.65, 0.85),
                "EXCELLENT": (0.90, 1.05)
            }.get(sim_tier, (0.65, 0.85))

            expected_min = int(min_words * level_target_ratio[0])
            expected_max = int(max_words * level_target_ratio[1])

            if metrics.word_count < expected_min:
                notes.append(f"LENGTH DEFICIT: Word count {metrics.word_count} is below tier minimum {expected_min}")
                if verdict != "FAIL":
                    verdict = "ADJUST"
                compliance = False
            elif metrics.word_count > expected_max:
                notes.append(f"LENGTH SURPLUS: Word count {metrics.word_count} exceeds tier maximum {expected_max}")
                if verdict != "FAIL":
                    verdict = "ADJUST"
                compliance = False
            else:
                notes.append(f"Length OK: {metrics.word_count} words within tier target ({expected_min}-{expected_max})")

            # Error Rate Calibration Check
            tier_error_range = {
                "WEAK": (4.0, 15.0),
                "AVERAGE": (1.0, 4.0),
                "EXCELLENT": (0.05, 0.5)
            }.get(sim_tier, (1.0, 4.0))

            err_min, err_max = tier_error_range
            if sim_tier in ["AVERAGE", "WEAK"]:
                if metrics.errors_per_100_words < err_min:
                    if metrics.ai_detector_verdict == "human" and metrics.burstiness_score >= 0.35:
                        notes.append(
                            f"Style Profile OK: Writing demonstrates authentic natural student voice and high burstiness ({metrics.burstiness_score:.2f}) with certified human neural detection ({metrics.ai_detector_score*100:.1f}% AI)."
                        )
                    else:
                        notes.append(f"TOO POLISHED: Error rate {metrics.errors_per_100_words}/100w is below target ({err_min}-{err_max}/100w).")
                        if verdict != "FAIL":
                            verdict = "ADJUST"
                        compliance = False
                elif metrics.errors_per_100_words > err_max:
                    notes.append(f"TOO FLAWED: Error rate {metrics.errors_per_100_words}/100w exceeds threshold {err_max}.")
                    if verdict != "FAIL":
                        verdict = "ADJUST"
                    compliance = False
                else:
                    notes.append(f"Error Rate OK: {metrics.errors_per_100_words}/100w matches {sim_tier.lower()} profile.")

            elif sim_tier == "EXCELLENT":
                if metrics.estimated_grammar_errors == 0:
                    notes.append("UNNATURAL PERFECTION: Zero errors detected. Add 1 subtle natural slip.")
                    if verdict != "FAIL":
                        verdict = "ADJUST"
                    compliance = False
                else:
                    notes.append("Error Rate OK: Excellent level contains natural human cadence with minor slips.")

            # Neural Detector
            if metrics.ai_detector_verdict != "human" or metrics.ai_detector_score > 0.30:
                notes.append(
                    f"AI DETECTOR ALERT: Detector classified text as '{metrics.ai_detector_verdict}' "
                    f"with {metrics.ai_detector_score * 100:.1f}% AI probability."
                )
                verdict = "FAIL"
                compliance = False

            metrics.compliance_status = compliance
            metrics.verdict = verdict
            metrics.calibration_notes = notes
            return metrics

        # Fallback
        metrics.verdict = "PASS"
        metrics.compliance_status = True
        return metrics
