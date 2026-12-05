"""
app/i18n/localization.py
Centralized bilingual localization manager for Humanizer Desktop.
Provides instant runtime switching between Arabic (RTL) and English (LTR).
"""

import os
import json
from typing import Dict, Any, Optional
from PySide6.QtCore import QObject, Signal, Qt


class LocalizationManager(QObject):
    """
    Singleton managing bilingual UI dictionaries and layout directions.
    Emits language_changed signal when the active language switches.
    """

    language_changed = Signal(str)
    _instance: Optional["LocalizationManager"] = None

    def __init__(self, default_lang: str = "ar"):
        super().__init__()
        self._current_lang = default_lang
        self._strings: Dict[str, Dict[str, str]] = {}
        self._load_strings()

    @classmethod
    def get_instance(cls, default_lang: str = "ar") -> "LocalizationManager":
        """Singleton accessor."""
        if cls._instance is None:
            cls._instance = cls(default_lang=default_lang)
        return cls._instance

    def _load_strings(self) -> None:
        """Loads bilingual dictionaries from strings.json."""
        current_dir = os.path.dirname(os.path.abspath(__file__))
        strings_path = os.path.join(current_dir, "strings.json")
        try:
            with open(strings_path, "r", encoding="utf-8") as f:
                self._strings = json.load(f)
        except Exception:
            self._strings = {"ar": {}, "en": {}}

    @property
    def current_language(self) -> str:
        """Returns active language code ('ar' or 'en')."""
        return self._current_lang

    @property
    def is_arabic(self) -> bool:
        """Returns True if active language is Arabic."""
        return self._current_lang == "ar"

    def layout_direction(self) -> Qt.LayoutDirection:
        """Returns Qt layout direction for the active locale."""
        return Qt.LayoutDirection.RightToLeft if self.is_arabic else Qt.LayoutDirection.LeftToRight

    def set_language(self, lang_code: str) -> None:
        """Sets active language and broadcasts change signal."""
        code = lang_code.lower()
        if code in ["ar", "en"] and code != self._current_lang:
            self._current_lang = code
            self.language_changed.emit(self._current_lang)

    def toggle_language(self) -> str:
        """Toggles between Arabic and English, returning the new language code."""
        new_lang = "en" if self._current_lang == "ar" else "ar"
        self.set_language(new_lang)
        return new_lang

    def tr(self, key: str, default: Optional[str] = None, **kwargs) -> str:
        """
        Translates a key into the active language, with optional format interpolation.
        """
        lang_dict = self._strings.get(self._current_lang, {})
        val = lang_dict.get(key)
        if val is None:
            # Fallback to alternate language or default
            alt_lang = "en" if self._current_lang == "ar" else "ar"
            val = self._strings.get(alt_lang, {}).get(key, default or key)

        if kwargs:
            try:
                val = val.format(**kwargs)
            except Exception:
                pass
        return val


# Convenience global accessor
def tr(key: str, default: Optional[str] = None, **kwargs) -> str:
    """Convenience translation wrapper."""
    return LocalizationManager.get_instance().tr(key, default=default, **kwargs)
