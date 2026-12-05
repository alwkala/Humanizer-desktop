"""
tests/test_ui.py
Automated UI unit and integration tests for Phase 3 PySide6 desktop layer.
Tests worker threading, localization toggling, widgets, and shell lifecycle via pytest-qt.
"""

import os
import pytest
from PySide6.QtCore import Qt
from PySide6.QtWidgets import QApplication

from app.i18n import LocalizationManager, tr
from app.workers import HumanizerWorker
from app.widgets import DropZoneWidget, MetricsGaugeWidget, DualDiffViewWidget, PresetSelectorWidget
from app.shell import HumanizerShell
from engine.config import EngineConfig
from engine.text_metrics import TextMetricsModel


@pytest.fixture(scope="session")
def qapp():
    """Ensures QApplication exists for headless test runs."""
    app = QApplication.instance()
    if app is None:
        app = QApplication([])
    return app


def test_localization_manager(qapp):
    """Verifies bilingual dictionary lookup and RTL/LTR switching."""
    loc = LocalizationManager.get_instance()
    loc.set_language("ar")
    assert loc.is_arabic is True
    assert loc.layout_direction() == Qt.LayoutDirection.RightToLeft
    assert "Humanizer" in loc.tr("app_title")

    # Toggle to English
    loc.toggle_language()
    assert loc.is_arabic is False
    assert loc.layout_direction() == Qt.LayoutDirection.LeftToRight
    assert "Humanizer" in loc.tr("app_title")

    # Reset to Arabic
    loc.set_language("ar")


def test_drop_zone_widget(qapp, qtbot):
    """Verifies file assignment and clearing in DropZoneWidget."""
    widget = DropZoneWidget()
    qtbot.addWidget(widget)
    widget.show()

    dummy_path = os.path.abspath("README.md")
    with qtbot.waitSignal(widget.file_selected, timeout=1000):
        widget.set_file(dummy_path)

    assert widget.current_file == dummy_path
    assert not widget.file_card.isHidden()

    with qtbot.waitSignal(widget.file_cleared, timeout=1000):
        widget.clear_file()

    assert widget.current_file is None
    assert widget.file_card.isHidden()


def test_metrics_gauge_widget(qapp, qtbot):
    """Verifies MetricsGaugeWidget updates without paint exceptions."""
    widget = MetricsGaugeWidget()
    qtbot.addWidget(widget)

    model = TextMetricsModel(
        word_count=50,
        sentence_count=4,
        burstiness_score=0.55,
        lexical_diversity_ttr=0.92,
        ai_detector_score=0.25,
        ai_detector_verdict="human",
        is_ai_slop_clean=True,
        verdict="PASS"
    )

    widget.update_metrics(model)
    assert widget.meter._value == 25.0
    assert widget.lbl_words_val.text() == "50"
    assert widget.lbl_burst_val.text() == "0.55"

    widget.reset_metrics()
    assert widget.meter._value == 0.0


def test_dual_diff_view(qapp, qtbot):
    """Verifies DualDiffViewWidget text synchronization and copy actions."""
    diff = DualDiffViewWidget()
    qtbot.addWidget(diff)

    sample_input = "هذا نص اختباري للتحقق من عداد الكلمات."
    diff.set_input_text(sample_input)
    assert diff.get_input_text() == sample_input
    assert "7" in diff.lbl_input_words.text()

    sample_output = "هذا نص مؤنسن للتحقق من المخرجات."
    diff.set_output_text(sample_output)
    assert diff.get_output_text() == sample_output
    assert "6" in diff.lbl_output_words.text()

    diff.clear_all()
    assert diff.get_input_text() == ""
    assert diff.get_output_text() == ""


def test_preset_selector_widget(qapp, qtbot):
    """Verifies preset selection and signal emission."""
    selector = PresetSelectorWidget()
    qtbot.addWidget(selector)

    with qtbot.waitSignal(selector.preset_changed, timeout=1000):
        selector._buttons["academic"].click()

    assert selector.current_preset == "academic"


def test_humanizer_worker_text(qapp, qtbot):
    """Verifies that HumanizerWorker processes text asynchronously and emits signals."""
    sample_text = "في عالم اليوم المتسارع، يلعب التحول الرقمي دوراً محورياً في تطوير الأعمال."
    cfg = EngineConfig.universal()
    cfg.enable_local_slm = False  # Test fast rule pass in unit tests

    worker = HumanizerWorker(text=sample_text, config=cfg, profile="universal")

    with qtbot.waitSignal(worker.text_processed, timeout=5000) as blocker:
        worker.start()

    transformed_text, metrics = blocker.args
    assert transformed_text is not None
    assert len(transformed_text) > 0
    assert hasattr(metrics, "burstiness_score")


def test_humanizer_worker_cancellation(qapp, qtbot):
    """Verifies cooperative cancellation in HumanizerWorker."""
    worker = HumanizerWorker(text="نص طويل جداً...", config=EngineConfig.universal())
    worker.cancel()
    assert worker.is_cancelled() is True


def test_humanizer_shell_lifecycle(qapp, qtbot):
    """Verifies HumanizerShell startup, navigation, and view switching."""
    shell = HumanizerShell()
    qtbot.addWidget(shell)

    assert shell.stack.currentIndex() == 0

    # Switch to settings
    shell.switch_view(1)
    assert shell.stack.currentIndex() == 1

    # Switch back to editor
    shell.switch_view(0)
    assert shell.stack.currentIndex() == 0

    # Toggle language
    old_lang = LocalizationManager.get_instance().current_language
    shell._toggle_language()
    new_lang = LocalizationManager.get_instance().current_language
    assert old_lang != new_lang

    # Reset
    LocalizationManager.get_instance().set_language("ar")
