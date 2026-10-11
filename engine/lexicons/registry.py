"""
engine/lexicons/registry.py
Extensible stylistic registry for domain styles, custom slop patterns, and lexicons.
Allows users and developers to register declarative rules without recompiling core engine.
"""

import json
import os
from typing import Dict, List, Tuple, Optional, Any
from dataclasses import dataclass, field
from .slop_lexicon import SLOP_REPLACEMENTS, AI_HALLMARK_PATTERNS
from .arabic_synonyms import PROFILE_VOCABULARY_MAP, ARABIC_REPETITIVE_CONNECTORS


@dataclass
class StyleProfile:
    """Represents a registered stylistic transformation profile."""
    profile_id: str
    name: str
    description: str
    target_burstiness: float = 0.50
    slop_replacements: List[Tuple[str, str]] = field(default_factory=list)
    vocabulary_map: List[Tuple[str, str]] = field(default_factory=list)
    metadata: Dict[str, Any] = field(default_factory=dict)


class StyleRegistry:
    """
    Thread-safe declarative registry for stylistic profiles and dictionaries.
    Supports in-memory registration and JSON file pack loading.
    """
    _profiles: Dict[str, StyleProfile] = {}
    _custom_slop_replacements: List[Tuple[str, str]] = []
    _initialized: bool = False

    @classmethod
    def initialize_defaults(cls) -> None:
        """Loads default built-in profiles."""
        if cls._initialized:
            return

        # Built-in Universal Profile
        cls.register_profile(
            StyleProfile(
                profile_id="universal",
                name="Universal Standard",
                description="Default balanced profile suitable for articles, dialogues, and reports.",
                target_burstiness=0.50,
                slop_replacements=list(SLOP_REPLACEMENTS),
                vocabulary_map=[]
            )
        )

        # Built-in Academic Profile
        cls.register_profile(
            StyleProfile(
                profile_id="academic",
                name="Academic & Scholarly",
                description="Rigorous scholarly tone, elevates lexical precision, preserves all citations.",
                target_burstiness=0.48,
                slop_replacements=list(SLOP_REPLACEMENTS),
                vocabulary_map=list(PROFILE_VOCABULARY_MAP.get("academic", []))
            )
        )

        # Built-in Business Profile
        cls.register_profile(
            StyleProfile(
                profile_id="business",
                name="Executive & Business",
                description="Action-oriented, formal corporate communication without clichéd filler.",
                target_burstiness=0.52,
                slop_replacements=list(SLOP_REPLACEMENTS),
                vocabulary_map=list(PROFILE_VOCABULARY_MAP.get("business", []))
            )
        )

        # Built-in Marketing / Creator Profile
        cls.register_profile(
            StyleProfile(
                profile_id="marketing",
                name="Marketing & Persuasive",
                description="High rhythm variance, engaging tone, conversational flow.",
                target_burstiness=0.58,
                slop_replacements=list(SLOP_REPLACEMENTS),
                vocabulary_map=list(PROFILE_VOCABULARY_MAP.get("marketing", []))
            )
        )

        cls._initialized = True

    @classmethod
    def register_profile(cls, profile: StyleProfile) -> None:
        """Registers or overrides a style profile."""
        cls._profiles[profile.profile_id.lower()] = profile

    @classmethod
    def get_profile(cls, profile_id: str) -> Optional[StyleProfile]:
        """Retrieves a style profile by identifier."""
        if not cls._initialized:
            cls.initialize_defaults()
        return cls._profiles.get(profile_id.lower(), cls._profiles.get("universal"))

    @classmethod
    def list_profiles(cls) -> List[str]:
        """Lists all registered profile IDs."""
        if not cls._initialized:
            cls.initialize_defaults()
        return sorted(list(cls._profiles.keys()))

    @classmethod
    def load_from_json(cls, file_path: str) -> StyleProfile:
        """Loads and registers a declarative style profile pack from a JSON file."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Style profile file not found: {file_path}")

        with open(file_path, "r", encoding="utf-8") as f:
            data = json.load(f)

        profile_id = data.get("profile_id", "").lower()
        if not profile_id:
            raise ValueError("Profile JSON must define a 'profile_id'")

        slop_replacements = [
            (item["pattern"], item["replacement"])
            for item in data.get("slop_replacements", [])
            if "pattern" in item and "replacement" in item
        ]

        vocab_map = [
            (item["pattern"], item["replacement"])
            for item in data.get("vocabulary_map", [])
            if "pattern" in item and "replacement" in item
        ]

        profile = StyleProfile(
            profile_id=profile_id,
            name=data.get("name", profile_id),
            description=data.get("description", ""),
            target_burstiness=float(data.get("target_burstiness", 0.50)),
            slop_replacements=slop_replacements or list(SLOP_REPLACEMENTS),
            vocabulary_map=vocab_map,
            metadata=data.get("metadata", {})
        )

        cls.register_profile(profile)
        return profile


# Ensure defaults are initialized when module is imported
StyleRegistry.initialize_defaults()
