# Verification & Quality Assurance Guide (`Kralie/Math-Physics-Atlas` v1.0.0-rc.4)

Every equation, interactive numerical kernel, knowledge-graph edge, accessibility contract, offline reader feature, AI-agent CLI/MCP/Skill tutoring contract, path-level noncommercial licensing boundary, and deterministic release archive in `Kralie/Math-Physics-Atlas` is backed by **five automated verification suites** under `tests/` and **five runnable benchmarks/demos** under `examples/`.

---

## 1. Overview of the Five Verification Suites

| Suite | Command | Dependencies | Scope |
| :--- | :--- | :--- | :--- |
| **1. Math, Physics & Quiz Verification** | `python3 -u tests/verify_math_physics.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Symbolic derivations, high-precision numerical checks across `PR01`–`PR04` & `M01`–`M12`, 16-kernel formula & edge-case checks, `examples/01`–`04` cross-checks, JSON schema & acyclic `connections` checks, **44-item quiz psychometric fairness** (`L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`, anti-length-bias), and textbook–JSON sync |
| **2. Knowledge Graph & Path Verification** | `python3 -u tests/verify_atlas_graph.py` | Python 3.9+ stdlib | 48-node integrity (`44 core + 4 primers`), `108`-edge endpoint validation, strict prerequisite DAG acyclicity (`prerequisite` & `prerequisite ∪ primer_for`), zero tier-monotonicity violations, acyclic `atlas_content.json` `connections`, 5-path / `29`-step (`P0`–`P4`) target resolution, and 20-reference (`R01`–`R20`) coverage & `textbook/09` sync |
| **3. Offline HTML App & 16-Kernel QA** | `python3 -u tests/verify_html_app.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Compiled `dist/index.html` HTML5 structure, strict offline CSP & zero remote URLs, embedded offline chapter reader modal, URL hash routing & bookmark hooks, JS lexical/DOM/ARIA accessibility checks, data-bundle parity, and **all 16 interactive JS numerical kernels cross-checked against SciPy/SymPy/NumPy** |
| **4. Agent-Native Interface & Anti-Spoiler E2E Suite** | `python3 -u tests/verify_agent_interfaces.py` | Python 3.9+ stdlib | `data/tutor_hints.json` (`44` items, `132` progressive hints, `132` distractor diagnostics, `44` transfer probes, `CC-BY-NC-SA-4.0`), Draft 2020-12 JSON Schemas, spoiler-free `dist/agent_catalog.json` & `dist/llms.txt`, all `13` CLI subcommands (`scripts/atlas_cli.py`), live MCP stdio JSON-RPC server (`scripts/atlas_mcp.py`, NDJSON + `Content-Length`, `13` tools, `resources/*`, `3` prompts), anti-spoiler gating (`attempt < 3` & premature reveal), and `skills/math-physics-tutor/` integrity |
| **5. Noncommercial Release Hygiene, Provenance & Archive Determinism** | `python3 -u tests/verify_release_hygiene.py` | Python 3.9+ stdlib | Deterministic build check (`scripts/build.py --check` across all `5` `dist/` outputs), `VERSION` Single Source of Truth parity across metadata files, complete verbatim `LICENSES/PolyForm-Noncommercial-1.0.0.txt` (`4,563` B) & `LICENSES/CC-BY-NC-SA-4.0.txt` (`20,850` B) checks, absence of superseded `MIT.txt`/`CC-BY-4.0.txt`, `Kralie/Math-Physics-Atlas` maintainer metadata, Contributor Covenant v2.1 `CC-BY-4.0` preservation on `CODE_OF_CONDUCT.md`, SPDX code-header coverage, zero private emails/placeholder slugs/OSI classifiers, relative Markdown link validation, hardened `scripts/serve.py` HTTP `200`/`403` guard test (including `/LICENSES/`, `/schemas/`, `/skills/`), and **byte-level deterministic archive verification** |

---

## 2. Verification Gates & Quantitative Tolerances

### 2.1 Mathematical & Physical Accuracy Tolerances (16-Kernel & Textbook Cross-Check)

| Verification Category | Method | Standard Tolerance |
| :--- | :--- | :--- |
| Symbolic algebraic / calculus identities | SymPy simplification (`simplify(lhs - rhs) == 0`) | Exact (`0`) |
| Closed-form special functions & eigenvalues (SVD, elliptic $K(m)$, tunneling $T(E)$) | Double-precision IEEE-754 cross-check vs SciPy/NumPy | $\le 10^{-12}$ (or $\le 10^{-10}$ for composite expressions) |
| Quadrature, FFT uncertainty products, & Fourier Gibbs convergence | Discrete grid vs analytical benchmark | $\le 10^{-8}$ (FFT/quadrature); asymptotic rate check for finite-$M$ series |
| Symplectic ODE integration (Velocity-Verlet & Mikkola–Tanikawa Sundman Kepler) | Energy drift bound, exact $L_z$ invariance, and $O(\Delta t^2)$ halving ratio | $|\Delta L_z| \le 10^{-12}$; Verlet $|\Delta E / E_0| < 10^{-4}$ at $\Delta t = 0.005$ (halving ratio $\in [3.8, 4.2]$); Mikkola–Tanikawa Sundman $|\Delta E / E| < 10^{-10}$ across $e \in \{0.0, 0.5, 0.9, 0.99\}$ |
| Metrology / statistics (correlated GUM, inter-lab $E_n$, DL/PM dark uncertainty $\tau$) | Direct formula check + Paule–Mandel secular residual $|Q(\tau_{\text{PM}}^2) - (n-1)|$ | $\le 10^{-10}$ |
| 16 Interactive Frontend Kernels (`PR01`–`PR04`, `M01`–`M12`) | Independent Python/SciPy/SymPy numerical reference vs JS kernel formulas | Exact match within floating-point or discretization bounds |

### 2.2 Psychometric, Socratic Hint & Curriculum Balance Gates (`44` Diagnostic Quizzes)

- **Coverage**: `4` standalone primers (`PR01`–`PR04`), `12` core modules (`M01`–`M12`), `48` knowledge graph nodes (`44 core + 4 primers`), `108` directed edges (`0` tier-monotonicity violations), `5` learning paths / `29` steps (`P0` 8 steps: `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10`; `P1` 6 steps; `P2` 5 steps; `P3` 6 steps: `PR01 → M08 → M09 → M06 → M10 → M12`; `P4` 4 steps), and `20` external references (`R01`–`R20`, links only).
- **Diagnostic Quiz Bank (`44` items total)**:
  - **Public `L0` tier (`8` items, `Q37`–`Q44`)**: `2` items per primer (`PR01`–`PR04`), uniform answer keys (`A/B/C/D = 2/2/2/2`), audited against length-bias cues.
  - **Graduate `L1`–`L3` tier (`36` items, `Q01`–`Q36`)**: equal stratification `L1 = 12`, `L2 = 12`, `L3 = 12` (1 per tier per core module), uniform answer keys (`A/B/C/D = 9/9/9/9`), strictly-longest correct option rate audited near the 25% random expectation.
  - **Overall balance**: `L0/L1/L2/L3 = 8/12/12/12` and `A/B/C/D = 11/11/11/11` across all 44 items.
  - **Triple synchronization**: `data/atlas_content.json`, `textbook/08`, and `data/tutor_hints.json` must stay synchronized on all 44 quiz IDs, stems, options, distractor sets, and valid node references.
- **Anti-Spoiler Pedagogical Invariants**: Zero answer keys or explanations appear in `dist/agent_catalog.json`, `dist/llms.txt`, `quizzes`, default `quiz`, `hint`, or `check` on wrong attempts with `attempt < 3` (or without explicit `reveal_on_wrong=True`).

### 2.3 Offline Security, Accessibility, Noncommercial Clean-Room Hygiene & Deterministic Archives

- **Zero External Network Calls**: No `http://` or `https://` `<script>`, `<link rel="stylesheet">`, `@import`, `fetch()`, or `XMLHttpRequest` targets inside `dist/index.html` (external URLs are permitted solely as inert reference citations in bibliography links with `rel="noopener noreferrer"`).
- **Strict CSP, Hardened `serve.py` & Read-Only Agent Interfaces**: Compiled `dist/index.html` embeds a restrictive `Content-Security-Policy` meta tag; `scripts/serve.py` serves allowlisted static assets over `127.0.0.1` with HTTP `200` and rejects disallowed paths (e.g., `scripts/`, `tests/`, dotfiles, traversal, directory listings) with HTTP `403`; `scripts/atlas_cli.py` and `scripts/atlas_mcp.py` perform zero writes and zero network calls.
- **Accessibility & Offline Reader**: Semantic landmarks, ARIA labels/live regions on interactive readouts, keyboard-accessible controls, embedded offline chapter reader modal, URL hash routing, and light/dark WCAG AA theme tokens verified in `tests/verify_html_app.py`.
- **Clean-Room Public Noncommercial Hygiene (Not OSI Open Source)**: Zero private paths, zero private emails, zero placeholder repository slugs, zero credential strings, zero ML/DL or proprietary hardware/device scope drift, complete verbatim official `LICENSES/PolyForm-Noncommercial-1.0.0.txt` and `LICENSES/CC-BY-NC-SA-4.0.txt`, preserved upstream Contributor Covenant v2.1 `CC-BY-4.0` attribution on `CODE_OF_CONDUCT.md`, zero OSI classifiers in `pyproject.toml`, and zero broken relative Markdown links.
- **Deterministic Archive Byte-Level Check**: `scripts/export_release.py` automatically runs `scripts/build.py --check`, enforces strict UNIX permission allowlists (`0755` for `scripts/*.py`, `0644` for all other files; never host `st_mode`), respects `SOURCE_DATE_EPOCH` and `.gitattributes` LF line endings, and produces bit-for-bit identical `.tar.gz`, `.zip`, and `SHA256SUMS.txt` outputs across repeated runs and OS environments.

---

## 3. Reproducing Verification Locally

### Quick Reproduction (All 5 Suites + Build Check + 5 Examples + Deterministic Release)

```bash
# Optional: create a virtual environment and install scientific verification deps
python3 -m pip install -r requirements-dev.txt

# 1. Verify deterministic build parity across all 5 dist/ outputs (zero third-party deps)
python3 scripts/build.py --check

# 2. Run all 5 automated verification suites
python3 -u tests/verify_math_physics.py
python3 -u tests/verify_atlas_graph.py
python3 -u tests/verify_html_app.py
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_release_hygiene.py

# 3. Run all 5 standalone classroom & agent-tutoring Python examples
python3 -u examples/01_svd_coupled_oscillator.py
python3 -u examples/02_fourier_gibbs_uncertainty.py
python3 -u examples/03_kepler_verlet_quantum_tunneling.py
python3 -u examples/04_pendulum_mismatch_dark_uncertainty.py
python3 -u examples/05_agent_socratic_tutoring_demo.py

# 4. Verify deterministic release export & SHA-256 parity
python3 scripts/export_release.py --out-dir ./releases
(cd releases && sha256sum -c SHA256SUMS.txt)
```

Or using `make`:

```bash
make check-build && make test && make examples && make release
```

---

## 4. Release-Candidate Verification History

### `v1.0.0-rc.4` Observed Verification Log (`436 / 436 PASS, 0 FAIL, 0 WARN`)

`v1.0.0-rc.4` (`Kralie/Math-Physics-Atlas`, public noncommercial candidate — **Not OSI Open Source**) requires `exit 0` (`0 FAIL`) across all seven release gates in CI (Linux Python `3.9`–`3.12` plus `ubuntu-latest`, `macos-latest`, and `windows-latest` cross-platform smoke checks). Local verification on the packaged `77`-file repository recorded:

| Verification Gate | Command | Recorded `rc.4` Result | Notes |
| :--- | :--- | :--- | :--- |
| Build Reproducibility | `python3 -B scripts/build.py --check` | **PASS** (`exit 0`) | Byte-identical `dist/index.html` (`935,288` B), `dist/atlas_data_bundle.json` (`652,566` B), `dist/textbook_compiled.md` (`341,980` B), `dist/agent_catalog.json` (`164,156` B), `dist/llms.txt` (`5,032` B) |
| Math, Physics & Quiz Suite | `python3 -B tests/verify_math_physics.py` | **161 / 161 PASS, 0 FAIL, 0 WARN** (`exit 0`) | `PR01`–`PR04`, `M01`–`M12`, `16`-kernel formulas & edge cases, `examples/01`–`04`, acyclic `connections`, `44`-item (`L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`) psychometric & textbook parity |
| Knowledge Graph & DAG Suite | `python3 -B tests/verify_atlas_graph.py` | **54 / 54 PASS, 0 FAIL, 0 WARN** (`exit 0`) | `48`-node / `108`-edge DAG acyclicity, `0` tier-monotonicity violations, `5`-path / `29`-step (`P0`–`P4`) integrity, `R01`–`R20` sync |
| Offline HTML App & Kernel QA | `python3 -B tests/verify_html_app.py` | **83 / 83 PASS, 0 FAIL** (`exit 0`) | Strict offline CSP, embedded `14`-chapter reader modal, WCAG 2.1 AA contrast, ARIA/keyboard UX, all `16` JS kernels cross-checked vs SciPy/SymPy |
| Agent-Native Interface & Anti-Spoiler Suite | `python3 -B tests/verify_agent_interfaces.py` | **76 / 76 PASS, 0 FAIL** (`exit 0`) | Draft 2020-12 `jsonschema` checks across all `3` schemas & `13` CLI tool responses, `data/tutor_hints.json` (`44` quizzes, `132` hints, `132` distractors, `CC-BY-NC-SA-4.0`, `0` leaks, `0` L0 ceiling violations), Chapter 08 redaction, non-oracle hints, live MCP stdio (NDJSON & `Content-Length`, `13` tools, `19` resources, `3` templates, `3` prompts, `-32602`/`-32700` fuzzing), and Agent Skill |
| Noncommercial Hygiene, Provenance & Archives | `python3 -B tests/verify_release_hygiene.py --require-archives` | **62 / 62 PASS, 0 FAIL** (`exit 0`) | `77` clean-room files (`0` `__pycache__`, `0` private emails, `0` placeholder slugs, `0` OSI classifiers), verbatim `LICENSES/PolyForm-Noncommercial-1.0.0.txt` (`4,563` B) & `LICENSES/CC-BY-NC-SA-4.0.txt` (`20,850` B), preserved Contributor Covenant v2.1 `CC-BY-4.0` on `CODE_OF_CONDUCT.md`, all code files SPDX-tagged, `0` broken links across `30` source `.md` files + compiled textbook, hardened `serve.py` `200`/`403` (including `/LICENSES/`), and byte-identical `.tar.gz`/`.zip`/`SHA256SUMS.txt` |
| Runnable Examples (`01`–`05`) | `examples/01..05_*.py` | **5 / 5 PASS** (`exit 0`) | `01`–`04` classroom math/physics benchmarks + `05` end-to-end CLI & live MCP Socratic tutoring demo |

See [`docs/AUDIT_REPORT.md`](AUDIT_REPORT.md) for the detailed independent audit and defect-remediation record across `v1.0.0-rc.1`, `v1.0.0-rc.2`, `v1.0.0-rc.3`, and `v1.0.0-rc.4`.

### Historical `v1.0.0-rc.3` Baseline Log (`429 / 429 PASS, 0 FAIL, 0 WARN`)

`v1.0.0-rc.3` (historical internal pre-release candidate, preserved untouched) recorded `429 / 429 PASS, 0 FAIL, 0 WARN` across all 5 suites (`161 + 54 + 83 + 76 + 55`), `5 / 5` examples PASS, and byte-identical deterministic archives (`77` repo files).

### Historical `v1.0.0-rc.2` Baseline Log

`v1.0.0-rc.2` achieved **`345 / 345 PASS, 0 FAIL`** across all 4 suites (`verify_math_physics.py` `161`, `verify_atlas_graph.py` `54`, `verify_html_app.py` `83`, `verify_release_hygiene.py --require-archives` `47`), `4 / 4` classroom examples PASS, and byte-identical deterministic archives (`63` repo files).

### Historical `v1.0.0-rc.1` Baseline Log

| Verification Gate | Command | Recorded `rc.1` Result | Notes |
| :--- | :--- | :--- | :--- |
| Build Reproducibility | `python3 scripts/build.py --check` | **PASS** (`exit 0`) | Byte-identical `dist/index.html` (497,755 B), `dist/atlas_data_bundle.json` (272,941 B), `dist/textbook_compiled.md` (298,796 B) |
| Math, Physics & Quiz Suite | `python3 -u tests/verify_math_physics.py` | **140 / 142 PASS, 0 FAIL, 2 WARN** (`exit 0`) | `M01`–`M12`, `PR01`–`PR04`, `examples/01`–`04`, `Q01`–`Q36` baseline |
| Knowledge Graph & DAG Suite | `python3 -u tests/verify_atlas_graph.py` | **40 / 41 PASS, 0 FAIL, 1 WARN** (`exit 0`) | 48 nodes, 105 edges, strict DAG, 5 paths, 20 refs |
| Offline HTML App & Kernel QA | `python3 -u tests/verify_html_app.py` | **63 / 63 PASS, 0 FAIL, 0 INFO** (`exit 0`) | Strict offline CSP, WCAG AA, JS lexer, 16 kernels cross-validated |
| Release Hygiene Suite | `python3 -u tests/verify_release_hygiene.py` | **0 FAIL** (`exit 0`) | Clean-room scan, metadata parity, 0 broken links, archive unpack |
| Classroom Examples (`01`–`04`) | `make examples` | **4 / 4 PASS** (`exit 0`) | Verified in NumPy/SciPy and pure Python stdlib modes |
| Release Archive Checksums | `python3 scripts/export_release.py --out-dir ../releases` | **PASS** (`exit 0`) | Deterministic `.tar.gz`, `.zip`, and `SHA256SUMS.txt` |
