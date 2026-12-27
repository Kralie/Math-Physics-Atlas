# Changelog

All notable changes to `math-physics-atlas` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0-rc.4] - 2026-12-26

This standalone public **noncommercial** release candidate (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) builds directly on `v1.0.0-rc.3` (preserving 100% of human offline learning and four-layer Agent-Native Socratic tutoring features) while enforcing strict commercial-use restrictions, full path-level license hygiene, preserved third-party attributions, and publication-ready GitHub metadata (clearing all placeholders and private contacts). **Because commercial use is restricted, `v1.0.0-rc.4` is a public Source-Available Noncommercial educational resource and is NOT OSI-approved Open Source.**

### Changed

- **Dual Noncommercial Licensing (Replacing Pre-Release Permissive Drafts)**:
  - Original software, scripts, tests, frontend code, runnable Python examples, and repository configuration (`scripts/`, `src/`, `tests/`, `examples/*.py`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`) are now licensed under official **PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)**, with the complete verbatim official text bundled in `LICENSES/PolyForm-Noncommercial-1.0.0.txt` (`https://polyformproject.org/licenses/noncommercial/1.0.0.txt`).
  - Original educational prose, primers, diagrams, exercises, full solutions, progressive Socratic hints (`data/tutor_hints.json`), JSON Schemas (`schemas/`), Agent Skill (`skills/`), structured datasets (`data/`), and documentation (`docs/`, `README*.md`, `examples/README.md`) are now licensed under **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (`CC-BY-NC-SA-4.0`)**, with the complete verbatim official legal code bundled in `LICENSES/CC-BY-NC-SA-4.0.txt` (`https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt`).
  - Compiled `dist/index.html` is explicitly marked as a composite artifact (`PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0`); removed superseded `LICENSES/MIT.txt` and `LICENSES/CC-BY-4.0.txt`.
  - Standardized `SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0` headers across all Python scripts (`scripts/*.py`, `examples/*.py`, `tests/*.py`) and frontend source files (`src/`).
- **Third-Party Preservation (Zero Unauthorized Relicensing)**:
  - Explicitly preserved `CODE_OF_CONDUCT.md` upstream attribution (`Contributor Covenant v2.1`, `Copyright © 2014–2020 Coraline Ada Ehmke`, `CC-BY-4.0`) without relicensing it under `CC-BY-NC-SA-4.0`.
  - Documented verbatim official license texts (`LICENSES/`), optional third-party verification libraries (`NumPy`, `SciPy`, `SymPy`, `jsonschema`), and all `20` external bibliographic references (`R01`–`R20`) with their exact original licenses untouched.
- **Public Maintainer & GitHub Publication Readiness (`Kralie/Math-Physics-Atlas`)**:
  - Updated maintainer, copyright (`Copyright (c) 2026 Kralie`), repository URLs (`https://github.com/Kralie/Math-Physics-Atlas`), citation metadata (`CITATION.cff`), PEP 621/639 metadata (`pyproject.toml`, `1.0.0rc4`), and reporting channels (`SECURITY.md`, `CODE_OF_CONDUCT.md`), removing all placeholder URLs, pre-launch placeholder notices, private contacts, and OSI open-source claims.
- **Automated Noncommercial Compliance Regression Locks**:
  - Upgraded `tests/verify_release_hygiene.py`, `tests/verify_html_app.py`, and `tests/verify_agent_interfaces.py` to enforce verbatim PolyForm & CC BY-NC-SA 4.0 legal texts, absence of superseded `MIT.txt`/`CC-BY-4.0.txt`, absence of OSI/open-source self-claims, absence of placeholder URLs or private contacts, complete SPDX headers across all code files, and intact third-party reference licenses.

---

## [1.0.0-rc.3] - 2026-12-26

This pre-release candidate elevates `math-physics-atlas` into an **Agent-Native Educational Resource** that AI tutoring agents can directly index, traverse, plan, and use for Socratic study companionship—with zero external runtime dependencies and strict anti-spoiler pedagogical guardrails—while preserving 100% of the offline human learning experience (`dist/index.html`, 14 textbook chapters, 16 interactive labs, 48-node DAG, and 44 quizzes).

### Added

- **Progressive Socratic Hint & Distractor Misconception Bank (`data/tutor_hints.json`)**:
  - Covers all `44` diagnostic quizzes (`Q01`–`Q44`, `8` `L0` + `36` `L1`–`L3`) with **`132` progressive 3-tier Socratic hints** (Level 1 conceptual nudge → Level 2 mathematical structure / boundary framing → Level 3 concrete strategy without revealing the answer key), **`132` distractor-specific misconception diagnostics** (exact 3 wrong options per quiz mapped to remediation prerequisite nodes), and **`44` post-mastery transfer probes**.
- **Unified Zero-Dependency Agent Query & Tutoring Engine (`scripts/atlas_core.py`)**:
  - Shared Python 3.9+ stdlib core powering curriculum indexing, bilingual search, 48-node / 108-edge prerequisite DAG traversal (`prereqs`, topological order, remediation backtracking), sectioned lesson retrieval (`lesson`), textbook chapter slicing (`chapter`), path & session-budgeted study planning (`plan`), external reference lookup (`refs`), and strict anti-spoiler quiz delivery / progressive hinting / attempt-gated checking (`quizzes`, `quiz`, `hint`, `check`).
- **Agent-Native CLI (`scripts/atlas_cli.py`)**:
  - `13` deterministic read-only subcommands (`catalog`, `search`, `node`, `prereqs`, `lesson`, `chapter`, `path`, `plan`, `quizzes`, `quiz`, `hint`, `check`, `refs`) supporting `--format json|md`, `--compact`, and structured JSON error reporting (`exit 2`).
- **Zero-Dependency Local MCP Stdio Server (`scripts/atlas_mcp.py`)**:
  - Implements Model Context Protocol (JSON-RPC 2.0 over `stdio`) supporting both NDJSON and `Content-Length` framing with zero external packages: exposes `13` read-only `tools/*` (`get_catalog` through `get_references`), `resources/*` (`atlas://catalog`, `atlas://llms.txt`, `atlas://paths`, plus resource templates `atlas://lessons/{unit_id}`, `atlas://nodes/{node_id}`, `atlas://chapters/{chapter_id}`), and `3` Socratic `prompts/*` (`socratic_tutor_session`, `diagnose_and_remediate`, `study_plan_coach`).
- **Portable Agent Skill (`skills/math-physics-tutor/SKILL.md` & `references/tool_reference.md`)**:
  - Drop-in tutoring workflow specification implementing the anti-spoiler Socratic loop ("never do the learner's thinking for them"): recursive prerequisite probing, staged hints, distractor-aware diagnosis, prerequisite backtracking, and post-mastery transfer checks.
- **Spoiler-Free Machine-Readable Distribution Artifacts & Draft 2020-12 JSON Schemas**:
  - `scripts/build.py` now deterministically emits **`dist/agent_catalog.json`** (spoiler-free curriculum/graph/path/quiz metadata catalog with zero answer keys or solutions) and **`dist/llms.txt`** (compact AI-agent directory index) alongside `dist/index.html`, `dist/atlas_data_bundle.json`, and `dist/textbook_compiled.md`.
  - Added three Draft 2020-12 JSON Schemas: `schemas/tutor_hints.schema.json`, `schemas/agent_catalog.schema.json`, and `schemas/tool_io.schema.json`.
- **Agent Out-of-the-Box Guide, End-to-End Demo & Automated E2E Verification Suite**:
  - Added `docs/AGENT_GUIDE.md` (CLI quickstart, MCP client configs, Skill installation, Socratic protocol, and anti-spoiler guarantees).
  - Added `examples/05_agent_socratic_tutoring_demo.py` (runnable multi-turn Socratic tutoring walkthrough over live CLI + MCP stdio processes).
  - Added `tests/verify_agent_interfaces.py` (zero-dependency end-to-end automated suite verifying `data/tutor_hints.json`, JSON Schemas, spoiler-free `dist/agent_catalog.json` & `dist/llms.txt`, all `13` CLI subcommands, live MCP stdio server in both NDJSON and `Content-Length` modes, anti-spoiler gating invariants, and Skill integrity).

### Changed

- **Build, Serve, Makefile & CI Integration**:
  - Updated `scripts/build.py` to require `data/tutor_hints.json` and check/emit all `5` deterministic `dist/` artifacts.
  - Updated `scripts/serve.py` static-asset allowlist to expose `schemas/` and `skills/` alongside `dist/`, `textbook/`, `data/`, `docs/`, and `examples/` while keeping `scripts/`, `tests/`, `.git/`, and dotfiles strictly `403 Forbidden`.
  - Updated `Makefile`, `.github/workflows/ci.yml`, `pyproject.toml`, `LICENSE`, `NOTICE`, `CITATION.cff`, `SOURCES_AND_LICENSES.md`, `SECURITY.md`, `README.md`, `README.en.md`, `examples/README.md`, `docs/ARCHITECTURE.md`, `docs/VERIFICATION.md`, and `tests/verify_release_hygiene.py` for `v1.0.0-rc.3` (all `5` test suites and `5` examples verified in CI across Python `3.9`–`3.12` and Linux/macOS/Windows).

---

## [1.0.0-rc.2] - 2026-12-26

This release candidate resolves all findings from the Deep Review and four-role independent audit remediation pass across licensing, pedagogy, offline UX, security, packaging determinism, and CI coverage (see [`docs/AUDIT_REPORT.md`](docs/AUDIT_REPORT.md)).

### Added

- **Complete Official CC BY 4.0 Legal Code (`LICENSES/CC-BY-4.0.txt`)**: Replaced the abridged summary with the complete, verbatim Creative Commons Attribution 4.0 International legal code (offline-ready and REUSE/SPDX compliant).
- **Single Source of Truth Versioning & Cross-Platform Line Endings**: Added `VERSION` (`1.0.0-rc.2`) and `.gitattributes` (`* text=auto eol=lf` plus explicit binary archive/image rules) so Windows, macOS, and Linux checkouts produce bit-for-bit identical archives.
- **Expanded 44-Item Balanced Quiz Bank (`8` `L0` + `36` `L1`–`L3`)**: Added `8` public-intuition `L0` diagnostic items covering `PR01`–`PR04` (`2` per primer, balanced `A/B/C/D = 2/2/2/2`) alongside the refreshed `36` graduate `L1`–`L3` items (`L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`, 100% synced between `data/atlas_content.json` and `textbook/08`).
- **7-Element Pedagogical Module Loop**: Added a dedicated public intuition hook (`公众直觉引子`) ahead of the six core blocks across modules to bridge curious general readers into formal derivations.
- **Offline Chapter Reader, Hash Routing & Local Bookmarks**: Upgraded `dist/index.html` with an embedded offline chapter reader modal (eliminating `file://` dead links), URL hash routing, and local bookmark persistence.
- **Cross-Platform CI Matrix & Release Determinism Gate**: Expanded `.github/workflows/ci.yml` to Python `3.9`, `3.10`, `3.11`, and `3.12` on Linux, added a cross-platform (`ubuntu-latest`, `macos-latest`, `windows-latest`) build + `scripts/serve.py` smoke job, and added automated `scripts/export_release.py` + `SHA256SUMS.txt` determinism checks.
- **English Reader Accessibility & Onboarding (`README.en.md`)**: Added a prominent Language Notice (`zh-CN` textbook/UI vs English metadata/docs/code comments), a 30-second Audience Entry Table (Curious Public vs STEM Graduate), GitHub Releases `.zip` quickstart instructions, and exact clickable relative Markdown links to `textbook/primers/PR01`–`PR04`.

### Changed

- **Knowledge Graph, Acyclic Connections & Learning Paths (`48` Nodes, `108` Edges, `5` Paths / `29` Steps)**:
  - Expanded `data/knowledge_graph_edges.csv` to `108` directed edges with `0` tier-monotonicity violations on prerequisite edges and fine-grained sub-node tiers (`M04-03`=`L2`, `M04-04`=`L3`, `M05-04`=`L2`).
  - Removed the `M11 ↔ M12` cycle in `data/atlas_content.json` `connections.prereqs`/`connections.next` so module-level connections form a strictly acyclic transpose DAG with `M01.connections.prereqs == []`.
  - Standardized `data/learning_paths.csv` to `5` paths / `29` steps total: unified `P0` (`8` steps / `12 h`: `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10`), inserted `M06` before `M10` in `P3` (`6` steps / `64 h`: `PR01 → M08 → M09 → M06 → M10 → M12`), distinguished interactive reading time (`~1.5–3 h`) from full rigorous self-study (`12–64 h`), and updated the path transition map (`P0 → P1 → P2 / P3 / P4`).
- **Primer Scope & Reference Alignment (`20` References `R01`–`R20`)**: Aligned `PR01`, `PR02`, and `PR04` summaries in `README.md` and `README.en.md` strictly to actual chapter prose (removing unbacked mentions of DFT spectral leakage and IQR outlier rules), synced `R08` (`PR02;M02;M04;M06;M07;M08;M10;M11`), `R04` (`CC BY-NC 4.0`), and `R01` (OpenStax Calculus Vol 1–3 including Vol 2 URL) across `data/verified_references.csv`, `textbook/09`, and `SOURCES_AND_LICENSES.md`.
- **Clean-Room Verification Suites (`tests/verify_math_physics.py`, `tests/verify_atlas_graph.py`)**: Added SPDX `MIT` headers, removed all internal/non-public hygiene terms, aligned module checks with RC2 textbook worked examples and `Q01`–`Q44`, added 16-kernel formula and edge-case verification (including Mikkola–Tanikawa Sundman Kepler, 3-state Nyquist, Cividis LUT, scale-invariant `κ₂`, and `barrierTunneling` overflow guard), and enforced strict 108-edge DAG, tier-monotonicity, 29-step path, and 20-reference sync gates.
- **Packaging & Metadata (`pyproject.toml`, `Makefile`, `scripts/export_release.py`)**:
  - Removed the broken `[build-system]` (`setuptools.build_meta`) section from `pyproject.toml` (documenting standalone Python 3.9+ stdlib execution without `pip install .`), bumped version to `1.0.0rc2`, and adopted PEP 639 SPDX fields (`license = "MIT AND CC-BY-4.0"`, `license-files = ["LICENSE", "LICENSES/*", "NOTICE"]`).
  - Upgraded `scripts/export_release.py` with an SPDX header, `VERSION` auto-reading, strict permission allowlist (`scripts/*.py` -> `0o755`, all others -> `0o644`; never reading host `st_mode`), full `.gitignore` exclusion parity, `SOURCE_DATE_EPOCH` support, automatic `scripts/build.py --check` preflight (with `--skip-build-check`), and default `./releases` output directory.
  - Upgraded `Makefile` to read `VERSION` dynamically and replace Unix-only `rm -rf` cleanup targets with cross-platform Python one-liners.
- **License Inventory & Governance (`LICENSE`, `NOTICE`, `SOURCES_AND_LICENSES.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`)**:
  - Explicitly mapped `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`, `docs/AUDIT_REPORT.md`, and separated `examples/README.md` (`CC-BY-4.0`) from `examples/*.py` (`MIT`).
  - Neutralized exclusion wording in `SOURCES_AND_LICENSES.md` and `CONTRIBUTING.md`.
  - Removed the inaccurate confidential GitHub Issues statement in `CODE_OF_CONDUCT.md` in favor of a pre-launch private reporting email / GitHub Private Reporting requirement.
  - Documented the hardened `scripts/serve.py` static-asset allowlist and HTTP `403` guard in `SECURITY.md` and `docs/ARCHITECTURE.md`, and updated `docs/ARCHITECTURE.md` (standard Markdown figure caption) and `docs/VERIFICATION.md` (44 quizzes, 108 edges, 29 path steps, 16-kernel cross-check, clean-room public tests, and deterministic archive byte-level checks).

---

## [1.0.0-rc.1] - 2026-12-26

### Added

- **Curriculum & Knowledge Graph (48 Nodes, 5 Learning Paths)**
  - **4 Standalone Original Primers (`PR01`–`PR04`)** providing self-contained entry bridges for curious general readers and STEM undergraduates (dimensional analysis & scaling, numerical error & discrete sampling, measurement uncertainty & honest visualization, and scientific reproducibility & statistical pitfalls).
  - **12 Core Modules (`M01`–`M12`)** spanning Linear Algebra (`M01`), Multivariable Calculus (`M02`), Vector Calculus (`M03`), Complex Analysis (`M04`), Probability & Statistics (`M05`), Fourier Mathematics (`M06`), ODEs & Dynamical Systems (`M07`), Classical Mechanics (`M08`), Thermodynamics & Statistical Physics (`M09`), Introductory Quantum Theory (`M10`), Advanced Scientific Measurement Thinking (`M11`), and Cross-Disciplinary Mathematical Isomorphisms (`M12`).
  - **5 Structured Learning Paths (`P0`–`P4`)**, including `P0` (Public Curiosity On-Ramp) and `P1`–`P4` (Graduate Mastery tracks), backed by an acyclic prerequisite DAG (`data/knowledge_graph_nodes.csv`, `data/knowledge_graph_edges.csv`, `data/learning_paths.csv`).
- **Open Textbook & Balanced Diagnostic Quiz Bank**
  - **10 Core Markdown Textbook Chapters (`textbook/00`–`09`)** and **4 Primer Chapters (`textbook/primers/PR01`–`PR04`)** with unified notation and CODATA physical constants.
  - **36 Balanced Diagnostic Quizzes (`Q01`–`Q36`)** synchronized across the interactive app and textbook (`L1`/`L2`/`L3` = `12`/`12`/`12`; answer keys `A`/`B`/`C`/`D` = `9`/`9`/`9`/`9`, audited against length-bias cues).
  - **20 Verified External Open References (`R01`–`R20`)** linking to authoritative open textbooks, university courses, and metrology standards (metadata links only; third-party texts are not redistributed).
- **Offline Interactive Web Application & Zero-Dependency Build System**
  - Modular frontend sources (`src/`) compiled by `scripts/build.py` (Python 3.9+ stdlib only) into a standalone offline `dist/index.html`, `dist/atlas_data_bundle.json`, and `dist/textbook_compiled.md`.
  - Strict offline Content Security Policy (CSP), zero external network calls, light/dark theme toggle, keyboard navigation & accessibility support, and JSON progress export/import.
  - Local preview server (`scripts/serve.py`) and reproducible release packager (`scripts/export_release.py` generating `.tar.gz`, `.zip`, and `SHA256SUMS.txt`).
- **Automated Verification Suites & Classroom Python Examples**
  - Four automated test suites in `tests/`: `verify_math_physics.py`, `verify_atlas_graph.py`, `verify_html_app.py`, and `verify_release_hygiene.py`.
  - Four runnable classroom Python scripts in `examples/` (`01`–`04`) runnable on Python 3.9+ standard library with optional NumPy/SciPy cross-checks.
- **Open-Source Governance & Dual Licensing**
  - Dual-licensed release: code under **MIT** (`LICENSES/MIT.txt`) and educational content & data under **CC-BY-4.0** (`LICENSES/CC-BY-4.0.txt`).
  - Bilingual GitHub documentation (`README.md` in Chinese, `README.en.md` in English), `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`, `Makefile`, `pyproject.toml`, GitHub Actions CI workflow, issue templates, and technical docs (`docs/ARCHITECTURE.md`, `docs/VERIFICATION.md`, `docs/AUDIT_REPORT.md`).
