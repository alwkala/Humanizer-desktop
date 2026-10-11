# Humanizer Desktop

**Commercial Offline-First AI Detection Evasion & Specialized Multi-Segment Document Naturalization Suite for Windows 10 & 11**

---

## 1. Overview

**Humanizer Desktop** is an enterprise-grade, offline-first Windows application engineered for high-precision text naturalization and AI detection bypass. Unlike generic rewriting tools, Humanizer Desktop is a **specialized, domain-calibrated naturalizer** designed for diverse professional segments:
- **Academic Researchers & Scholars**: Enforces strict scholarly rigor, preserving 100% of Harvard/APA citations, footnotes, statutory decrees, and formal vocabulary while sculpting sentence burstiness to cleanly pass Turnitin and GPTZero.
- **Content Creators & Digital Publishers**: Balances engaging rhythm, authentic voice, conversational flow, and SEO density while stripping artificial AI hallmarks and clichéd cadence.
- **Marketing & Business Teams**: Preserves brand terminology, executive clarity, code blocks, URLs, and persuasive rhetoric without triggering corporate AI detection filters (Copyleaks, Originality.ai).

### Core Pillars
1. **Bilingual Dual-Engine Architecture (Arabic & English)**: Native dual-engine naturalization respecting both English syntactic structures (`texthumanize` + adversarial neural optimization) and Arabic morphological richness (Arabic Language Adapter + semantic lexicons and sentence cadence sculpting).
2. **Segment-Tailored Editorial Rules**: Configurable processing profiles (`academic`, `marketing`, `content_creator`, `conversational`, `student_simulation`) enforcing domain-specific constraints, error budgets, and tone profiles.
3. **Pluggable & Extensible Style System**: Modular architecture allowing easy definition, registration, and updating of new stylistic patterns, custom lexicons, and domain constraints without touching the core engine.
4. **100% Offline Privacy Guarantee**: All NLP sculpting, entity masking, and document processing happen entirely in device memory. Zero user data is transmitted over the network.
5. **Planned Edge AI Evolution (Phase 2 LLM Tier)**: A dual-engine roadmap pairing lightweight rule/lexicon adapters with local quantized Small Language Models (Qwen-2.5-1.5B / Llama-3.2-1B / Gemma 2-2B GGUF) running locally on CPU.

---

## 2. Key Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| **GUI Framework** | **PySide6 (Qt 6) + Modern Dark QSS** | Native Windows desktop controls, high DPI support, drag & drop, and fluid 60fps responsive UI. |
| **Bilingual NLP Core** | **Python 3.12 + Modular Adapters** | Dual-engine support: English neural optimization (`texthumanize` PHANTOM™) + Native Arabic Paraphrasing & Lexicon Engine. |
| **Edge AI Engine (Planned)** | **Quantized SLM (GGUF / ONNX)** | Local offline inference with Qwen-2.5-1.5B / Llama-3.2-1B on CPU/DirectML for deep semantic bilingual rewriting. |
| **Compiler & Packer** | **Nuitka C-Compiler (--standalone)** | Compiles Python to native C++ machine code, providing strong intellectual property protection and instant startup. |
| **Windows Installer** | **Inno Setup** | Generates a clean Setup.exe with desktop shortcuts, uninstaller, and silent background update support. |
| **Licensing** | **Ed25519 JWS Token + Hardware Node-Locking** | Offline verification with a 30-day silent grace period. |

---

## 3. Architecture Blueprint

The project follows a clean separation between the computational NLP engine, language adapters, and the desktop UI:

```text
architecture/
├── 00_shared_contracts.md        # Core platform contracts (Licensing, Auto-Update, Windows specs)
├── 01_desktop_framework.md       # PySide6 desktop framework, threading invariants, Nuitka & Inno build specs
└── 02_humanizer_engine_spec.md   # Bilingual Engine spec (Adapters, CitationMasker, PerplexitySculptor, Extensible Styles)
```

---

## 4. Repository Layout

```text
Humanizer/
├── app/                  # PySide6 User Interface & Non-Blocking UI Workers
├── engine/               # Pure Python Bilingual NLP Engine (Zero Qt Dependencies)
│   ├── adapters/         # Language-specific Naturalization Adapters (en, ar)
│   ├── lexicons/         # Extensible Domain & Stylistic Dictionaries (Slop, Synonyms)
│   ├── config.py         # 100% Granular Layer & Profile Toggle Registry
│   ├── citation_masker.py# Universal Citation, Statutory Decree & Code Protector
│   ├── text_metrics.py   # Multilingual Unicode Burstiness & Detection Metrics
│   ├── quality_gate.py   # Multi-Segment Quality Gates (Academic, Creator, Marketing)
│   ├── docx_processor.py # Document Parser with Shadow Copying & Cancellation
│   └── naturalizer.py    # Bilingual Orchestrator & Adaptive Burstiness Sculptor
├── platform/             # Hardware Node-Locking, Licensing & Silent Auto-Update
├── build/                # Nuitka Standalone & Inno Setup Packaging Scripts
├── tests/                # Automated Pytest Suite (Unit, Universal, CLI, Audit)
├── architecture/         # System Architecture Documentation
├── cli.py                # Lean Standalone Terminal Interface
├── AGENTS.md             # AI Agent Governance & Invariants
├── ROADMAP.md            # Execution Milestones (Phases 1-5)
└── CHANGELOG.md          # Version History (Keep a Changelog)
```

---

## 5. Development & Testing

```powershell
# Run Full Test Suite (Engine & CLI)
pytest tests/

# Run Standalone CLI (Text Mode)
python cli.py -t "In today's fast-paced world, we must delve into leadership."

# Transform Word Document via CLI
python cli.py paper.docx -o humanized.docx --preset academic

# Inspect Text Metrics (Read-only Audit)
python cli.py -a "Text to inspect"

# Launch Desktop Application in Development Mode (Phase 2)
python app/main.py

# Compile Native Windows Standalone Binary via Nuitka (Phase 4)
python build/build_nuitka.py
```
