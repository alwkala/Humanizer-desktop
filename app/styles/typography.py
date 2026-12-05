"""
app/styles/typography.py
Font definitions and typography loaders for Humanizer Desktop.
Ensures seamless, crisp rendering on Windows High-DPI displays.
"""

from PySide6.QtGui import QFont


def get_ui_font(size: int = 10, bold: bool = False, is_arabic: bool = True) -> QFont:
    """
    Returns an optimized UI font for Arabic (Cairo / Segoe UI) or English (Inter / Segoe UI).
    """
    font = QFont()
    families = ["Segoe UI", "Cairo", "Inter", "Arial", "sans-serif"] if is_arabic else ["Inter", "Segoe UI", "Arial", "sans-serif"]
    font.setFamilies(families)
    font.setPointSize(size)
    font.setBold(bold)
    return font


def get_editor_font(size: int = 11, is_arabic: bool = True) -> QFont:
    """
    Returns an optimized, readable font for the text editor and comparison views.
    """
    font = QFont()
    families = ["Segoe UI", "Cairo", "Calibri", "sans-serif"] if is_arabic else ["Segoe UI", "Inter", "Calibri", "sans-serif"]
    font.setFamilies(families)
    font.setPointSize(size)
    return font
