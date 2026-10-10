# Humanizer Desktop

**Commercial Offline-First AI Detection Evasion & Document Naturalization Desktop Application for Windows 10 & 11**

---

## 1. Overview

**Humanizer Desktop** is a high-performance Windows desktop application built to transform academic papers, student deliverables, and business reports into authentic, human-cadenced prose that cleanly passes modern neural AI detectors (such as GPTZero, Turnitin, and Copyleaks) while preserving 100% of academic citations, references, and statutory laws intact.

---

## 2. Key Technology Stack

| Layer | Technology | Rationale |
|---|---|---|
| **GUI Framework** | **PySide6 (Qt 6) + Modern Dark QSS** | Native Windows desktop controls, high DPI support, drag & drop, and fluid 60fps responsive UI. |
| **NLP Core** | **Python 3.12 + 	exthumanize** | Advanced perplexity variance sculpting, burstiness elevation ($\ge 0.45$), and PHANTOM™ adversarial optimization. |
| **Compiler & Packer** | **Nuitka C-Compiler (--standalone)** | Compiles Python to native C++ machine code, providing strong intellectual property protection and instant startup. |
| **Windows Installer** | **Inno Setup** | Generates a clean Setup.exe with desktop shortcuts, uninstaller, and silent background update support. |
| **Licensing** | **Ed25519 JWS Token + Hardware Node-Locking** | Offline verification with a 30-day silent grace period. |

---

## 3. Architecture Blueprint

The project follows a clean separation between the computational NLP engine and the desktop UI:

`	ext
architecture/
├── 00_shared_contracts.md        # Core platform contracts (Licensing, Auto-Update, Windows specs)
├── 01_desktop_framework.md       # PySide6 desktop framework, threading invariants, Nuitka & Inno build specs
└── 02_humanizer_engine_spec.md   # NLP Engine specification (CitationMasker, PerplexitySculptor, TextMetrics)
`

---

## 4. Repository Layout

`	ext
Humanizer/
├── app/                  # PySide6 User Interface & UI Workers
├── engine/               # Pure Python NLP Engine (Zero Qt Dependencies)
├── platform/             # Hardware Node-Locking, Licensing & Auto-Update
├── build/                # Nuitka & Inno Setup Packaging Scripts
├── tests/                # Automated Pytest Suite
├── architecture/         # System Architecture Documentation
├── cli.py                # Lean Standalone Terminal Interface
├── AGENTS.md             # AI Agent Governance & Invariants
├── ROADMAP.md            # Execution Milestones (Phases 1-4)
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
