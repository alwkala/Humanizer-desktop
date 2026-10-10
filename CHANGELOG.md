# Changelog

All notable changes to the Humanizer Desktop project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [0.2.0] - 2026-10-11

### Added
- **Core Engine Extraction & Isolation (ngine/)**:
  - ngine/citation_masker.py: Masking and unmasking academic Harvard citations and statutory laws with 100% preservation guarantee.
  - ngine/text_metrics.py: Deterministic text metrics engine calculating sentence length variance, burstiness ($\sigma/\mu$), TTR, and AI slop detection.
  - ngine/quality_gate.py: Quality gate evaluation supporting authentic human student writing without forcing counterproductive errors.
  - ngine/docx_processor.py: Safe Word document parser with shadow copying in %TEMP%\Humanizer\, paragraph-level transformation, and immediate cancellation tokens.
  - ngine/naturalizer.py: HumanizerEngine integrating gradient-guided PHANTOM™ optimization, perplexity sculpting, and docx pipelines.
- **Unit Test Suite (	ests/)**:
  - 	ests/test_engine.py: Comprehensive test suite covering masking, text metrics, slop detection, text humanization, quality gate, docx roundtrip, and cancellation (7/7 tests passed in 19.9s).

## [0.1.0-alpha] - 2026-10-11

### Added
- **Workspace Architecture & Agent Governance**:
  - Established dedicated repository structure for the standalone Humanizer Desktop application.
  - Defined authoritative operating rules and invariants in AGENTS.md.
  - Published comprehensive system architecture documentation in rchitecture/.
  - Created initial multi-phase ROADMAP.md tracking development from Phase 0 to Phase 4 (v1.0.0).