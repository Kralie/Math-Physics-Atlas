# Contributing to `Kralie/Math-Physics-Atlas`

Thank you for helping make foundational mathematics, physics, and scientific measurement freely accessible for noncommercial learning and rigorously verified. By participating in this repository, you agree to abide by our [Code of Conduct](CODE_OF_CONDUCT.md).

## Project Scope & Clean-Room Rules

To keep `Math-Physics-Atlas` focused, durable, and legally clean for learners and educators, all contributions must adhere to these boundaries:

1. **Pure Foundational Scope**: Contributions must focus on generic academic mathematics, classical/statistical/quantum physics, and scientific measurement/metrology principles. Do **not** add machine learning / deep learning curricula or domain-specific proprietary hardware or device-level engineering designs.
2. **Clean-Room Authorship & Third-Party Respect**: All text, derivations, diagrams, code, and quizzes submitted to this repository must be original work (or explicitly compatible material with full original license and attribution preserved; never relicense third-party works without permission). External textbooks, courses, and standards (`R01`–`R20`) are cited strictly via bibliographic metadata and external links—never copy or redistribute third-party copyrighted figures or chapters.
3. **Offline-First & Zero Telemetry**: Do not introduce external CDNs, remote fonts, web trackers, third-party JavaScript bundlers, or required Python runtime packages. Build, serve, and release scripts must run on **Python 3.9+ standard library only**.

---

## Types of Contributions

### 1. Mathematical & Physical Errata
Found a sign error, subtle notation mismatch, boundary-condition oversight, unit error, or numerical bug?
- Open an issue using the **[Mathematical or Physical Errata](.github/ISSUE_TEMPLATE/math-errata.md)** template at <https://github.com/Kralie/Math-Physics-Atlas/issues>, or submit a PR directly.
- Every numerical or symbolic fix should include a corresponding regression assertion in `tests/verify_math_physics.py`.
- Keep `data/atlas_content.json` and `textbook/` strictly synchronized—never fix an equation in one without checking the other.

### 2. New Worked Examples & Classroom Scripts
Classroom Python scripts live in `examples/`. New examples should:
- Use timeless, domain-neutral physics or math prototypes (oscillators, pendulums, Fourier waves, orbits, quantum wells, metrology intercomparisons).
- Run cleanly on **Python 3.9+ standard library** (optional NumPy/SciPy cross-checks are encouraged via `try: import ... except ImportError:` graceful fallback).
- Include the `# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0` header.
- State explicit SI or dimensionless units, parameter conventions (e.g., elliptic integral parameter $m = \sin^2(\theta_0/2)$), and include self-checking `assert` statements so CI verifies numerical correctness.

### 3. Accessibility, i18n & Offline UX Improvements
We welcome improvements to keyboard navigation, screen-reader announcements (`aria-live`, semantic landmarks), high-contrast light/dark color tokens, reduced-motion support (`prefers-reduced-motion`), mobile readability, and internationalization (e.g., English translations of the Simplified Chinese textbook prose and UI).
- Never weaken the strict Content Security Policy (CSP) in `src/templates/`.
- Avoid unsafe `innerHTML` interpolation of user-supplied data (especially imported progress JSON or URL hash parameters).

### 4. Quiz Bank Additions & Psychometric Fairness Rules
All **44 diagnostic items** (`8` `L0` public intuition items + `36` `L1`–`L3` graduate items) enforce strict psychometric fairness checks in `tests/verify_math_physics.py`:
- **Difficulty balance**: `8` `L0` primer items (`2` per primer `PR01`–`PR04`) plus equal distribution across `L1` (intuition & conceptual, `12`), `L2` (quantitative & modeling, `12`), and `L3` (boundary conditions, failure modes, and synthesis, `12`).
- **Answer-key balance**: Equal distribution across `A`, `B`, `C`, and `D` (`2/2/2/2` in `L0`; `9/9/9/9` in `L1`–`L3`; `11/11/11/11` overall).
- **Anti-length-bias rule**: The correct option must not systematically be the longest or most detailed choice (strictly-longest correct option rate should stay near the 25% chance baseline).
- **Triple synchronization & anti-spoiler discipline**: Every quiz update must keep `data/atlas_content.json`, `textbook/08_分层题库与全解解析.md`, and `data/tutor_hints.json` strictly synchronized on stem, options, key, explanation, 3 progressive hints (zero unique-answer spoilers), 3 distractor misconception diagnostics, and `L0`-only remediation bounds for primer items (`Q37`–`Q44`).

---

## Development Workflow & Required Verification

1. **Fork & Branch**: Create a focused feature or fix branch from `main`.
2. **Edit Source Files Only**: Edit files under `data/`, `src/`, `textbook/`, `scripts/`, `schemas/`, `skills/`, `examples/`, `tests/`, or `docs/`. Do **not** hand-edit generated files in `dist/`; always regenerate them via `scripts/build.py`.
3. **Code Style & Line Endings**:
   - Follow `.editorconfig` and `.gitattributes` (UTF-8, strict LF line endings across all OSes, 4-space Python indentation, 2-space JSON/HTML/CSS/JS/YAML indentation).
   - Keep Python code typed, PEP 8 compliant, and compatible with Python 3.9+.
   - Keep frontend JavaScript and Agent CLI/MCP tooling (`scripts/atlas_core.py`, `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`) self-contained and zero-dependency.
4. **Version Bump Discipline**:
   - Update `VERSION` (Single Source of Truth) along with synchronized references in `template_manifest.json`, `data/curriculum_architecture.json`, `pyproject.toml`, `CITATION.cff`, `CHANGELOG.md`, `LICENSE`, `NOTICE`, `SOURCES_AND_LICENSES.md`, `skills/math-physics-tutor/SKILL.md`, and `README*.md`.
5. **Run Full Verification Before Opening a PR**:

```bash
# Install optional scientific verification libraries (NumPy, SciPy, SymPy, jsonschema)
python3 -m pip install -r requirements-dev.txt

# 1. Rebuild all 5 dist/ artifacts and verify deterministic output
make build
make check-build

# 2. Run all 6 automated verification suites
make test

# 3. Run all 5 standalone classroom & agent-tutoring Python examples
make examples

# 4. Verify deterministic release archive export
make release
```

All six verification suites (`verify_math_physics.py`, `verify_atlas_graph.py`, `verify_html_app.py`, `verify_agent_interfaces.py`, `verify_template_contract.py`, `verify_release_hygiene.py`), `scripts/build.py --check`, `scripts/export_release.py`, and all five examples must pass with **exit code 0** before merge.

---

## Licensing of Contributions (Source-Available Noncommercial — Not OSI Open Source)

`Kralie/Math-Physics-Atlas` is released under a **dual noncommercial licensing model** (not OSI-approved Open Source):

- **Original Software, Scripts, Tests & Repository Configuration** (`scripts/`, `src/`, `tests/`, `examples/*.py`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`): **PolyForm Noncommercial License 1.0.0 (`PolyForm-Noncommercial-1.0.0`)** (`LICENSES/PolyForm-Noncommercial-1.0.0.txt`).
- **Original Educational Content, Diagrams, Exercises, Hints, Schemas, Template Manifest, Agent Skill & Datasets** (`textbook/`, `template_manifest.json`, `data/`, `schemas/`, `skills/`, `docs/`, `examples/README.md`, `README*.md`, and governance docs other than `CODE_OF_CONDUCT.md`): **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International (`CC-BY-NC-SA-4.0`)** (`LICENSES/CC-BY-NC-SA-4.0.txt`).
- **Preserved Upstream Governance Text**: `CODE_OF_CONDUCT.md` is adapted from Contributor Covenant v2.1 under its original `CC-BY-4.0` upstream terms.

By submitting a pull request, you confirm that your contribution is your original work (or properly attributed compatible material with no unauthorized relicensing) and that you agree to license your original code changes under `PolyForm-Noncommercial-1.0.0` and your original educational text/diagram/exercise/data/schema/skill changes under `CC-BY-NC-SA-4.0`.
