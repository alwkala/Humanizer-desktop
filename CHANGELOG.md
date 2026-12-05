# Changelog

All notable changes to the Humanizer Desktop project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- **Phase 3: Desktop Productization & Fully Bilingual PySide6 UI (v0.5.0)**:
  - Native PySide6 shell with unified controls for segment rules, language routing, model selection, and complete bilingual UI localization.
- **Phase 4: Commercial Distribution & Packaging (v1.0.0)**:
  - Standalone Nuitka C++ compilation, Inno Setup dual installers (`Humanizer-Setup-Standard.exe` & `Humanizer-Setup-Pro.exe`), and Ed25519 node-locked licensing.

## [0.5.0] - 2026-10-11

### Added
- **Native PySide6 Desktop GUI Application (`app/`)**:
  - `app/shell.py`: High-DPI native desktop shell (`HumanizerShell`) with integrated navigation, responsive layout, and top-bar branding.
  - `app/i18n/`: Comprehensive bilingual localization system (`LocalizationManager`) supporting instant runtime switching between Arabic (RTL) and English (LTR).
  - `app/styles/`: Custom Modern Dark styling (`dark_theme.qss`) in Deep Slate & Vibrant Cyan with typography loaders for Cairo and Inter.
  - `app/workers/humanizer_worker.py`: Non-blocking asynchronous processing worker (`HumanizerWorker(QThread)`) with responsive progress reporting, cancellation support, and strict engine isolation.
  - `app/widgets/drop_zone.py`: Interactive drag & drop target supporting Word documents (`.docx`), plain text (`.txt`), and Markdown (`.md`).
  - `app/widgets/metrics_gauge.py`: Custom vector circular arc meter (`QPainter`) rendering real-time AI probability scores alongside Burstiness, TTR, and word count cards.
  - `app/widgets/dual_diff_view.py`: Split-pane synchronized comparison editor with word tracking and one-click clipboard copying.
  - `app/widgets/preset_selector.py`: Segment profile selector chip bar (Universal, Academic, Business, Marketing, Conversational).
  - `app/widgets/mode_selector.py`: Dynamic engine mode toggle (Fast Rule-Based vs Local Neural SLM) with automatic GGUF model discovery.
  - `app/views/editor_view.py`: Integrated workspace connecting all transformation controls and background worker execution.
  - `app/views/settings_view.py`: Model management and granular layer toggles for citations, legal entities, code, URLs, dialogue tags, and AI slop.
- **Automated UI Test Suite (`tests/test_ui.py`)**:
  - 8 headless integration and unit tests covering localization, drop zone events, vector painting, worker threading, and shell lifecycle via `pytest-qt`.
  - Expanded total test suite to **66 passing unit tests (100% Green)**.

### Fixed
- **UI Layout & Bi-Directional Rendering Polish**:
  - Split top controls bar into two distinct vertical rows (Style Presets on Row 1, Processing Engine and Model Selection on Row 2) inside a styled container card, completely eliminating preset chip compression and radio button text truncation.
  - Re-architected metrics panel layout vertically with fixed width constraints (320px–360px) and a 7:3 stretch ratio against the dual diff view, preventing compression of 2x2 stat cards and circular arc gauge.
  - Localized dual-diff word counters (`{count} كلمة` in Arabic / `{count} words` in English) with instant reactive updates across language toggles and text clearing.
  - Streamlined window title to `Humanizer Desktop v0.5.0` to eliminate Windows Bi-Di rendering inversion in Arabic RTL mode.

## [0.4.4] - 2026-10-11

### Fixed
- **Structural Heading & List Protection (`engine/citation_masker.py`)**:
  - Expanded negative lookahead in `AR_DIALOGUE_SPEAKER_PATTERN` to prevent false-positive masking of multi-word headings (such as `المسار الأول:`, `الخيار الثاني:`, `الهدف الأساسي:`) as dialogue speaker tokens (`__SPEAKER_TOKEN_...__`).
  - Restricted number and metric masking strictly to explicit toggle (`enable_number_masking`), preventing unintended tokenization of numbers during SLM inference.
- **SLM Token Reconciliation & Leading Prefix Restoration (`engine/slm/engine.py`)**:
  - Added leading mask token reconciliation ensuring that if an edge SLM omits a leading token (e.g. speaker tag or section prefix), it is restored at sentence head prior to integrity validation.
  - Broadened required mask token regex to `__[A-Z]+_TOKEN_\d+__` guaranteeing universal coverage across citations, legal entities, speakers, quotes, and URLs.
- **Post-Processing Artifact & Commentary Purging (`engine/slm/engine.py`)**:
  - Introduced stop sequences for trailing explanation sections (`\n\nالشرح:`, `\n\nالتوضيح:`, `\n\nملاحظة:`, `\n\nExplanation:`).
  - Cleaned conversational introductory chatter (`النص المحسن:`, `إليك النص:`) and stripped unneeded markdown formatting asterisks (`**`) from plain text output.
- **Prompt Assertiveness & Language Lock (`engine/slm/prompts.py`)**:
  - Overhauled `ARABIC_SYSTEM_PROMPT` and `SEGMENT_INSTRUCTIONS_AR` with active restructuring imperatives, strict modern standard Arabic enforcement, prohibition of cross-lingual drift, and explicit instruction to preserve headings and technical terms.
  - Tuned default sampling parameters in `SLMConfig` (`temperature = 0.45`, `repeat_penalty = 1.18`) to eliminate repetition loops while preventing cross-lingual slips.

## [0.4.3] - 2026-10-11

### Fixed
- **Nested Mask Token Integrity (`engine/citation_masker.py`)**:
  - Implemented reverse-order token expansion (`reversed(list(mask_map.keys()))`) ensuring quotes containing citations expand from outer containers to inner masks without token leakage.
  - Corrected `tokens_intact` to filter out nested mask tokens (`nested = {t for v in mask_map.values() for t in mask_map if t in v}`), resolving false-positive verification errors.
- **Grammar-Aware Connector Selection (`engine/adapters/ar_adapter.py`)**:
  - Filtered out connectors requiring nominal complements (`كما أن`, `والواقع أن`, `كما يتضح أن`) when the following word is an inflected verb, preventing ungrammatical verb constructions like `كما أن ترفع`.
- **Morphological Verbalization Engine (`engine/lexicons/arabic_synonyms.py`)**:
  - Unified 22 repetitive verbal restructuring rules into a single dynamic mapping table (`_VERB_MAP`, `_VERB_RULE_REGEX`, `_verb_replacer`) correctly preserving coordinating conjunction prefixes (`و` and `ف`).
- **Nominal Copula Anchoring (`engine/lexicons/arabic_synonyms.py`)**:
  - Anchored copula patterns (`الاستراتيجية المثالية هي`, `الهدف الأساسي هو`) strictly to sentence heads or post-terminal punctuation `(?m)(?:^|(?<=[.!?؟]\s))`, preventing corruption of embedded clauses or predicates preceded by `كان`.
- **Elliptical Subject Protection & Cadence Burstiness (`engine/adapters/ar_adapter.py`)**:
  - Introduced `_ELLIPTIC_PATTERN` detecting verbs with covert subjects followed by prepositions/particles (`إلى`, `على`, `في`, `من`, `عن`, etc.), preventing sentence splitting that creates orphaned subjectless fragments.
  - Gated burstiness splitting on coefficient of variation ($CV = \sigma/\mu \ge target\_burstiness$).
- **Tatweel Leak & Lexicon Cleanup (`engine/lexicons/arabic_synonyms.py`)**:
  - Purged all Arabic tatweel (`ـ`) characters from replacement strings.
  - Removed redundant no-op rule (`خطة العمل`) and refined marketing templates.
- **Dead Code Purge (`engine/naturalizer.py`)**:
  - Removed unused stub `_sculpt_burstiness`.

### Added
- **Comprehensive Audit Regression Tests (`tests/test_adapters.py`)**:
  - `test_nested_quote_mask_token_integrity`: Nested quotes and citations unmask cleanly without leakage.
  - `test_genuine_faa_not_stripped`: Verifies root Faa retention in `فضلاً` and `في المقابل`.
  - `test_waw_and_faa_preserved_in_verbal_restructuring`: Conjunction preservation across verbalizations.
  - `test_huna_preserved_and_not_hallucinated`: Verifies strict preservation of "هنا" without hallucination.
  - `test_dialogue_speaker_does_not_mask_headings`: Protects section headings and numbered lists from false speaker tagging.
  - `test_cross_paragraph_discourse_tracker`: Verifies cross-paragraph connector rotation.
  - `test_no_ungrammatical_connector_verb`: Prevents nominal connectives before verbs.
  - `test_copula_only_at_sentence_start`: Verifies copula anchoring.
  - `test_no_elliptical_orphan`: Verifies elliptical clauses are not severed into fragments.
  - `test_lexicon_lint`: Automated linting asserting zero tatweel leaks across all replacement banks.
  - Expanded test suite to 58 unit tests (100% green).

## [0.4.2] - 2026-10-11

### Added
- **Cross-Paragraph Discourse State Tracker (`engine/discourse_tracker.py`)**:
  - `DiscourseSessionTracker`: Stateful tracker recording connective occurrences across paragraphs and document processing sessions.
  - Enabled whole-document connector balancing in `DocxProcessor` and `HumanizerEngine`, preventing repetitiveness across isolated paragraph chunks.

### Fixed
- **Root Faa Protection in Connector Rebalancing**: Protected genuine root/semantic Faa in words like `فضلاً`, `في المقابل`, and `فقط` from erroneous prefix-stripping.
- **Conjunction Prefix (و / ف) Preservation in Verb Restructuring**: Completely overhauled `_VERBAL_MAPPINGS` to preserve coordinating conjunctions (`ويقوم بتدريب` $\to$ `ويدرّب`, `فيقوم بتنفيذ` $\to$ `فينفّذ`).
- **Nominal Copula Restructuring & "هنا" Preservation**: Fixed rules to preserve "هنا" faithfully when present without hallucinating it when absent, eliminating arbitrary single-word `(\w+)` truncation.
- **Quote Masking Token Isolation**: Added negative lookahead to `QUOTE_PATTERN` and recursive multi-pass unmasking in `CitationMasker`, preventing quotes from swallowing pre-masked entity tokens.
- **Dialogue Speaker Tag Precision**: Added negative lookahead to `AR_DIALOGUE_SPEAKER_PATTERN` protecting section headings, numbered points, and list labels (`الهدف:`, `النتيجة:`, `أولاً:`) from being falsely masked as dialogue speakers.
- **Burstiness Sentence Length Calibration**: Synchronized single-sentence length threshold in `sculpt_burstiness` to 18 words, allowing valid long compound sentences to be sculpted.
- **Business & Marketing Lexicon Refinement**: Replaced misleading buzzwords with professional Arabic equivalents (`شغل كبير` $\to$ `عمل مكثف وواسع النطاق`, `زيادة البيع` $\to$ `نمو المبيعات`, `مهم جداً` $\to$ `بالغ الأهمية`).

## [0.4.1] - 2026-10-11

### Fixed
- **Determinism in Discourse Rebalancing**: Replaced Python's randomized `hash()` with deterministic MD5 seed (`hashlib.md5(text.encode("utf-8")).hexdigest()[:8], 16`) ensuring 100% reproducible test and execution runs.
- **Tatweel Leak Eradication**: Fixed replacement strings for verbal phrases (`r"ب\1"` and `r"وب\1"`) preventing literal injection of Arabic tatweel (`ـ`).
- **Semantic Integrity Guard in Verb Restructuring**: Completely deleted naive catch-all `(\w+)` replacements for `يقوم بـ` and `القيام بـ` that corrupted expressions like `يقوم بدور` or `القيام بزيارة`. Replaced with explicit morphological whitelist `_VN` and contextual verb maps (`تدريب` $\to$ `يدرّب`, `تطوير` $\to$ `يطوّر`, etc.).
- **Concrete Noun Protection in `العمل على`**: Restricted restructuring strictly to the verbal noun whitelist, ensuring nouns like `العمل على تقرير` and `العمل على المشروع` remain intact.
- **Conditional Guard False Friend Elimination**: Replaced naive substring matching (`startswith("إن")` and `("لو")`) with strict word-boundary patterns (`_COND_PATTERN` and `_APOD_PATTERN`), avoiding false positives on words like `إنتاج` and `لوحة`.
- **Arabic Entity & Citation Masking**: Enhanced `CitationMasker` with native Arabic legal decrees (`القانون رقم...`), APA/Harvard citations (`(الغامدي، 2020)`), and dialogue speakers (`المحاور:`).
- **Mask Integrity Verifier & Fail-Safe Fallback**: Added `CitationMasker.tokens_intact(text, mask_map)` verification after SLM inference and bilingual adaptation. If any downstream layer mutates or drops protected tokens, the engine safely rolls back to the prior stage and logs a warning.
- **Narrative Voice Shift Cleanup**: Removed semantic-distorting mappings (`نعمل على` $\to$ `نستهدف`, `يجب عليك` $\to$ `اكتشف كيف`, `نرى أن` $\to$ `يتضح للباحث أن`) from `PROFILE_VOCABULARY_MAP`.
- **Punctuation & Clitic Collision Resolution**: Normalized punctuation collisions (e.g. `كما أن، X` $\to$ `كما أن X`) and resolved double conjunctions (e.g. `ف` + `والواقع` $\to$ `فالواقع`).
- **Density-Based Connector Threshold**: Switched from an absolute count ($\ge 2$) to a density metric ($\ge 0.6$ occurrences per 100 words), preventing unnecessary rebalancing in large documents.

### Changed
- **Pipeline Stage Decoupling**: Decoupled `ArabicAdapter.naturalize()` into three isolated stages: Stage A (Slop & Connector Cleansing conditioned on target score), Stage B (Syntactic Verbalization & Register Adaptation running unconditionally per profile), and Stage C (Rhythm & Cadence Modulation).
- **Default Masking Configuration**: Enabled `enable_quote_masking` by default in `EngineConfig.academic()` and auto-enabled `enable_number_masking` whenever local SLM inference is activated.

## [0.4.0] - 2026-10-11

### Added
- **Local Edge SLM Neural Subsystem (`engine/slm/`)**:
  - `BaseModelInference`: Abstract protocol for quantized neural inference backends.
  - `SLMConfig`: Granular configuration with context length (`n_ctx`), sampling controls (temperature, top_p, repeat_penalty), thread allocation, and search directory discovery.
  - `SLMEngine`: Unified model-agnostic inference engine supporting GGUF execution via `llama-cpp-python` / `llama.dll`.
  - **Auto-Discovery & Auto-Calibration**: Automatically discovers existing models in local project `models/`, user LM Studio caches (`~/.lmstudio/models`), or explicit paths, and auto-calibrates active tier (`standard` vs `pro`).
  - **Constrained Rewriting Prompts (`prompts.py`)**: Segment-specific ChatML prompt templates for Arabic and English with strict non-negotiable mask token preservation (`__CITE_...__`, `__LEGAL_...__`, `__URL_...__`, `__CODE_...__`).
  - **Zero-Downtime Graceful Fallback**: If no SLM model or runtime is loaded, automatically falls back to Phase 1 rule-based adapters, ensuring 100% offline reliability.
- **Engine Pipeline & CLI Integration**:
  - `EngineConfig`: Added `enable_local_slm`, `slm_model_path`, and `slm_model_tier` fields.
  - `HumanizerEngine`: Integrated neural SLM pass before final unmasking and quality verification.
  - `cli.py`: Added `--slm`, `--model-path`, and `--model-tier` command-line flags.
  - **CLI Runtime Backend Transparency**: Added explicit warnings when falling back to rule-based execution and labeled engine backend in the transformation metrics card.
- **Deep Syntactic Restructuring in ArabicAdapter (`engine/adapters/ar_adapter.py`)**:
  - **Syntactic Verbalization & Copula Dissolution**: Transformed rigid, translated nominal copulas into eloquent Arabic verbal constructs (`الاستراتيجية المثالية هنا هي X` $\to$ `تكمن الاستراتيجية المثلى هنا في X`, `الهدف الرئيسي هو X` $\to$ `يتمثل الهدف الجوهري في X`).
  - **Prefix-Aware De-Anglicization & Lexical Elevation**: Eradicated machine-translation hallmarks with attached Arabic conjunction prefixes (`و/ف`) (e.g. `وبناء المنطق البرمجي` $\to$ `وترسيخ المنطق البرمجي`, `فائق الكفاءة` $\to$ `عالي الكفاءة`, `باستخدام إطار عمل` $\to$ `بالاستناد إلى إطار عمل`).
- **Automated Test Suite Expansion (`tests/`)**:
  - Added unit tests covering SLM lifecycle and `test_arabic_syntactic_restructuring`.
  - Total test suite expanded to 39 passing unit tests (100% Green).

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
