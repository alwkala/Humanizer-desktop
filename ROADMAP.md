# ROADMAP — Humanizer Desktop Commercial Application

This roadmap tracks the development milestones of the standalone **Humanizer Desktop** application.

---

## Milestones

### Phase 0: Workspace Foundation & Architecture Purification (v0.1.0-alpha)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Dedicated workspace established at `c:\wamp64\www\Agent_inside\Humanizer`.
  - [x] Cleaned and purged all discarded architecture options (`OPTION_path_1`, `OPTION_path_2`, `OPTION_path_3`, `OPTION_path_4`).
  - [x] Authoritative architecture documents established:
    - [architecture/00_shared_contracts.md](architecture/00_shared_contracts.md) (Licensing, Auto-Update, and Windows Integration).
    - [architecture/01_desktop_framework.md](architecture/01_desktop_framework.md) (PySide6 Framework, Non-blocking threading, Nuitka & Inno specs).
    - [architecture/02_humanizer_engine_spec.md](architecture/02_humanizer_engine_spec.md) (Core NLP pipeline, CitationMasker, and EngineProtocol).
  - [x] Agent governance established in `AGENTS.md`.

---

### Phase 1: Pure Universal Engine Extraction & Standalone CLI Interface (v0.2.2)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Decoupled and established `engine/` package with zero Qt/PySide6 dependencies:
    - `engine/config.py`: Comprehensive `EngineConfig` registry with 100% layer toggleability (Citations, Statutes, Code, URLs, Dialogue Speakers, Slop Cleansing, Burstiness Sculpting, Neural Optimization, and Optional Flaw Simulation) plus factory presets (`universal`, `conversational`, `academic`, `student_simulation`, `metrics_only`).
    - `engine/citation_masker.py`: Universal entity protection preserving Harvard/APA citations, statutory decrees and codified laws, markdown code blocks, URLs, emails, and dialogue tags with 100% fidelity.
    - `engine/text_metrics.py`: Burstiness scoring ($\sigma/\mu$), TTR, and `clean_slop()` replacing clichéd AI hallmarks with natural organic alternatives.
    - `engine/quality_gate.py`: Multi-mode quality verification (`UNIVERSAL`, `STUDENT_SIMULATION`, `METRICS_ONLY`, `DISABLED`) with statistical confidence threshold protection for short texts.
    - `engine/docx_processor.py`: Safe Word document processing with shadow copying in `%TEMP%\Humanizer\`, paragraph-level transformation, and immediate cancellation tokens.
    - `engine/naturalizer.py`: Multi-pass perplexity sculpting and PHANTOM™ adversarial humanization supporting any input text.
  - [x] Lean, zero-external-dependency command-line interface (`cli.py` & `engine/cli.py`) supporting text naturalization, Word document batching, read-only metric inspection, and JSON automation.
  - [x] Automated unit test suite (`tests/test_engine.py`, `tests/test_universal_engine.py`, `tests/test_cli.py`): 21/21 tests passed, 100% green.
  - [x] Comprehensive 10-point audit suite (`tests/audit_phase_1.py`): 10/10 checks passed with zero Qt/network leaks.

---

### Phase 2: PySide6 Desktop Shell & Non-Blocking UI (v0.3.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement modern desktop shell with native Windows window framing and Dark QSS styling.
  - Interactive file DropZone supporting `.docx`, `.txt`, and `.md` files.
  - Layer toggle controls panel allowing users to enable/disable specific engine layers (Citations, Code, Slop, Flaws, etc.) or choose presets.
  - Multi-threaded processing via `HumanizerWorker(QThread)` with paragraph-level progress tracking.
  - Dual comparison view (Before vs After) and circular metrics gauges for Burstiness and AI Detection scores.
  - Responsiveness tests via `pytest-qt`.

---

### Phase 3: Licensing System & Silent Auto-Updater (v0.4.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement `platform/licensing.py`: Hardware fingerprint generation (2-of-3 match), Ed25519 JWS verification, and 30-day offline grace period.
  - Implement `platform/updater.py`: Background version check, signed manifest verification, and silent installer invocation.
  - Activation dialog UI and license status indicator in the status bar.

---

### Phase 4: Nuitka C-Compilation & Inno Setup Packaging (v1.0.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Automated build script `build/build_nuitka.py` generating optimized `--standalone` C++ binaries.
  - Inno Setup installer script `build/installer.iss` producing `Humanizer_Setup_v1.0.0.exe`.
  - Verification on a clean Windows Sandbox / VM without Python installed.
  - Complete smoke test: Install -> Activate -> Offline Run -> Silent Update -> Uninstall.
