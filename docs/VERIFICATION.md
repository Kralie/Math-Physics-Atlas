# Verification & Quality Assurance Guide (`Kralie/Math-Physics-Atlas` v2.0.0-rc.4)

Every equation, interactive numerical kernel, high-school bridge self-check problem, knowledge-graph edge, accessibility contract, offline reader & lightbox feature, 51-asset media provenance checksum & license check, AI-agent CLI/MCP/Skill anti-spoiler contract, path-level noncommercial licensing boundary, and deterministic release archive in `Kralie/Math-Physics-Atlas` is backed by **five automated verification suites** under `tests/` and **five runnable benchmarks/demos** under `examples/`.

---

## 1. Overview of the Five Verification Suites (`v2.0.0-rc.4`)

| Suite | Command | Dependencies | Scope |
| :--- | :--- | :--- | :--- |
| **1. Math, Physics, Bridges & Quiz Verification** | `python3 -u tests/verify_math_physics.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Symbolic derivations & high-precision numerical checks across `PR01`–`PR04`, `M01`–`M12` (including `v2.0.0-rc.4` `M06` two-point hand-calculation bridge `f₂(π/2)=2/3, f₂(π/6)=5/6` and `±1`/`±2` `M=4,16,45` jump-vs-plateau Gibbs invariance), all `12` self-check arithmetic items in `B01`–`B06` (`data/bridge_courses.json`), `16`-unit `data/lesson_guides.json` structural checks, `16`-kernel formula & edge-case checks, `examples/01`–`04` cross-checks, acyclic `connections`, **44-item quiz psychometric fairness** (`L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`, anti-length-bias), and textbook–JSON sync |
| **2. Knowledge Graph, Bridges & Path Verification** | `python3 -u tests/verify_atlas_graph.py` | Python 3.9+ stdlib | **54-node** integrity (`44 core + 4 primers + 6 L0 bridges B01-01..B06-01`), **149-edge** endpoint validation (`41` `bridge_for` edges 100% synced with `bridge_courses.json` `unlocksModules`), strict DAG acyclicity on `prerequisite`, `prerequisite ∪ primer_for`, and `prerequisite ∪ primer_for ∪ bridge_for`, zero tier-monotonicity violations (`tier(src) <= tier(tgt)`), acyclic `atlas_content.json` `connections`, **6-path / 39-step** (`P0`–`P5`, including 10-step `P5` starting `PR01 → B01 → ...` with 0 inversions), and 20-reference (`R01`–`R20`) coverage & `textbook/09` sync |
| **3. Offline HTML App, Editorial UI & 16-Kernel QA** | `python3 -u tests/verify_html_app.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Compiled `dist/index.html` HTML5 structure, strict offline CSP & zero remote `<script>`/`<link>`/`<img>` URLs, zero `light-dark()`, WCAG 2.1 AA contrast, ARIA/keyboard UX, embedded **20-chapter** reader modal, **51-asset** `mediaDataUris` (`data:image/...;base64,...`), `bridges` (`6`), `lessonGuides` (`16` with `symbolGlossary`, `zeroSkipDerivations`, `poeLab`), `media` (`51`), `54` nodes / `149` edges / `39` path steps, lightbox/bridge/POE hooks, cross-unit 3-layer POE anti-spoiler gating (`#sec-poe-lab` before `#sec-derivations`, neutral 48 preset titles, `M06` fixed y-axis `[-1.45, +1.45]` & collapsible advanced panel), `diag_pr03_uncertainty_budget` correlation-sign accuracy, zero raw LaTeX braces across UI JSON including `media`, lightweight `dist/atlas_data_bundle.json` parity, and **all 16 JS numerical kernels cross-checked against SciPy/SymPy/NumPy** |
| **4. Agent-Native Interface & Anti-Spoiler E2E Suite** | `python3 -u tests/verify_agent_interfaces.py` | Python 3.9+ stdlib | `data/tutor_hints.json` (`44` items, `132` progressive hints, `132` distractor diagnostics, `44` transfer probes, `CC-BY-NC-SA-4.0`), Draft 2020-12 JSON Schemas, spoiler-free `dist/agent_catalog.json` (`54` nodes, `149` edges, `6` paths, `20` chapters) & `dist/llms.txt`, CLI (`catalog`..`refs` plus `bridges`, `bridge B01`, `media --unit M06`), live MCP stdio (`atlas_list_bridges`, `atlas_get_bridge`, `atlas_list_media` + 13 core tools, NDJSON + `Content-Length`, `resources/*`, `3` prompts), `2.0.0-rc.4` version parity, anti-spoiler enforcement on `Q01`–`Q44`, `B01`–`B06` `<details>` & `selfCheckQuiz`, and `M01`/`M06` `lesson_guide.poeLab` (`predictAnswerIndex`/`checkAnswerIndex`/`explainSynthesis`/`presets[].hint` withheld by default), and `skills/math-physics-tutor/` integrity |
| **5. Noncommercial Hygiene, 51-Asset Media Provenance & Archives** | `python3 -u tests/verify_release_hygiene.py` | Python 3.9+ stdlib | Deterministic build check (`scripts/build.py --check`), `VERSION == 2.0.0-rc.4` parity across `pyproject.toml` (`2.0.0rc4`), `CITATION.cff`, `CHANGELOG.md`, `README*.md`, `NOTICE`, `SOURCES_AND_LICENSES.md`, `dist/index.html`; **51/51 media disk existence, exact byte length & SHA-256 checksum verification**; **strict third-party license compliance** on all `38` `assets/media/*` files (ZERO `SA`, `NC`, `ND`, `GFDL`, `Fair`, `GPL`, `Copyrighted`; non-empty `author`, `license`, `source_url`; 100% documented in `SOURCES_AND_LICENSES.md` alongside all `13` original SVGs); verbatim `LICENSES/PolyForm-Noncommercial-1.0.0.txt` & `LICENSES/CC-BY-NC-SA-4.0.txt`; zero private paths/emails/placeholders/OSI misclaims; zero broken Markdown links; hardened `serve.py` HTTP `200`/`403`; and **byte-level deterministic archive verification** (`math-physics-atlas-v2.0.0-rc.4.{tar.gz,zip}`) |

---

## 2. Verification Gates & Quantitative Tolerances

### 2.1 Mathematical & Physical Accuracy Tolerances (16-Kernel, Bridges & Textbook Cross-Check)

| Verification Category | Method | Standard Tolerance |
| :--- | :--- | :--- |
| Symbolic algebraic / calculus identities | SymPy simplification (`simplify(lhs - rhs) == 0`) | Exact (`0`) |
| Closed-form special functions & eigenvalues (SVD, elliptic $K(m)$, tunneling $T(E)$) | Double-precision IEEE-754 cross-check vs SciPy/NumPy | $\le 10^{-12}$ (or $\le 10^{-10}$ for composite expressions) |
| Quadrature, FFT uncertainty products, & Fourier Gibbs convergence | Discrete grid vs analytical benchmark | $\le 10^{-8}$ (FFT/quadrature); asymptotic rate check for finite-$M$ series |
| Symplectic ODE integration (Velocity-Verlet & Mikkola–Tanikawa Sundman Kepler) | Energy drift bound, exact $L_z$ invariance, and $O(\Delta t^2)$ halving ratio | $|\Delta L_z| \le 10^{-12}$; Verlet $|\Delta E / E_0| < 10^{-4}$ at $\Delta t = 0.005$ (halving ratio $\in [3.8, 4.2]$); Mikkola–Tanikawa Sundman $|\Delta E / E| < 10^{-10}$ across $e \in \{0.0, 0.5, 0.9, 0.99\}$ |
| Metrology / statistics (correlated GUM, inter-lab $E_n$, DL/PM dark uncertainty $\tau$) | Direct formula check + Paule–Mandel secular residual $|Q(\tau_{\text{PM}}^2) - (n-1)|$ | $\le 10^{-10}$ |
| High-school bridge self-check quizzes (`B01`–`B06`, 12 items) | Independent Python arithmetic & analytical verification | Exact (`0` or `< 1e-12`) |
| 16 Interactive Frontend Kernels (`PR01`–`PR04`, `M01`–`M12`) | Independent Python/SciPy/SymPy numerical reference vs JS kernel formulas | Exact match within floating-point or discretization bounds |

### 2.2 Curriculum, Bridges, POE Guides & Psychometric Balance Gates

- **Coverage (`v2.0.0-rc.4`)**: `4` standalone primers (`PR01`–`PR04`), `6` high-school zero-jump bridges (`B01`–`B06`), `12` core modules (`M01`–`M12`), `54` knowledge graph nodes (`44 core + 4 primers + 6 L0 bridges`), `149` directed edges (`55 prerequisite`, `41 bridge_for`, `22 primer_for`, `20 tool_for`, `11 analogy`; `0` tier-monotonicity violations), `6` learning paths / `39` steps (`P0` 8, `P1` 6, `P2` 5, `P3` 6, `P4` 4, `P5` 10), `20` textbook chapters, `16` deep lesson guides with 3-layer anti-spoiler POE labs, `51` verified visual assets, and `20` external references (`R01`–`R20`, links only).
- **Diagnostic Quiz Bank (`44` items total)**:
  - **Public `L0` tier (`8` items, `Q37`–`Q44`)**: `2` items per primer (`PR01`–`PR04`), uniform answer keys (`A/B/C/D = 2/2/2/2`), audited against length-bias cues.
  - **Graduate `L1`–`L3` tier (`36` items, `Q01`–`Q36`)**: equal stratification `L1 = 12`, `L2 = 12`, `L3 = 12`, uniform answer keys (`A/B/C/D = 9/9/9/9`), strictly-longest correct option rate audited near the 25% random expectation.
  - **Overall balance**: `L0/L1/L2/L3 = 8/12/12/12` and `A/B/C/D = 11/11/11/11` across all 44 items, triple-synced across `data/atlas_content.json`, `textbook/08`, and `data/tutor_hints.json`.
- **Anti-Spoiler Pedagogical Invariants**: Zero answer keys or explanations appear in `dist/agent_catalog.json`, `dist/llms.txt`, `quizzes`, default `quiz`, `hint`, `check` on wrong attempts with `attempt < 3`, default `bridge` (`selfCheckQuiz`), `B01`–`B06` `<details>` drawers, or default `lesson` (`lesson_guide.poeLab`, withholding `predictAnswerIndex`, `checkAnswerIndex`, `predictExplanation`, `checkExplanation`, `explainSynthesis`, and `presets[].hint`).

### 2.3 Offline Security, Visual Media License Compliance & Deterministic Archives

- **Zero External Network Calls**: No `http://` or `https://` `<script>`, `<link rel="stylesheet">`, `<img src=...>`, `@import`, `fetch()`, or `XMLHttpRequest` targets inside `dist/index.html`. All 51 figures embed locally via `ATLAS_DATA.mediaDataUris` (`data:image/...;base64,...`).
- **Strict Third-Party Media Compliance**: Every file in `assets/media/` (`38` Wikimedia Commons assets) is verified on disk for exact byte length and SHA-256 checksum, MUST carry a permissive compatible license (`Public domain`, `CC0`, `CC BY 2.0/2.5/3.0/4.0` — rejecting any `SA`, `NC`, `ND`, `GFDL`, `Fair`, `GPL`, or `Copyrighted` license), MUST preserve original author/license/source URL verbatim without relicensing, and MUST be explicitly listed in `SOURCES_AND_LICENSES.md` alongside all `13` original SVG diagrams (`assets/diagrams/*`).
- **Clean-Room Public Noncommercial Hygiene (Not OSI Open Source)**: Zero private paths, zero private emails, zero placeholder repository slugs, zero credential strings, complete verbatim official `LICENSES/PolyForm-Noncommercial-1.0.0.txt` and `LICENSES/CC-BY-NC-SA-4.0.txt`, preserved upstream Contributor Covenant v2.1 `CC-BY-4.0` attribution on `CODE_OF_CONDUCT.md`, zero OSI classifiers in `pyproject.toml`, and zero broken relative Markdown links.
- **Deterministic Archive Byte-Level Check**: `scripts/export_release.py` automatically runs `scripts/build.py --check`, enforces strict UNIX permission allowlists (`0755` for `scripts/*.py`, `0644` for all other files), respects `SOURCE_DATE_EPOCH` and `.gitattributes` LF line endings, and produces bit-for-bit identical `math-physics-atlas-v2.0.0-rc.4.tar.gz`, `math-physics-atlas-v2.0.0-rc.4.zip`, and `SHA256SUMS.txt`.

---

## 3. Reproducing Verification Locally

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
python3 -u tests/verify_release_hygiene.py --require-archives
```

Or using `make`:

```bash
make check-build && make test && make examples && make release
```

---

## 4. Release-Candidate Verification History

### `v2.0.0-rc.4` Verification Gate Matrix

`v2.0.0-rc.4` (`Kralie/Math-Physics-Atlas`, public noncommercial candidate — **Not OSI Open Source**) builds directly on `v2.0.0-rc.2` (54-node / 149-edge / 6-path `39`-step / 20-chapter / 51-asset architecture) to close three Windows + Microsoft Edge offline-acceptance findings and cross-unit POE leaks (`507 / 507 PASS, 0 FAIL, 0 WARN` across all 5 suites with `--require-archives`, plus `5 / 5` runnable examples):
- **Math/Physics (`tests/verify_math_physics.py`, `178 / 178 PASS`)**: Preserves the `M06` two-point hand-calculation bridge ($f_2(\pi/2)=2/3$, $f_2(\pi/6)=5/6$, Leibniz plateau $\pi/4 \times 4/\pi = 1.0$) and `M=4, 16, 45` `±1`/`±2` Gibbs scaling checks, and replaces glibc-specific exact rounding checks in `PR02` (central difference optimal valley & roundoff rebound) and `PR01` (`1 - cos x` cancellation) with cross-platform IEEE-754 error envelopes and 5-point U-curve monotonicity checks (verified across Windows UCRT / macOS Apple `libm` / Linux `glibc` via ±2 ULP perturbation stress testing).
- **Offline App & Data (`tests/verify_html_app.py`, `105 / 105 PASS`)**: Locks POE Section 4 ahead of Derivations Section 5, full pre-Predict gating of Steps 2–4 (`.poe-operate-gated`, `.poe-observe-gated`, `.poe-explain-gated` wrapping presets, `#lab-mount` sliders/readouts, observe list, synthesis, and `#poe-check-host`) in CSS and DOM with `inert` + `requestAnimationFrame` canvas redraw on unlock, truthful `M06` active-`M` Parseval energy feedback (eliminating `"即使把 M 拖到 45"` conflation), neutral non-spoiling titles across all 48 POE presets and 16 labs, and zero raw LaTeX braces across UI JSON.
- **Agent Interfaces (`tests/verify_agent_interfaces.py`, `96 / 96 PASS`)**: Locks `2.0.0-rc.4` version parity across CLI `catalog` and MCP `initialize`, `M06` hand-calculation bridge visibility, default redaction of `predictAnswerIndex`, `checkQuestion`, `checkOptions`/`checkChoices`, `checkAnswerIndex`, `predictExplanation`, `checkExplanation`, `explainSynthesis`, and `presets[].hint` (`0` pre-reveal leak of `8.95%` / `+0.1790`), plus an all-16-unit MCP default POE redaction sweep.
- **Knowledge Graph (`tests/verify_atlas_graph.py`, `59 / 59 PASS`) & Noncommercial Release Hygiene (`tests/verify_release_hygiene.py --require-archives`, `69 / 69 PASS`)**: Verifies all `54` nodes, `149` edges, `51` media checksums/licenses, verbatim dual noncommercial licenses, hardened `serve.py` `200`/`403`, and byte-identical `v2.0.0-rc.4` archives.
- **Empirical Scope Disclosure**: `v2.0.0-rc.2` underwent user-executed offline Windows + Microsoft Edge inspection (which motivated the three `rc.3` fixes); automated verification covers symbolic/numerical accuracy, offline integrity, and protocol enforcement, while **real high-school student testing has not been performed yet**.

### Historical `v2.0.0-rc.2`, `v2.0.0-rc.1` & `v1.0.0-rc.4` Baselines

- **`v2.0.0-rc.2`**: `499 / 499 PASS` (`188 + 59 + 101 + 91 + 60` / `--require-archives` `62`) and `5 / 5` examples PASS; introduced `M06` two-point hand-calculation bridge (`2/3`, `5/6`), neutral fixed-axis `M = 4/16/45` comparison, `±2` vs `±1` check, and initial 3-layer POE gating.

- **`v2.0.0-rc.1`**: Expanded all five suites to lock the 54-node / 149-edge / 6-path (`39`-step) / 20-chapter curriculum, 6 high-school bridges (`B01`–`B06`), 16 POE lesson guides, 51 verified visual assets (exact byte/SHA-256/license compliance & `SOURCES_AND_LICENSES.md` parity), base64 offline media embedding, and expanded 16-tool CLI/MCP anti-spoiler contracts.

`v1.0.0-rc.4` (`77`-file packaged repository) recorded `436 / 436 PASS, 0 FAIL, 0 WARN` across all five suites:

| Verification Gate | Command | Recorded `rc.4` Result | Notes |
| :--- | :--- | :--- | :--- |
| Build Reproducibility | `python3 -B scripts/build.py --check` | **PASS** (`exit 0`) | Byte-identical `dist/index.html` (`935,288` B), `dist/atlas_data_bundle.json` (`652,566` B), `dist/textbook_compiled.md` (`341,980` B), `dist/agent_catalog.json` (`164,156` B), `dist/llms.txt` (`5,032` B) |
| Math, Physics & Quiz Suite | `python3 -B tests/verify_math_physics.py` | **161 / 161 PASS, 0 FAIL, 0 WARN** (`exit 0`) | `PR01`–`PR04`, `M01`–`M12`, `16`-kernel formulas & edge cases, `examples/01`–`04`, `44`-item psychometric & textbook parity |
| Knowledge Graph & DAG Suite | `python3 -B tests/verify_atlas_graph.py` | **54 / 54 PASS, 0 FAIL, 0 WARN** (`exit 0`) | `48`-node / `108`-edge DAG acyclicity, `0` tier violations, `5`-path / `29`-step (`P0`–`P4`), `R01`–`R20` sync |
| Offline HTML App & Kernel QA | `python3 -B tests/verify_html_app.py` | **83 / 83 PASS, 0 FAIL** (`exit 0`) | Strict offline CSP, embedded `14`-chapter reader modal, WCAG 2.1 AA contrast, all `16` JS kernels cross-checked |
| Agent-Native Interface & Anti-Spoiler Suite | `python3 -B tests/verify_agent_interfaces.py` | **76 / 76 PASS, 0 FAIL** (`exit 0`) | Draft 2020-12 schemas, `44` hint profiles, Chapter 08 redaction, non-oracle hints, live MCP stdio (`13` tools), Agent Skill |
| Noncommercial Hygiene, Provenance & Archives | `python3 -B tests/verify_release_hygiene.py --require-archives` | **62 / 62 PASS, 0 FAIL** (`exit 0`) | `77` clean-room files, verbatim `PolyForm-Noncommercial-1.0.0.txt` & `CC-BY-NC-SA-4.0.txt`, `0` broken links, `serve.py` `200`/`403`, deterministic archives |
| Runnable Examples (`01`–`05`) | `examples/01..05_*.py` | **5 / 5 PASS** (`exit 0`) | `01`–`04` classroom math/physics benchmarks + `05` end-to-end CLI & live MCP demo |

See [`docs/AUDIT_REPORT.md`](AUDIT_REPORT.md) for the detailed independent audit and defect-remediation record across `v1.0.0-rc.1` through `v2.0.0-rc.4`.

### Historical `v1.0.0-rc.3` / `v1.0.0-rc.2` / `v1.0.0-rc.1` Baselines

- **`v1.0.0-rc.3`**: `429 / 429 PASS, 0 FAIL, 0 WARN` (`161 + 54 + 83 + 76 + 55`), `5 / 5` examples PASS, deterministic `77`-file archives.
- **`v1.0.0-rc.2`**: `345 / 345 PASS, 0 FAIL` (`161 + 54 + 83 + 47`), `4 / 4` examples PASS, deterministic `63`-file archives.
- **`v1.0.0-rc.1`**: Initial foundational baseline (`140/142` math/physics, `40/41` graph, `63/63` HTML, `0 FAIL` hygiene, `4/4` examples).
