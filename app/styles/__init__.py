"""app/styles/__init__.py"""
import os

def load_stylesheet() -> str:
    """Loads dark_theme.qss stylesheet content."""
    qss_path = os.path.join(os.path.dirname(__file__), "dark_theme.qss")
    try:
        with open(qss_path, "r", encoding="utf-8") as f:
            return f.read()
    except Exception:
        return ""
