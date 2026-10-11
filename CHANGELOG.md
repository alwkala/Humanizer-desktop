# Changelog

All notable changes to the Humanizer Desktop project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- **Phase 2: Local Neural Inference Integration (v0.4.0)**:
  - Model-independent inference abstraction (`engine/slm/`) supporting local CPU execution via `llama-cpp-python` / `llama.dll`.
  - Two-Tier Edition Strategy: Standard Edition (~450MB with Qwen3-0.6B/0.8B) vs Pro Edition (~1.2GB with Qwen2.5-1.5B/Qwen3-1.7B/2B) using dedicated offline installers.
  - Benchmarking candidate quantized models across Arabic and English datasets for semantic fidelity, latency, and memory footprint.
- **Phase 3: Desktop Productization & Fully Bilingual PySide6 UI (v0.5.0)**:
  - Native PySide6 shell with unified controls for segment rules, language routing, model selection, and complete bilingual UI localization.
- **Phase 4: Commercial Distribution & Packaging (v1.0.0)**:
  - Standalone Nuitka C++ compilation, Inno Setup dual installers (`Humanizer-Setup-Standard.exe` & `Humanizer-Setup-Pro.exe`), and Ed25519 node-locked licensing.

## [0.3.0] - 2026-10-11

### Added
- **Modular Bilingual Language Adapters (`engine/adapters/`)**:
  - `BaseLanguageAdapter`: Protocol defining the contract for language-specific naturalization (`can_handle`, `naturalize`, `clean_slop`, `sculpt_burstiness`).
  - `EnglishAdapter`: Specialized naturalizer wrapping `texthumanize` adversarial optimization, English AI slop cleansing, and cadence restructuring.
  - `ArabicAdapter`: Dedicated Arabic naturalizer featuring morphological paraphrase mapping, transitional conjunction rebalancing (rotating repetitive connectors like `بالإضافة إلى ذلك`), and sentence rhythm sculpting.
  - `LanguageRouter`: Intelligent language detector and dispatcher routing Arabic, English, and mixed-language paragraphs while guaranteeing 100% token mask preservation for citations, statutes, URLs, and code blocks.
- **Declarative Style Registry & Bilingual Lexicons (`engine/lexicons/`)**:
  - `StyleRegistry` & `StyleProfile`: Extensible registry for domain styles allowing dynamic loading of declarative JSON style packs without recompiling core engine binaries.
  - `SlopLexicon`: Centralized dictionary of bilingual AI clichés and organic human alternatives with Arabic prefix conjunction (`و/ف/ل`) and diacritic lookahead support.
  - `arabic_synonyms.py`: Segment-tailored vocabulary banks and discourse connectives.
- **Multi-Segment Presets in `EngineConfig` & `cli.py`**:
  - Added `--preset business` and `--preset marketing` presets alongside `academic`, `conversational`, and `universal`.
- **Bilingual Test Suite (`tests/test_adapters.py`)**:
  - 9 automated unit tests covering language detection, Arabic slop cleaning, conjunction rebalancing, rhythm sculpting, profile vocabulary, mask preservation, and custom JSON style packs.
  - Total automated test suite expanded to 30 passing unit tests (100% Green).

## [0.2.2] - 2026-10-11

### Added
- **Standalone Terminal CLI Interface (`cli.py` & `engine/cli.py`)**:
  - Developed a lean, zero-external-dependency command-line interface using Python's standard `argparse` library.
  - Interactive direct text transformation (`-t / --text`) with instant before/after metric auditing.
  - Safe Word document transformation (`file.docx -o output.docx`) with live paragraph-by-paragraph progress tracking (`EngineProgress`).
  - Read-only metric inspection mode (`-a / --analyze`) evaluating word counts, burstiness ($\sigma/\mu$), TTR lexical diversity, and AI hallmark detections without mutating input.
  - Automation & scripting support via `--json` flag emitting structured telemetry.
  - Layer override flags (`--no-citations`, `--no-slop`, `--no-burstiness`, `--flaws`) and preset selectors (`--preset universal|academic|conversational|student|metrics_only`).
  - Cross-platform Windows UTF-8 console resilience and ANSI color styling.
- **CLI Automated Test Suite (`tests/test_cli.py`)**:
  - 6 new automated pytest cases validating help menus, text transformation, JSON output, quiet mode, and `.docx` roundtrip processing.
  - Total automated test suite expanded to 21 passing unit tests (100% Green).

### Fixed
- **Unicode Multilingual Word Tokenization & Metrics (`engine/text_metrics.py`)**:
  - Replaced ASCII-only regex (`\b[A-Za-z]+\b`) with Unicode category letter matching (`[^\W\d_]+`), fixing an issue where non-Latin (Arabic/multilingual) words were completely ignored in word count and TTR lexical diversity.
  - Added Arabic sentence boundary punctuation (`؟`, `؛`) to sentence splitting.
  - Integrated Arabic AI slop hallmark patterns (e.g. `في عالم اليوم المتسارع`, `تلعب دوراً محورياً`, `تسليط الضوء على`) and organic natural replacements.
- **Neural Optimization Integration & Multilingual Cadence (`engine/naturalizer.py`)**:
  - Fixed `texthumanize` import and invocation using top-level `humanize()` API with adversarial phantom optimization.
  - Upgraded burstiness sculpting `_sculpt_burstiness()` to break monotonic sentences across both Arabic commas (`، `) and English commas (`, `).

## [0.2.1] - 2026-10-11

### Added
- **Pure Universal Engine & Granular Layer Control (engine/)**:
  - `engine/config.py`: Introduced `EngineConfig` registry exposing 100% toggleability across all transformation layers (`enable_citation_masking`, `enable_legal_masking`, `enable_code_masking`, `enable_url_masking`, `enable_dialogue_protection`, `enable_ai_slop_cleansing`, `enable_burstiness_sculpting`, `enable_neural_optimization`, `inject_human_flaws`).
  - Added factory presets (`universal()`, `conversational()`, `academic()`, `student_simulation()`, `metrics_only()`) for instant UI profile switching.
  - `engine/citation_masker.py`: Upgraded to universal entity protection safeguarding markdown code blocks (```...```, `...`), URLs/emails, dialogue speaker tags (e.g., `User:`, `Interviewer:`), alongside Harvard/APA citations and statutory decrees. Per-prefix counters ensure clean token isolation.
  - `engine/text_metrics.py`: Added `clean_slop()` replacing clichéd AI hallmarks with natural organic alternatives.
  - `engine/quality_gate.py`: Multi-mode quality verification supporting `UNIVERSAL` mode (pure human quality, clean slop, burstiness, zero student error enforcement, zero length limits), `STUDENT_SIMULATION`, `METRICS_ONLY`, and `DISABLED` modes with short snippet statistical confidence protection.
  - `engine/docx_processor.py`: Configurable paragraph threshold (`min_paragraph_words`, default 1) to process dialogues, bullet points, and single-line headers.
- **Test & Audit Suites (tests/)**:
  - `tests/test_universal_engine.py`: 8 new unit tests validating conversational logs, business emails, code snippets, ultra-short texts, and all configuration toggles.
  - Total test suite expanded to 15 passing unit tests (100% Green in 7.1s).
  - `tests/audit_phase_1.py`: Upgraded to comprehensive 10-point audit suite covering edge cases, Arabic/multilingual resilience, file leaks, and strict boundary isolation (0 Qt imports, 0 network calls).

### Changed
- **Universal Legal Masking & Regional Pattern Purge (Zero Context Bleed)**:
  - `engine/citation_masker.py`: Completely generalized `LEGAL_ENTITY_PATTERN` to support all statutory codes, federal/state/labor/commercial acts, decrees, and articles (`Federal|State|Public|Civil|Commercial|Labor Law No.`, `Decree No.`, `Statute No.`, `Act of YYYY`) with zero hardcoded regional or brand entities.
  - `engine/text_metrics.py`: Replaced localized brand/country ESL signatures with universal preposition error patterns.
  - Test suites (`tests/test_engine.py`, `tests/audit_phase_1.py`, `tests/test_universal_engine.py`) and architecture specifications purged of all localized entities to ensure 100% global enterprise neutrality.

## [0.2.0] - 2026-10-11

### Added
- **Core Engine Extraction & Isolation (engine/)**:
  - `engine/citation_masker.py`: Masking and unmasking academic Harvard citations and statutory laws with 100% preservation guarantee.
  - `engine/text_metrics.py`: Deterministic text metrics engine calculating sentence length variance, burstiness ($\sigma/\mu$), TTR, and AI slop detection.
  - `engine/quality_gate.py`: Quality gate evaluation supporting authentic human student writing without forcing counterproductive errors.
  - `engine/docx_processor.py`: Safe Word document parser with shadow copying in %TEMP%\Humanizer\, paragraph-level transformation, and immediate cancellation tokens.
  - `engine/naturalizer.py`: HumanizerEngine integrating gradient-guided PHANTOM™ optimization, perplexity sculpting, and docx pipelines.
- **Unit Test Suite (tests/)**:
  - `tests/test_engine.py`: Comprehensive test suite covering masking, text metrics, slop detection, text humanization, quality gate, docx roundtrip, and cancellation (7/7 tests passed in 19.9s).

## [0.1.0-alpha] - 2026-10-11

### Added
- **Workspace Architecture & Agent Governance**:
  - Established dedicated repository structure for the standalone Humanizer Desktop application.
  - Defined authoritative operating rules and invariants in `AGENTS.md`.
  - Published comprehensive system architecture documentation in `architecture/`.
  - Created initial multi-phase `ROADMAP.md` tracking development from Phase 0 to Phase 4 (v1.0.0).
