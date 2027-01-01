# Verification & Quality Assurance Guide (`Kralie/Math-Physics-Atlas` v3.0.0-rc.1)

Every equation, interactive numerical kernel, high-school bridge self-check problem, knowledge-graph edge & 4-pillar backbone invariant, accessibility contract, offline reader & lightbox feature, 3-layer progressive depth & JIT bridge drawer UX, 51-asset media provenance checksum & license check, AI-agent CLI/MCP/Skill anti-spoiler & adaptive scaffolding contract, zero-code-change template portability contract, path-level noncommercial licensing boundary, and deterministic release archive in `Kralie/Math-Physics-Atlas` is backed by **six automated verification suites** under `tests/` and **five runnable benchmarks/demos** under `examples/`.

---

## 1. Overview of the Six Verification Suites (`v3.0.0-rc.1`)

| Suite | Command | Dependencies | Scope |
| :--- | :--- | :--- | :--- |
| **1. Math, Physics, Bridges & Quiz Verification** | `python3 -u tests/verify_math_physics.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Symbolic derivations & high-precision numerical checks across `PR01`–`PR04`, `M01`–`M12` (including `M06` two-point hand-calculation bridge `f₂(π/2)=2/3, f₂(π/6)=5/6` and `±1`/`±2` `M=4,16,45` jump-vs-plateau Gibbs invariance, cross-platform IEEE-754 envelopes for `PR01`/`PR02`), all `12` self-check arithmetic items in `B01`–`B06`, `16`-unit `data/lesson_guides.json` structural checks, `16`-kernel formula & edge-case checks, `examples/01`–`04` cross-checks, **44-item quiz psychometric fairness** (`L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`, anti-length-bias), and textbook–JSON sync |
| **2. Knowledge Graph, Backbone, Bridges & Path Verification** | `python3 -u tests/verify_atlas_graph.py` | Python 3.9+ stdlib | **54-node** integrity (`44 core + 4 primers + 6 L0 bridges B01-01..B06-01`), **149-edge** endpoint validation (`41` `bridge_for` edges 100% synced with `bridge_courses.json`), strict DAG acyclicity & `0` tier-monotonicity violations, **6-path / 39-step** (`P0`–`P5`), `20`-reference (`R01`–`R20`) sync, **and `v3.0.0-rc.1` `data/curriculum_architecture.json` integrity**: `4` pillars (`PL1`–`PL4`), `22`-unit `unitRegistry` (`11` backbone + `5` branch + `6` bridge), `16` spoiler-safe `curiositySparks`, `3` `routeTemplates`, exact `51`-edge `transitiveShortcuts` verification against graph reachability, and zero pre-lab spoilers in `spoilerSafeBlindSpot` |
| **3. Offline HTML App, Anti-Aversion UX & 16-Kernel QA** | `python3 -u tests/verify_html_app.py` | Python 3.9+, `numpy`, `scipy`, `sympy` | Compiled `dist/index.html` HTML5 structure, strict offline CSP & zero remote URLs, zero `light-dark()`, WCAG 2.1 AA contrast (light min `4.57:1`, dark min `6.39:1`), ARIA/keyboard UX, `20`-chapter embedded reader, `51`-asset `mediaDataUris`, **v3.0.0-rc.1 anti-aversion UX**: 4 featured Curiosity Sparks on Home, 3-level Semantic Zoom (`#graph-semantic-zoom`, default `pillar`) + Hide `51` Transitive Shortcuts (`#toggle-hide-shortcuts`), 3-Layer Progressive Depth (`#depth-layer-bar`: `spark`/`rigor`/`horizon`) orthogonal to `strictPredictMode`, Zero-Shame Inline JIT Bridge Drawers (`.jit-escape-drawer`), 3-tier Socratic Quiz hints (`ATLAS_DATA.tutorHints`), Aha! Discovery Log (`discoveryLog`) + JSON export/import round-trip, zero `M06` pre-lab leaks, and **all 16 JS numerical kernels cross-checked against SciPy/SymPy/NumPy** |
| **4. Agent-Native Interface, Adaptive Scaffolding & Anti-Spoiler Suite** | `python3 -u tests/verify_agent_interfaces.py` | Python 3.9+ stdlib | `data/tutor_hints.json` (`44` items, `132` hints, `132` distractors, `44` transfer probes), Draft 2020-12 JSON Schemas (`tutor_hints`, `agent_catalog`, `tool_io`, `template_manifest`, `curriculum_architecture`), spoiler-free `dist/agent_catalog.json` & `dist/llms.txt`, CLI (`20` commands including `backbone`, `route`, `sparks`, `scaffold`, canonical `--domain bridge`), live MCP stdio (`20` tools, `29` static resources, `5` prompts, NDJSON + `Content-Length`), `3.0.0-rc.1` version parity, strict anti-spoiler enforcement across `Q01`–`Q44`, `B01`–`B06`, all `16` `poeLab` units, `sparks`, and `scaffold(l4)` (`answer_revealed=False`, `0` target-quiz leaks, `UNIT_QUIZ_MISMATCH`), plus `examples/05_agent_socratic_tutoring_demo.py` |
| **5. Manifest-Driven Template Contract & Portability Suite** | `python3 -u tests/verify_template_contract.py` | Python 3.9+ stdlib | Production `template_manifest.json` + `data/curriculum_architecture.json` Draft 2020-12 schema validation & cross-reference parity, plus **zero-code-change domain portability test**: instantiating a synthetic `Statistical Ecology 0.1.0-toy` domain (with non-default `domain="ecology"`, custom `rootDir`, and custom redaction rules) in a temp directory and running `AtlasEngine`, `AtlasMCPServer`, `personalize_route`, `adaptive_scaffold`, and `scripts/build.py` cleanly |
| **6. Noncommercial Hygiene, 51-Asset Media Provenance & Archives** | `python3 -u tests/verify_release_hygiene.py` | Python 3.9+ stdlib | Deterministic build check (`scripts/build.py --check`), `VERSION == 3.0.0-rc.1` parity across `pyproject.toml` (`3.0.0rc1`), `CITATION.cff`, `CHANGELOG.md`, `README*.md`, `NOTICE`, `SOURCES_AND_LICENSES.md`, `template_manifest.json`, `dist/index.html`; **51/51 media disk existence, exact byte length & SHA-256 verification**; strict third-party license compliance on all `38` `assets/media/*` files; verbatim `PolyForm-Noncommercial-1.0.0.txt` & `CC-BY-NC-SA-4.0.txt`; zero private paths/emails/placeholders/OSI misclaims; zero broken Markdown links; hardened `serve.py` HTTP `200`/`403`; and **byte-level deterministic archive verification** (`math-physics-atlas-v3.0.0-rc.1.{tar.gz,zip}`) |

---

## 2. Verification Gates & Quantitative Tolerances

### 2.1 Mathematical & Physical Accuracy Tolerances (16-Kernel, Bridges & Textbook Cross-Check)

| Verification Category | Method | Standard Tolerance |
| :--- | :--- | :--- |
| Symbolic algebraic / calculus identities | SymPy simplification (`simplify(lhs - rhs) == 0`) | Exact (`0`) |
| Closed-form special functions & eigenvalues (SVD, elliptic $K(m)$, tunneling $T(E)$) | Double-precision IEEE-754 cross-check vs SciPy/NumPy | $\le 10^{-12}$ (or $\le 10^{-10}$ for composite expressions) |
| Quadrature, FFT uncertainty products, & Fourier Gibbs convergence | Discrete grid vs analytical benchmark | $\le 10^{-8}$ (FFT/quadrature); asymptotic rate check for finite-$M$ series |
| Symplectic ODE integration (Velocity-Verlet & Mikkola–Tanikawa Sundman Kepler) | Energy drift bound, exact $L_z$ invariance, and $O(\Delta t^2)$ halving ratio | $|\Delta L_z| \le 10^{-12}$; Verlet $|\Delta E / E_0| < 10^{-4}$ at $\Delta t = 0.005$; Mikkola–Tanikawa Sundman $|\Delta E / E| < 10^{-10}$ across $e \in \{0.0, 0.5, 0.9, 0.99\}$ |
| Metrology / statistics (correlated GUM, inter-lab $E_n$, DL/PM dark uncertainty $\tau$) | Direct formula check + Paule–Mandel secular residual $|Q(\tau_{\text{PM}}^2) - (n-1)|$ | $\le 10^{-10}$ |
| High-school bridge self-check quizzes (`B01`–`B06`, 12 items) | Independent Python arithmetic & analytical verification | Exact (`0` or `< 1e-12`) |
| 16 Interactive Frontend Kernels (`PR01`–`PR04`, `M01`–`M12`) | Independent Python/SciPy/SymPy numerical reference vs JS kernel formulas | Exact match within floating-point or discretization bounds |

### 2.2 Curriculum, Backbone, Anti-Spoiler & Template Invariants

- **Coverage (`v3.0.0-rc.1`)**: `4` pillars (`PL1`–`PL4`), `11` backbone units, `5` elective branches, `6` JIT bridges (`B01`–`B06`), `54` knowledge graph nodes, `149` directed edges (`51` transitive shortcuts flagged cleanly in `curriculum_architecture.json`, `0` tier-monotonicity violations), `6` legacy paths (`39` steps) + `3` adaptive route templates (`15m_spark`, `2h_sprint`, `full_mastery`), `16` curiosity sparks + blind-spot/real-world lenses, `20` textbook chapters, `51` verified visual assets, and `20` open references (`R01`–`R20`).
- **Diagnostic Quiz Bank (`44` items total)**: `L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`, triple-synced across `data/atlas_content.json`, `textbook/08`, and `data/tutor_hints.json`.
- **Anti-Spoiler Pedagogical Invariants**: Zero answer keys, explanations, or post-lab `textbookBlindSpot` leaks appear in `dist/agent_catalog.json`, `dist/llms.txt`, `quizzes`, default `quiz`, `hint`, `scaffold` (`l0`–`l4`), `sparks`, `check` on wrong attempts with `attempt < 3`, default `bridge`, `B01`–`B06` `<details>` drawers, or `lesson --strict-predict-first` across all `16` units.
- **Zero External Network Calls & Strict Noncommercial Hygiene**: Zero remote `<script>`/`<link>`/`<img>` URLs in `dist/index.html`; `51/51` base64-embedded assets; `38/38` Wikimedia Commons assets strictly permissive (`PD`/`CC0`/`CC BY`, never relicensed); verbatim official `LICENSES/PolyForm-Noncommercial-1.0.0.txt` and `LICENSES/CC-BY-NC-SA-4.0.txt`.

---

## 3. Reproducing Verification Locally

```bash
# Optional: create a virtual environment and install scientific verification deps
python3 -m pip install -r requirements-dev.txt

# 1. Verify deterministic build parity across all 5 dist/ outputs (zero third-party deps)
python3 scripts/build.py --check

# 2. Run all 6 automated verification suites
python3 -u tests/verify_math_physics.py
python3 -u tests/verify_atlas_graph.py
python3 -u tests/verify_html_app.py
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_template_contract.py
python3 -u tests/verify_release_hygiene.py

# 3. Run all 5 standalone classroom & agent-tutoring Python examples
python3 -u examples/01_svd_coupled_oscillator.py
python3 -u examples/02_fourier_gibbs_uncertainty.py
python3 -u examples/03_kepler_verlet_quantum_tunneling.py
python3 -u examples/04_pendulum_mismatch_dark_uncertainty.py
python3 -u examples/05_agent_socratic_tutoring_demo.py

# 4. Verify deterministic release export & SHA-256 parity
python3 scripts/export_release.py --out-dir ../releases
(cd ../releases && sha256sum -c SHA256SUMS.txt)
python3 -u tests/verify_release_hygiene.py --require-archives
```

Or using `make`:

```bash
make check-build && make test && make examples && make release
```

---

## 4. Release-Candidate Verification History

### `v3.0.0-rc.1` Verification Gate Matrix

`v3.0.0-rc.1` (`Kralie/Math-Physics-Atlas`, public source-available noncommercial candidate — **Not OSI Open Source**) adds a 6th verification suite (`tests/verify_template_contract.py`) and expands graph, HTML, Agent, and hygiene gates to lock all five Deep Review innovations while preserving 100% of `v2.0.0-rc.4` mathematical, visual, and anti-spoiler guarantees:

- **Math/Physics (`tests/verify_math_physics.py`)**: `178 / 178 PASS` (`0 FAIL`, `0 WARN`).
- **Knowledge Graph & Backbone (`tests/verify_atlas_graph.py`)**: `65 / 65 PASS` (`0 FAIL`, `0 WARN`) — adds 6 v3 pillar/backbone/shortcut/spark structural checks.
- **Offline HTML App & Anti-Aversion UX (`tests/verify_html_app.py`)**: `119 / 119 PASS` (`0 FAIL`) — adds 14 v3 UX, depth-layer orthogonality, JIT drawer, Socratic hint, `discoveryLog` round-trip, and post-audit P0/P1/P2 regression checks; light WCAG min `4.57:1`, dark WCAG min `6.39:1`.
- **Agent Interfaces & Adaptive Scaffolding (`tests/verify_agent_interfaces.py`)**: `111 / 111 PASS` (`0 FAIL`) — adds 15 v3 `backbone`, `route`, `sparks`, `scaffold`, `--domain bridge`, 44-quiz L4 anti-spoiler sweep, `UNIT_QUIZ_MISMATCH`, pre-lab `real_world_lens` gating, and 20-tool / 29-resource / 5-prompt MCP checks.
- **Template Contract & Portability (`tests/verify_template_contract.py`)**: `15 / 15 PASS` (`0 FAIL`) — 6 production manifest/architecture checks + 9 zero-code-change synthetic `Statistical Ecology 0.1.0-toy` domain portability checks (including dynamic MCP `domain='ecology'`, custom `rootDir`/`redactionChapterIds`, and `scripts/build.py` build portability).
- **Noncommercial Hygiene, Media Provenance & Deterministic Archives (`tests/verify_release_hygiene.py --require-archives`)**: `69 / 69 PASS` (`0 FAIL`) — clean-room noncommercial audit, 51-asset provenance, live `serve.py` security, and byte-for-byte `.zip`/`.tar.gz`/`SHA256SUMS.txt` parity (`557 / 557` total checks across all 6 suites + `5 / 5` standalone examples).

### Historical `v2.0.0-rc.4` through `v1.0.0-rc.1` Baselines

- **`v2.0.0-rc.4`**: `507 / 507 PASS, 0 FAIL, 0 WARN` (`178 + 59 + 105 + 96 + 69` with `--require-archives`) and `5 / 5` examples PASS; introduced dual-mode `🔒 严格先预测` vs `📖 自由自学浏览` same-page post-lab gating (`0` pre-predict `M06` leaks) and CLI/MCP `--strict-predict-first`.
- **`v2.0.0-rc.2`**: `499 / 499 PASS` and `5 / 5` examples PASS; introduced `M06` two-point hand-calculation bridge (`2/3`, `5/6`), fixed-axis `M = 4/16/45`, and initial 3-layer POE gating.
- **`v2.0.0-rc.1`**: Expanded all five suites to lock the 54-node / 149-edge / 6-path (`39`-step) / 20-chapter curriculum, 6 bridges (`B01`–`B06`), 16 POE lesson guides, 51 verified visual assets, and 16-tool CLI/MCP contracts.
- **`v1.0.0-rc.4`**: `436 / 436 PASS, 0 FAIL, 0 WARN` (`161 + 54 + 83 + 76 + 62`) across `77` clean-room noncommercial files (`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`).
- **`v1.0.0-rc.3`**: `429 / 429 PASS` (`161 + 54 + 83 + 76 + 55`), `5 / 5` examples PASS.
- **`v1.0.0-rc.2`**: `345 / 345 PASS` (`161 + 54 + 83 + 47`), `4 / 4` examples PASS.
- **`v1.0.0-rc.1`**: Initial foundational baseline (`140/142` math/physics, `40/41` graph, `63/63` HTML, `0 FAIL` hygiene, `4/4` examples).

See [`docs/AUDIT_REPORT.md`](AUDIT_REPORT.md) and [`docs/DEEP_REVIEW_V3_REPORT.md`](DEEP_REVIEW_V3_REPORT.md) for full independent audit and innovation logs.
