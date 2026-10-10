"""
engine/quality_gate.py
Closed-loop verification and calibration gate for humanized text and student submissions.
Evaluates metrics against target student profile and emits PASS, ADJUST, or FAIL verdicts.
"""

from typing import Tuple, List
from .text_metrics import TextMetricsModel


class QualityGate:
    """Evaluates candidate deliverables against target performance and humanization profiles."""

    @classmethod
    def evaluate(
        cls,
        metrics: TextMetricsModel,
        target_level: str = "AVERAGE",
        target_word_range: Tuple[int, int] = (1500, 2500)
    ) -> TextMetricsModel:
        notes: List[str] = []
        target_level = target_level.upper()
        verdict = "PASS"
        compliance = True

        # 1. AI Slop Check (Hard Rejection)
        if not metrics.is_ai_slop_clean:
            notes.append(f"REJECT: Detected {len(metrics.detected_ai_slop_terms)} banned AI hallmark terms: {metrics.detected_ai_slop_terms}")
            verdict = "FAIL"
            compliance = False

        # 2. Word Count Compliance
        min_words, max_words = target_word_range
        level_target_ratio = {
            "WEAK": (0.35, 0.55),
            "AVERAGE": (0.65, 0.85),
            "EXCELLENT": (0.90, 1.05)
        }.get(target_level, (0.65, 0.85))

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

        # 3. Error Rate Calibration Check
        tier_error_range = {
            "WEAK": (4.0, 15.0),
            "AVERAGE": (1.0, 4.0),
            "EXCELLENT": (0.05, 0.5)
        }.get(target_level, (1.0, 4.0))

        err_min, err_max = tier_error_range

        if target_level in ["AVERAGE", "WEAK"]:
            if metrics.errors_per_100_words < err_min:
                if metrics.ai_detector_verdict == "human" and metrics.burstiness_score >= 0.35:
                    notes.append(
                        f"Style Profile OK: Writing demonstrates authentic natural student voice and high burstiness ({metrics.burstiness_score:.2f}) with certified human neural detection ({metrics.ai_detector_score*100:.1f}% AI)."
                    )
                else:
                    needed_errors = int((err_min - metrics.errors_per_100_words) * (metrics.word_count / 100)) + 2
                    notes.append(
                        f"TOO POLISHED: Error rate {metrics.errors_per_100_words}/100w is below target ({err_min}-{err_max}/100w)."
                    )
                    if verdict != "FAIL":
                        verdict = "ADJUST"
                    compliance = False
            elif metrics.errors_per_100_words > err_max:
                notes.append(f"TOO FLAWED: Error rate {metrics.errors_per_100_words}/100w exceeds threshold {err_max}.")
                if verdict != "FAIL":
                    verdict = "ADJUST"
                compliance = False
            else:
                notes.append(f"Error Rate OK: {metrics.errors_per_100_words}/100w matches {target_level.lower()} profile.")

        elif target_level == "EXCELLENT":
            if metrics.estimated_grammar_errors == 0:
                notes.append("UNNATURAL PERFECTION: Zero errors detected. Add 1 subtle natural slip.")
                if verdict != "FAIL":
                    verdict = "ADJUST"
                compliance = False
            else:
                notes.append("Error Rate OK: Excellent level contains natural human cadence with minor slips.")

        # 4. Burstiness & Rhythm Variance Check
        if metrics.sentence_count >= 10:
            if metrics.burstiness_score < 0.35:
                notes.append(f"LOW BURSTINESS: Score {metrics.burstiness_score:.2f} is too monotonous (<0.35).")
                if verdict != "FAIL":
                    verdict = "ADJUST"
                compliance = False
            else:
                notes.append(f"Burstiness OK: {metrics.burstiness_score:.2f} satisfies human variance threshold.")

        # 5. Neural AI Detector Verification
        if metrics.ai_detector_verdict != "human" or metrics.ai_detector_score > 0.30:
            notes.append(
                f"AI DETECTOR ALERT: Detector classified text as '{metrics.ai_detector_verdict}' "
                f"with {metrics.ai_detector_score * 100:.1f}% AI probability. Must be <=30% and 'human'."
            )
            verdict = "FAIL"
            compliance = False
        else:
            notes.append(f"AI Detector OK: Classified as '{metrics.ai_detector_verdict}' ({metrics.ai_detector_score * 100:.1f}% AI probability).")

        metrics.compliance_status = compliance
        metrics.verdict = verdict
        metrics.calibration_notes = notes

        return metrics