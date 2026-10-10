# ROADMAP — Humanizer Desktop Commercial Application

This roadmap tracks the development milestones of the standalone **Humanizer Desktop** application.

---

## Milestones

### Phase 0: Workspace Foundation & Architecture Purification (v0.1.0-alpha)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Dedicated workspace established at c:\wamp64\www\Agent_inside\Humanizer.
  - [x] Cleaned and purged all discarded architecture options (OPTION_path_1, OPTION_path_2, OPTION_path_3, OPTION_path_4).
  - [x] Authoritative architecture documents established:
    - [rchitecture/00_shared_contracts.md](architecture/00_shared_contracts.md) (Licensing, Auto-Update, and Windows Integration).
    - [rchitecture/01_desktop_framework.md](architecture/01_desktop_framework.md) (PySide6 Framework, Non-blocking threading, Nuitka & Inno specs).
    - [rchitecture/02_humanizer_engine_spec.md](architecture/02_humanizer_engine_spec.md) (Core NLP pipeline, CitationMasker, and EngineProtocol).
  - [x] Agent governance established in AGENTS.md.

---

### Phase 1: Pure Engine Extraction & Boundary Isolation (v0.2.0)
- [x] **Status: Completed** (2026-10-11)
- **Deliverables**:
  - [x] Decoupled and established ngine/ package with zero Qt/PySide6 dependencies:
    - ngine/citation_masker.py: 100% academic citation & statutory entity preservation.
    - ngine/text_metrics.py: Burstiness scoring, TTR, error budget analysis, and AI hallmark slop filtering.
    - ngine/quality_gate.py: Performance profile evaluation and calibration.
    - ngine/docx_processor.py: Safe Word document processing with shadow copying in %TEMP%\Humanizer\.
    - ngine/naturalizer.py: Multi-pass perplexity sculpting and PHANTOM™ adversarial humanization.
  - [x] Comprehensive standalone unit test suite in 	ests/test_engine.py (7/7 tests passed, 100% green).

---

### Phase 2: PySide6 Desktop Shell & Non-Blocking UI (v0.3.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement modern desktop shell with native Windows window framing and Dark QSS styling.
  - Interactive file DropZone supporting .docx, .txt, and .md files.
  - Multi-threaded processing via HumanizerWorker(QThread) with paragraph-level progress tracking.
  - Dual comparison view (Before vs After) and circular metrics gauges for Burstiness and AI Detection scores.
  - Responsiveness tests via pytest-qt.

---

### Phase 3: Licensing System & Silent Auto-Updater (v0.4.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Implement platform/licensing.py: Hardware fingerprint generation (2-of-3 match), Ed25519 JWS verification, and 30-day offline grace period.
  - Implement platform/updater.py: Background version check, signed manifest verification, and silent installer invocation.
  - Activation dialog UI and license status indicator in the status bar.

---

### Phase 4: Nuitka C-Compilation & Inno Setup Packaging (v1.0.0)
- [ ] **Status: Planned**
- **Deliverables**:
  - Automated build script uild/build_nuitka.py generating optimized --standalone C++ binaries.
  - Inno Setup installer script uild/installer.iss producing Humanizer_Setup_v1.0.0.exe.
  - Verification on a clean Windows Sandbox / VM without Python installed.
  - Complete smoke test: Install -> Activate -> Offline Run -> Silent Update -> Uninstall.