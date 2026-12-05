# ROADMAP — Humanizer Desktop Commercial Application

This roadmap tracks the development milestones of the standalone **Humanizer Desktop** multi-segment, bilingual naturalization application.

---

## Strategic Evolution & Architectural Tiers

1. **Tier 1 (Completed & Baseline - v0.2.2)**: Pure Python Rule & Lexicon Bilingual Engine Foundation with Granular Toggles, Universal CLI, and Unicode Integration.
2. **Tier 2 (Phase 1 & Phase 2 - Engine Core First)**:
   - **Phase 1 (v0.3.0)**: Modular Bilingual Processing (Language Adapters for AR & EN, Segment Profiles, Declarative JSON/YAML Extensibility, Invariant Protection).
   - **Phase 2 (v0.4.0)**: Local Neural Inference Integration (Benchmarking and ingesting quantized Edge SLMs: Qwen-2.5-1.5B / Llama-3.2-1B / Gemma 2-2B GGUF via `llama-cpp-python` on local CPU).
3. **Tier 3 (Phase 3 & Phase 4 - Full Productization)**:
   - **Phase 3 (v0.5.0)**: Native PySide6 Desktop Shell & Full Bilingual UI (Unified control exposing all engine layers, model switches, and profile controls with bilingual localization).
   - **Phase 4 (v1.0.0)**: Licensing, Silent Background Updater, Nuitka C++ Compilation, and Inno Setup Packaging.

---

## Milestones

### Phase 0: Workspace Foundation & Architecture Purification (v0.1.0-alpha)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Dedicated workspace established at `c:\wamp64\www\Agent_inside\Humanizer`.
  - [x] Cleaned and purged all legacy/discarded architecture options.
  - [x] Authoritative architecture documents established:
    - [architecture/00_shared_contracts.md](architecture/00_shared_contracts.md) (Licensing, Auto-Update, and Windows Integration).
    - [architecture/01_desktop_framework.md](architecture/01_desktop_framework.md) (PySide6 Framework, Non-blocking threading, Nuitka & Inno specs).
    - [architecture/02_humanizer_engine_spec.md](architecture/02_humanizer_engine_spec.md) (Multi-Segment Spec, Bilingual Adapters, Extensible Styles, Edge SLM).
  - [x] Agent governance and architectural invariants established in [AGENTS.md](AGENTS.md).

---

### Phase 0.5: Pure Engine Baseline & Universal CLI Interface (v0.2.2)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Decoupled and established `engine/` package with zero Qt/PySide6 dependencies:
    - `engine/config.py`: Comprehensive `EngineConfig` registry with 100% layer toggleability (Citations, Statutes, Code, URLs, Dialogue Speakers, Slop Cleansing, Burstiness Sculpting, Neural Optimization, and Optional Flaw Simulation) plus factory presets (`universal`, `conversational`, `academic`, `student_simulation`, `metrics_only`).
    - `engine/citation_masker.py`: Universal entity protection preserving Harvard/APA citations, statutory decrees, markdown code blocks, URLs, emails, and dialogue tags with 100% fidelity.
    - `engine/text_metrics.py`: Multilingual Unicode word tokenization, Arabic punctuation support, burstiness scoring ($\sigma/\mu$), TTR, and bilingual AI slop detection.
    - `engine/quality_gate.py`: Multi-mode quality verification (`UNIVERSAL`, `STUDENT_SIMULATION`, `METRICS_ONLY`, `DISABLED`).
    - `engine/docx_processor.py`: Safe Word document processing with shadow copying in `%TEMP%\Humanizer\`, paragraph-level transformation, and immediate cancellation tokens.
    - `engine/naturalizer.py`: Multi-pass perplexity sculpting and PHANTOM™ adversarial humanization supporting English and Arabic punctuation.
  - [x] Lean, zero-external-dependency command-line interface (`cli.py` & `engine/cli.py`) supporting text naturalization, Word document batching, read-only metric inspection, and JSON automation.
  - [x] Automated unit test suite (`tests/test_engine.py`, `tests/test_universal_engine.py`, `tests/test_cli.py`): 21/21 tests passed, 100% green.
  - [x] Comprehensive 10-point audit suite (`tests/audit_phase_1.py`): 10/10 checks passed with zero Qt/network leaks.

---

### Phase 1: Modular Bilingual Processing & Profile Extensibility (v0.3.0)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Implement `engine/adapters/` architecture:
    - `base_adapter.py`: Abstract contract for language-specific naturalization (`BaseLanguageAdapter`).
    - `en_adapter.py`: Dedicated English naturalizer wrapping `texthumanize`, slop elimination, and burstiness cadence sculpting.
    - `ar_adapter.py`: Dedicated Arabic naturalizer with morphological paraphrase lexicon, transitional conjunction rebalancing, and sentence cadence restructuring.
    - `router.py`: Intelligent language router detecting Arabic, English, and mixed-language content while preserving 100% token mask fidelity.
  - [x] Implement declarative, versioned profile and style system (`engine/lexicons/`):
    - `registry.py`: Declarative `StyleRegistry` and `StyleProfile` supporting dynamic JSON style pack loading without code recompilation.
    - `slop_lexicon.py`: Centralized bilingual AI cliché patterns and natural replacements with Arabic prefix conjunction and tanween lookahead support.
    - `arabic_synonyms.py`: Segment-specific synonym banks and transitional connectors.
    - Segment-tailored rule sets:
      - **Academic Profile**: 100% citation & statute protection, formal syntactic cadence, high lexical diversity.
      - **Content Creator Profile**: Dynamic rhythm, conversational storytelling flow, SEO keyword retention, zero AI slop.
      - **Marketing & Business Profile**: Brand terminology retention, direct executive clarity, URL/code preservation.
  - [x] Comprehensive unit and regression test suite (`tests/test_adapters.py`) expanding test coverage to 30 passing unit tests (100% Green).

---

### Phase 2: Local Neural Inference Integration (v0.4.0)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Implement model-independent inference abstraction (`engine/slm/`) supporting local CPU execution via `llama-cpp-python` / `llama.dll`.
  - [x] Two-Tier Edition Strategy Integration:
    - **Standard Edition Tier**: Lightweight GGUF (Qwen3-0.6B / Qwen3.5-0.8B) bundled in ~450MB standalone installer.
    - **Pro Edition Tier**: High-fidelity GGUF (Qwen2.5-1.5B / Qwen3-1.7B / 2B) bundled in ~1.2GB standalone installer.
  - [x] Model discovery and auto-calibration: Automatically detects local user models (`~/.lmstudio/models`, `models/`), infers active tier, and exposes `--model-path`.
  - [x] Dual-engine processing pipeline: Fast Rule/Lexicon Mode vs Deep Neural SLM Mode with zero-downtime graceful fallback.
  - [x] Segment-tailored prompt templates (`prompts.py`) and strict token mask preservation (`__CITE_...__`).
  - [x] Comprehensive automated unit test suite (`tests/test_slm.py`): 8/8 tests passed, expanding total test suite to 38 unit tests (100% Green).

### Phase 2.1: Arabic NLP Hardening & Deterministic Calibration (v0.4.1)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Resolved 10 silent bugs in Arabic NLP rules (Tatweel injection eradication, verbal noun whitelisting `_VN`, concrete noun protection).
  - [x] Deterministic execution: MD5-seeded hashing for connector rebalancing replacing non-deterministic `hash()`.
  - [x] Strict word-boundary guards for conditional statements (`_COND_PATTERN` and `_APOD_PATTERN`) eliminating false friends (`إنتاج`, `لوحة`).
  - [x] Arabic entity masks added to `CitationMasker` (Legal decrees, APA/Harvard citations, dialogue tags) and post-stage `tokens_intact` verification.
  - [x] Decoupled `ArabicAdapter.naturalize()` pipeline into Stage A (Slop/Connectors), Stage B (Register Adaptation), and Stage C (Rhythm/Burstiness).
  - [x] Unit test suite expanded to 48 tests (100% Green).

### Phase 2.2: Cross-Paragraph State Memory & Linguistic Precision Hardening (v0.4.2)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] **Cross-Paragraph Discourse Tracker (`DiscourseSessionTracker`)**: Maintained document-wide connector memory preventing repetitive connectives across paragraph boundaries in Word and text files.
  - [x] **Root Faa Protection**: Protected authentic semantic root Faa (`فضلاً`, `في المقابل`, `فقط`) from erroneous prefix stripping.
  - [x] **Conjunction Prefix (و / ف) Preservation**: Guaranteed strict retention of coordinating conjunctions during verb restructuring.
  - [x] **Faithful Copula Restructuring**: Eliminated "هنا" hallucinations and truncations in nominal copula verbalization.
  - [x] **Quote Token Leakage Eradication**: Added negative lookahead to `QUOTE_PATTERN` and recursive multi-pass unmasking.
  - [x] **Heading/Dialogue Disambiguation**: Protected document headings (`الهدف:`, `النتيجة:`, `أولاً:`) from false speaker tag masking.
  - [x] Automated unit test suite expanded to 54 tests (100% Green).

### Phase 2.3: Syntactic Hardening & Audit Defect Remediation (v0.4.3)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] **Nested Mask Token Integrity**: Reverse-order unmasking and nested token count exclusion in `CitationMasker`.
  - [x] **Grammar-Aware Connector Selection**: Dynamic context filtering preventing nominal connectives (`كما أن`, `والواقع أن`) before verbs.
  - [x] **Unified Morphological Verbalization**: Dynamic morphological mapping table (`_VERB_MAP`) with 100% prefix conjunction (`و` / `ف`) preservation.
  - [x] **Nominal Copula Sentence-Head Anchoring**: Copula restructuring strictly anchored to sentence heads `(?m)(?:^|(?<=[.!?؟]\s))`.
  - [x] **Elliptical Subject Protection**: Covert subject clause detection (`_ELLIPTIC_PATTERN`) protecting dependent clauses from orphan burstiness splits.
  - [x] **Zero Tatweel Leakage**: Complete purge of tatweel characters (`ـ`) from all lexicon replacement banks.
  - [x] Automated test suite expanded to 58 unit tests (100% Green).

### Phase 2.4: Edge SLM Neural Rewriting & Mask Disambiguation (v0.4.4)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] **Heading Disambiguation in `CitationMasker`**: Negative lookahead extension protecting multi-word headings (`المسار الأول:`, `الخيار الثاني:`) from being falsely masked as dialogue speaker tokens.
  - [x] **SLM Token Reconciliation**: Leading mask token re-attachment ensuring no drop-off when neural SLM omits conversational or structural prefixes.
  - [x] **Post-Processing Artifact Purge**: Automated stripping of reasoning chatter (`<think>`), preamble labels (`النص المحسن:`), trailing explanations (`الشرح:`), and markdown formatting asterisks (`**`).
  - [x] **Assertive Arabic SLM Prompts**: Overhauled `ARABIC_SYSTEM_PROMPT` and `SEGMENT_INSTRUCTIONS_AR` with strict classical Arabic lock and active paraphrasing imperatives.
  - [x] Automated test suite maintained at 58 unit tests (100% Green).

### Phase 2.5: Empirical Measurement & Rule Calibration (v0.4.5)
- [ ] **Status: Planned**
- **Deliverables**:
  - [ ] **Golden Evaluation Dataset**: Curate 50–100 benchmark texts across 3 registers (Academic, Business, Marketing) with paired reference human naturalizations.
  - [ ] **`TextMetricsEngine` v2**: Replace black-box AI detector target with interpretable metrics (discourse connector density per 100 words, trigram repetition rate, sentence length variance, and colloquial dialect leakage ratio).
  - [ ] **YAML Rule Migration**: Migrate hardcoded regex patterns to declarative YAML rule packs with explicit metadata (`keep_first`, `risk`, `needs`, `tests`).
  - [ ] **Egyptian Dialect to MSA Normalizer**: Independent translation layer for conversational dialect leakage (e.g. `كويسة`, `فلوس`, `شغل كبير`).

---

### Phase 3: Desktop Productization & Fully Bilingual PySide6 UI (v0.5.0)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Native Windows 10/11 desktop shell (`HumanizerShell`) with Modern Dark QSS styling (`dark_theme.qss`).
  - [x] Complete native bilingual interface (`LocalizationManager`) with instant LTR/RTL switching (Arabic & English).
  - [x] Comprehensive UI controls exposing all engine layers: Segment Selector (`PresetSelectorWidget`), Language Strategy Selector, and Processing Mode (`EngineModeSelectorWidget` - Fast Rule vs Deep SLM).
  - [x] Interactive file DropZone (`DropZoneWidget`) supporting `.docx`, `.txt`, and `.md` files.
  - [x] Multi-threaded processing via `HumanizerWorker(QThread)` with responsive progress signals and cooperative cancellation.
  - [x] Dual comparison view (`DualDiffViewWidget`) and circular vector metrics gauge (`MetricsGaugeWidget`).
  - [x] Automated UI test suite (`tests/test_ui.py`) expanding total test suite to 66 unit tests (100% Green).

---

### Phase 4: Licensing, Silent Updates & Nuitka Standalone Distribution (v1.0.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - [ ] Implement `platform/licensing.py`: Hardware fingerprint generation (2-of-3 match), Ed25519 JWS verification, and 30-day offline grace period.
  - [ ] Implement `platform/updater.py`: Background version check, signed manifest verification, and silent installer invocation.
  - [ ] Automated build script `build/build_nuitka.py` generating optimized `--standalone` C++ binaries.
  - [ ] Inno Setup installer script `build/installer.iss` producing `Humanizer_Setup_v1.0.0.exe`.
  - [ ] End-to-end smoke test on a clean Windows Sandbox: Install -> Activate -> Offline Run -> Silent Update -> Uninstall.
