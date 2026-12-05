"""
app/widgets/metrics_gauge.py
Vector circular arc gauge and metrics summary card for Humanizer Desktop.
Displays AI detection probability, sentence burstiness, and lexical diversity.
"""

from typing import Optional
from PySide6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGridLayout, QFrame
)
from PySide6.QtCore import Qt, QRectF
from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPaintEvent

from ..i18n import LocalizationManager
from engine.text_metrics import TextMetricsModel


class CircularArcMeter(QWidget):
    """Vector circular arc meter drawn via QPainter."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setFixedSize(140, 140)
        self._value: float = 0.0  # 0.0 to 100.0

    def set_value(self, score_pct: float) -> None:
        self._value = max(0.0, min(100.0, score_pct))
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        rect = QRectF(15, 15, 110, 110)
        start_angle = -210 * 16
        span_angle = -240 * 16

        # 1. Background Arc
        bg_pen = QPen(QColor("#334155"), 10)
        bg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(bg_pen)
        painter.drawArc(rect, start_angle, span_angle)

        # 2. Dynamic Foreground Arc Color
        if self._value < 40.0:
            fill_color = QColor("#10b981")  # Emerald Green (Human PASS)
        elif self._value < 70.0:
            fill_color = QColor("#f59e0b")  # Amber Warning (Adjust)
        else:
            fill_color = QColor("#ef4444")  # Red (AI Flagged)

        progress_span = int(span_angle * (self._value / 100.0))
        fg_pen = QPen(fill_color, 10)
        fg_pen.setCapStyle(Qt.PenCapStyle.RoundCap)
        painter.setPen(fg_pen)
        painter.drawArc(rect, start_angle, progress_span)

        # 3. Center Percentage Text
        painter.setPen(QColor("#f8fafc"))
        font = QFont("Segoe UI", 16, QFont.Weight.Bold)
        painter.setFont(font)
        painter.drawText(rect, Qt.AlignmentFlag.AlignCenter, f"{self._value:.1f}%")

        painter.end()


class MetricsGaugeWidget(QWidget):
    """Composite card displaying the circular meter alongside metric stat chips."""

    def __init__(self, parent: Optional[QWidget] = None):
        super().__init__(parent)
        self.setObjectName("metricsPanel")
        self._init_ui()
        LocalizationManager.get_instance().language_changed.connect(self._retranslate_ui)

    def _init_ui(self) -> None:
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(14, 14, 14, 14)
        main_layout.setSpacing(12)

        # Title
        self.lbl_title = QLabel()
        self.lbl_title.setStyleSheet("font-size: 14px; font-weight: 700; color: #38bdf8;")
        main_layout.addWidget(self.lbl_title)

        # 1. Circular Arc Meter (Centered)
        arc_box = QVBoxLayout()
        arc_box.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arc_box.setSpacing(6)

        self.meter = CircularArcMeter()
        arc_box.addWidget(self.meter, alignment=Qt.AlignmentFlag.AlignCenter)

        self.lbl_ai_title = QLabel()
        self.lbl_ai_title.setStyleSheet("font-size: 11px; color: #94a3b8;")
        self.lbl_ai_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arc_box.addWidget(self.lbl_ai_title)

        self.lbl_verdict = QLabel("READY")
        self.lbl_verdict.setStyleSheet("font-size: 12px; font-weight: 700; color: #10b981; padding: 3px 12px; border-radius: 6px; background: rgba(16, 185, 129, 0.15);")
        self.lbl_verdict.setAlignment(Qt.AlignmentFlag.AlignCenter)
        arc_box.addWidget(self.lbl_verdict)

        main_layout.addLayout(arc_box)

        # 2. Stat Badges Grid (2x2) taking the full width of the panel
        stats_grid = QGridLayout()
        stats_grid.setSpacing(8)

        # Burstiness Badge
        self.card_burst, self.lbl_burst_val, self.lbl_burst_title = self._create_stat_badge("0.00", "metric_burstiness")
        stats_grid.addWidget(self.card_burst, 0, 0)

        # Lexical Diversity (TTR) Badge
        self.card_ttr, self.lbl_ttr_val, self.lbl_ttr_title = self._create_stat_badge("0.00", "metric_ttr")
        stats_grid.addWidget(self.card_ttr, 0, 1)

        # Word Count Badge
        self.card_words, self.lbl_words_val, self.lbl_words_title = self._create_stat_badge("0", "metric_word_count")
        stats_grid.addWidget(self.card_words, 1, 0)

        # AI Slop Cleanliness Badge
        self.card_slop, self.lbl_slop_val, self.lbl_slop_title = self._create_stat_badge("CLEAN", "metric_slop")
        stats_grid.addWidget(self.card_slop, 1, 1)

        main_layout.addLayout(stats_grid)
        main_layout.addStretch()

        self._retranslate_ui()

    def _create_stat_badge(self, initial_val: str, i18n_key: str):
        card = QFrame()
        card.setObjectName("metricStatCard")
        layout = QVBoxLayout(card)
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(3)

        lbl_val = QLabel(initial_val)
        lbl_val.setObjectName("metricStatValue")
        lbl_val.setAlignment(Qt.AlignmentFlag.AlignCenter)

        lbl_title = QLabel(i18n_key)
        lbl_title.setObjectName("metricStatLabel")
        lbl_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        lbl_title.setWordWrap(True)

        layout.addWidget(lbl_val)
        layout.addWidget(lbl_title)
        return card, lbl_val, lbl_title

    def _retranslate_ui(self) -> None:
        loc = LocalizationManager.get_instance()
        self.lbl_title.setText(loc.tr("metrics_title"))
        self.lbl_ai_title.setText(loc.tr("metric_ai_score"))
        self.lbl_burst_title.setText(loc.tr("metric_burstiness"))
        self.lbl_ttr_title.setText(loc.tr("metric_ttr"))
        self.lbl_words_title.setText(loc.tr("metric_word_count"))
        self.lbl_slop_title.setText(loc.tr("metric_slop"))

    def update_metrics(self, metrics: TextMetricsModel) -> None:
        """Populates widget with fresh TextMetricsModel values."""
        loc = LocalizationManager.get_instance()
        ai_pct = metrics.ai_detector_score * 100.0
        self.meter.set_value(ai_pct)

        # Verdict styling
        if metrics.verdict in ["PASS", "human"]:
            self.lbl_verdict.setText(loc.tr("verdict_human"))
            self.lbl_verdict.setStyleSheet("font-size: 12px; font-weight: 700; color: #10b981; padding: 3px 12px; border-radius: 6px; background: rgba(16, 185, 129, 0.15);")
        elif metrics.verdict == "ADJUST":
            self.lbl_verdict.setText(loc.tr("verdict_adjust"))
            self.lbl_verdict.setStyleSheet("font-size: 12px; font-weight: 700; color: #f59e0b; padding: 3px 12px; border-radius: 6px; background: rgba(245, 158, 11, 0.15);")
        else:
            self.lbl_verdict.setText(loc.tr("verdict_ai"))
            self.lbl_verdict.setStyleSheet("font-size: 12px; font-weight: 700; color: #ef4444; padding: 3px 12px; border-radius: 6px; background: rgba(239, 68, 68, 0.15);")

        self.lbl_burst_val.setText(f"{metrics.burstiness_score:.2f}")
        self.lbl_ttr_val.setText(f"{metrics.lexical_diversity_ttr:.2f}")
        self.lbl_words_val.setText(str(metrics.word_count))
        self.lbl_slop_val.setText(loc.tr("metric_clean_yes") if metrics.is_ai_slop_clean else f"{len(metrics.detected_ai_slop_terms)}")
        self.lbl_slop_val.setStyleSheet("color: #10b981;" if metrics.is_ai_slop_clean else "color: #f59e0b;")

    def reset_metrics(self) -> None:
        """Resets all metrics to default."""
        self.meter.set_value(0.0)
        self.lbl_verdict.setText("READY")
        self.lbl_verdict.setStyleSheet("font-size: 12px; font-weight: 700; color: #94a3b8; padding: 2px 8px; border-radius: 4px; background: rgba(148, 163, 184, 0.15);")
        self.lbl_burst_val.setText("0.00")
        self.lbl_ttr_val.setText("0.00")
        self.lbl_words_val.setText("0")
        self.lbl_slop_val.setText("CLEAN")
        self.lbl_slop_val.setStyleSheet("color: #f8fafc;")
