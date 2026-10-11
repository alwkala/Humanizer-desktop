# ROADMAP — Humanizer Desktop Commercial Application

This roadmap tracks the development milestones of the standalone **Humanizer Desktop** multi-segment, bilingual naturalization application.

---

## Strategic Evolution & Architectural Tiers

1. **Tier 1 (Current - v0.2.x -> v0.3.x)**: Pure Python Rule & Lexicon Bilingual Engine (English `texthumanize` + Arabic Paraphrase Adapter + Granular Toggles + Multi-Segment Presets).
2. **Tier 2 (Phase 2.5/Phase 3 - v0.4.x)**: Edge SLM Local Offline Neural Engine (Quantized Qwen-2.5-1.5B / Llama-3.2-1B / Gemma 2-2B GGUF running via `llama-cpp-python` on local CPU).
3. **Tier 3 (Packaging & Commercial Release - v1.0.0)**: Nuitka C++ Compilation, Inno Setup Installer, Offline Ed25519 Licensing, and Silent Background Updater.

---

## Milestones

### Phase 0: Workspace Foundation & Architecture Purification (v0.1.0-alpha)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Dedicated workspace established at `c:\wamp64\www\Agent_inside\Humanizer`.
  - [x] Cleaned and purged all discarded legacy architecture options.
  - [x] Authoritative architecture documents established:
    - [architecture/00_shared_contracts.md](architecture/00_shared_contracts.md) (Licensing, Auto-Update, and Windows Integration).
    - [architecture/01_desktop_framework.md](architecture/01_desktop_framework.md) (PySide6 Framework, Non-blocking threading, Nuitka & Inno specs).
    - [architecture/02_humanizer_engine_spec.md](architecture/02_humanizer_engine_spec.md) (Multi-Segment Spec, Bilingual Adapters, Extensible Styles, Edge SLM).
  - [x] Agent governance and architectural invariants established in [AGENTS.md](AGENTS.md).

---

### Phase 1: Pure Engine Extraction, CLI Interface & Multilingual Foundation (v0.2.2)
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

### Phase 2: Bilingual Adapter Engine & Multi-Segment Profile Extensibility (v0.3.0)
- [ ] **Status: In Progress**
- **Deliverables**:
  - [ ] Implement `engine/adapters/` architecture:
    - `base_adapter.py`: Abstract contract for language-specific naturalization.
    - `en_adapter.py`: Dedicated English naturalizer wrapping `texthumanize` and adversarial optimization.
    - `ar_adapter.py`: Dedicated Arabic naturalizer with morphological paraphrase lexicon, transitional conjunction rebalancing, and sentence cadence restructuring.
  - [ ] Implement extensible style system (`engine/lexicons/`):
    - Declarative style registry allowing dynamic addition and updating of domain styles (JSON/YAML style packs).
    - Segment-tailored rule sets:
      - **Academic Profile**: 100% citation/statute protection, rigorous formal syntax, high lexical diversity, zero colloquialisms.
      - **Content Creator Profile**: Dynamic rhythm, conversational storytelling flow, SEO keyword retention, zero AI slop.
      - **Marketing & Business Profile**: Brand terminology retention, direct value proposition clarity, URL/code preservation.
  - [ ] Unit and audit tests for bilingual parity and segment rule verification.

---

### Phase 3: PySide6 Desktop Shell & Non-Blocking Multi-Segment UI (v0.4.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Modern desktop shell with native Windows window framing and Dark QSS styling.
  - Multi-Segment Selector (Academic / Creator / Marketing / Business).
  - Bilingual Mode Toggle (English / العربية / Auto-Detect).
  - Interactive file DropZone supporting `.docx`, `.txt`, and `.md` files.
  - Style Pack Manager allowing users to inspect, activate, or update custom styles.
  - Multi-threaded processing via `HumanizerWorker(QThread)` with paragraph-level progress tracking and immediate cancellation.
  - Dual comparison view (Before vs After) and circular metrics gauges for Burstiness and AI Detection scores.
  - Responsiveness tests via `pytest-qt`.

---

### Phase 4: Local Edge SLM Integration Tier (v0.5.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement `engine/slm/` supporting quantized offline inference on CPU via `llama-cpp-python`.
  - Ingest quantized GGUF models: Qwen-2.5-1.5B-Instruct (bilingual benchmark champion) or Llama-3.2-1B / Gemma 2-2B.
  - Segment-specific system prompts executing deep semantic contextual paraphrasing 100% offline.
  - Dual-mode switch: "Fast Rule Engine" (instant) vs "Deep Neural SLM" (deep semantic rewriting).

---

### Phase 5: Licensing System, Silent Updater & Standalone Packaging (v1.0.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement `platform/licensing.py`: Hardware fingerprint generation (2-of-3 match), Ed25519 JWS verification, and 30-day offline grace period.
  - Implement `platform/updater.py`: Background version check, signed manifest verification, and silent installer invocation.
  - Automated build script `build/build_nuitka.py` generating optimized `--standalone` C++ binaries.
  - Inno Setup installer script `build/installer.iss` producing `Humanizer_Setup_v1.0.0.exe`.
  - Complete smoke test: Install -> Activate -> Offline Run -> Silent Update -> Uninstall on clean Windows sandbox.
