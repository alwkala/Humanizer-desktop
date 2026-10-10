# AGENTS.md — Humanizer Desktop Workspace Governance & Operating Rules

This file governs all AI coding agents operating inside the Humanizer workspace (c:\wamp64\www\Agent_inside\Humanizer).

---

## 1. Operating Rules & Preview Restrictions

- **Code Editor Role Only**: All work is restricted to code, test, and documentation authoring.
- **Strictly No Browser Preview**: Never attempt to run, view, or preview files using an automated browser, browser subagent, or internal preview engine.
- **Strictly No Screenshots**: Never generate, capture, or request screenshots or recordings. The human user is the sole authority on visual inspection, GUI preview, and feedback.
- **Feedback Loop**: After producing code or deliverables, conclude cleanly and await user review.

---

## 2. Core Architectural Invariants

1. **Pure Engine Isolation (ngine/ Invariant)**:
   The NLP Core located in ngine/ MUST remain 100% pure Python. It is strictly forbidden to import any Qt or PySide6 modules inside ngine/. The engine must remain fully testable via standalone pytest and executable from the CLI.
2. **Non-Blocking UI Threading Invariant**:
   The PySide6 main UI thread must NEVER execute heavy NLP transformations, perplexity sculpting, or large file I/O operations directly. All long-running operations must run inside dedicated QThread workers with responsive progress signals and cancellation support.
3. **Offline-First Privacy Guarantee**:
   All text processing, document transformation, and metrics calculation must happen 100% locally in device memory. Under no circumstances should user documents or text snippets be transmitted across the network. Network connectivity is restricted exclusively to licensing heartbeat and binary update checks.
4. **Safe Windows File Handling (Shadow Copying)**:
   Never write directly to active user files while processing. Always create temporary working copies in %TEMP%\Humanizer\ to prevent file-locking crashes if the document is open in Microsoft Word.
5. **Nuitka Standalone & Per-User Installation Standard**:
   The desktop distribution uses Nuitka --standalone combined with Inno Setup installed to %LOCALAPPDATA%\Programs\Humanizer to allow silent background updates without requiring administrative UAC prompts.

---

## 3. Versioning, Changelog & Roadmap Integrity

- Follow **SemVer** (MAJOR.MINOR.PATCH) strictly based on the impact of changes.
- Maintain CHANGELOG.md following Keep a Changelog conventions.
- Maintain ROADMAP.md tracking all completed, in-progress, and planned milestones.
- **Release Consistency Principle**: Implementation + Version + Changelog + Roadmap = One Change Set. Never leave versioning documentation inconsistent.
