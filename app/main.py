"""
app/main.py
Main entry point for Humanizer Desktop application.
Initializes PySide6 application, High-DPI scaling, stylesheet, and launches HumanizerShell.
"""

import sys
import os
from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from .i18n import LocalizationManager
from .styles import load_stylesheet
from .styles.typography import get_ui_font
from .shell import HumanizerShell


def main() -> int:
    """Bootstraps and executes the desktop application."""
    # 1. Enable High-DPI Scaling on Windows
    if hasattr(Qt.ApplicationAttribute, "AA_EnableHighDpiScaling"):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_EnableHighDpiScaling, True)
    if hasattr(Qt.ApplicationAttribute, "AA_UseHighDpiPixmaps"):
        QApplication.setAttribute(Qt.ApplicationAttribute.AA_UseHighDpiPixmaps, True)

    app = QApplication(sys.argv)
    app.setApplicationName("Humanizer Desktop")
    app.setOrganizationName("Humanizer")
    app.setApplicationVersion("0.5.0")

    # 2. Set Typography & Stylesheet
    app.setFont(get_ui_font(size=10, is_arabic=True))
    stylesheet = load_stylesheet()
    if stylesheet:
        app.setStyleSheet(stylesheet)

    # 3. Initialize Bilingual Layout Direction (Default: Arabic RTL)
    loc = LocalizationManager.get_instance(default_lang="ar")
    app.setLayoutDirection(loc.layout_direction())

    # 4. Instantiate & Display Main Window
    window = HumanizerShell()
    window.show()

    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
