# Math-Physics Atlas

> **Version**: `v1.0.0-rc.4` · **Maintainer**: [Kralie](https://github.com/Kralie) · [中文版 README](README.md) · [Agent Integration Guide](docs/AGENT_GUIDE.md)

> **Language Notice:** The textbook prose (`textbook/`), the 44-item diagnostic quiz bank (`8` L0 + `36` L1–L3), the progressive Socratic hints (`data/tutor_hints.json`), and the offline `dist/index.html` user interface are currently authored in **Simplified Chinese (`zh-CN`)**. English repository metadata, bilingual concept titles, documentation (`README.en.md`, `docs/`, `LICENSE`, `NOTICE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`), JSON Schemas (`schemas/`), Agent Skill interfaces (`skills/math-physics-tutor/`), and Python code/test comments are provided, and noncommercial internationalization (i18n) / translation contributions are warmly welcomed.

**Math-Physics Atlas** is a **public, zero-dependency, 100% offline** interactive knowledge graph, textbook, classroom lab suite, and **Agent-Native Socratic tutoring resource** for foundational mathematics, classical/statistical/quantum physics, and scientific measurement thinking. It is built for **STEM undergraduates/graduate students**, **curious general or interdisciplinary readers**, and **AI tutoring agents** that need verifiable curriculum grounding without spoiling answers for learners.

Every topic relies exclusively on timeless academic classroom prototypes (coupled oscillators, punctured-plane irrotational vortices, RLC phasors, square-wave Gibbs overshoot, symplectic Kepler orbits, Carnot cycles, 1D quantum barrier tunneling, nonlinear pendulum model bias, and inter-laboratory dark uncertainty $\tau$), structured around a consistent **7-element pedagogical loop**: *public intuition hook -> one-line intuition -> core equations & derivations -> toggleable worked examples -> validity & failure boundaries -> common misconceptions & counterexamples -> cross-disciplinary isomorphisms*.

---

## 30-Second Offline Quickstart (Choose Your Track)

Download the original ZIP from the [complete archive](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4-archive) assets, or the source from the [rc.4 release](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v1.0.0-rc.4). Extract it to use the textbook and Agent interface.

No Node.js, no frontend bundler, no internet connection, and zero telemetry:

| Audience | Fastest Zero-Friction Entry | Recommended First Step |
| :--- | :--- | :--- |
| **Curious Public / Interdisciplinary Readers** | Download and extract the latest `math-physics-atlas-v1.0.0-rc.4.zip` archive from **GitHub Releases**, then double-click `dist/index.html` (no `git` or terminal required) | Start **`P0` (Public Curiosity On-Ramp)**: read `PR01 → PR02 → PR03 → PR04` in the built-in offline chapter reader, tour `M01/M05/M08/M10`, and try the `8` `L0` intuition quizzes |
| **STEM Undergraduates / Graduates / Instructors** | Clone the repository and launch `python3 scripts/serve.py --port 8000` (or open `dist/index.html`), pairing the textbook with `examples/` scripts and `tests/` verification suites | Follow **`P1 → P2/P3/P4`** with hand derivations, complete all `36` `L1`–`L3` diagnostic quizzes, and run the reproducible Python classroom benchmarks |
| **AI Tutoring Agents / Agent Clients** | Connect via the zero-dependency CLI (`scripts/atlas_cli.py`), local MCP stdio server (`scripts/atlas_mcp.py`), portable Skill (`skills/math-physics-tutor/SKILL.md`), or spoiler-free catalogs (`dist/agent_catalog.json`, `dist/llms.txt`) | Follow [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) and [`skills/math-physics-tutor/SKILL.md`](skills/math-physics-tutor/SKILL.md) to run DAG prerequisite planning, 3-tier Socratic hinting, and distractor diagnosis without solving problems for the learner |

### Option A: Download Release `.zip` & Open Directly in Any Browser (Zero Commands)
Download and unzip `math-physics-atlas-v1.0.0-rc.4.zip` from GitHub Releases, then double-click or open the compiled single-file offline web application:

```text
dist/index.html
```

> **Zero Dead Links on `file://`:** `dist/index.html` includes **URL hash routing**, **local bookmarks**, and an **embedded offline chapter reader modal**, so every primer and textbook chapter opens directly in-app even when opened from local disk (`file://`) with no web server.

### Option B: Local Offline Preview Server (Python 3.9+ Standard Library)
```bash
git clone https://github.com/Kralie/Math-Physics-Atlas.git
cd Math-Physics-Atlas
python3 scripts/serve.py --port 8000
# Open http://127.0.0.1:8000/
```

### Option C: Zero-Dependency AI Tutoring Agent Integration (CLI / MCP / Skill)
```bash
# 1. Structured CLI (13 read-only subcommands; --format json|md and --compact)
python3 scripts/atlas_cli.py catalog --format md
python3 scripts/atlas_cli.py search "tunneling" --limit 5
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,PR02,M01 --max-minutes 90
python3 scripts/atlas_cli.py lesson M10 --section intuition
python3 scripts/atlas_cli.py quiz Q30                            # Spoiler-free by default (answer & explanation withheld)
python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B        # Progressive 3-tier Socratic hints
python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1    # Misconception diagnosis + prerequisite backtrack

# 2. Launch zero-dependency local MCP stdio server (NDJSON & Content-Length framing)
python3 scripts/atlas_mcp.py

# 3. Run the multi-turn Socratic Agent E2E walkthrough (live CLI + live MCP stdio)
python3 -u examples/05_agent_socratic_tutoring_demo.py
```

See [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md) and [skills/math-physics-tutor/SKILL.md](skills/math-physics-tutor/SKILL.md) for MCP client configurations, tool/resource/prompt specifications, JSON Schemas, and anti-spoiler guarantees.

### Rebuild & Package from Source (Zero Third-Party Dependencies)
```bash
# Compile all 5 outputs: dist/index.html, atlas_data_bundle.json, textbook_compiled.md, agent_catalog.json, llms.txt
python3 scripts/build.py

# Automatically run build --check and export deterministic archives (.tar.gz, .zip, SHA256SUMS.txt) into ./releases/
python3 scripts/export_release.py
# Optional custom output directory: python3 scripts/export_release.py --out-dir ../releases
```

---

## Key Features

- **Zero-Network Offline, Built-In Chapter Reader & Strict CSP**: No CDN fonts, remote scripts, backend servers, or analytics. `dist/index.html` supports URL hash routing, local bookmarks, and an embedded offline chapter reader modal, working identically via `file://` or loopback `scripts/serve.py`.
- **Four-Layer Zero-Dependency Agent-Native Interface (Strict Anti-Spoiler Guardrails)**:
  - **Machine-Readable Catalogs & Draft 2020-12 Schemas**: Spoiler-free `dist/agent_catalog.json`, `dist/llms.txt`, and `schemas/*.schema.json`;
  - **Structured CLI (`scripts/atlas_cli.py`)**: 13 read-only subcommands with deterministic JSON/Markdown output and structured exit-code-2 errors;
  - **Zero-Dependency Local MCP Stdio Server (`scripts/atlas_mcp.py`)**: Exposes 13 read-only `tools/*`, 19 static `resources/*` + 3 URI templates, and 3 Socratic `prompts/*` over JSON-RPC 2.0 (`stdio`) with zero third-party SDKs;
  - **Portable Agent Skill (`skills/math-physics-tutor/`) & Socratic Hint Bank (`data/tutor_hints.json`)**: `132` progressive 3-tier hints, `132` distractor misconception diagnostics mapped to prerequisite remediation nodes, and `44` post-mastery transfer probes—withholding answers and redacting Chapter 08 solutions by default so agents guide learners rather than doing their homework.
- **Accessibility First**: Semantic HTML5 landmarks, keyboard navigation across graph/tabs/sliders/quizzes, ARIA live textual readouts alongside plots, WCAG-aware light/dark themes, and `prefers-reduced-motion` support.
- **Portable Learner Progress**: Study progress, bookmarks, and quiz state stay locally in browser `localStorage` with one-click JSON export and schema-validated import.
- **48-Node / 108-Edge Acyclic Knowledge Graph (DAG)**: `44` core concept nodes across `M01`–`M12` plus `4` original primers (`PR01`–`PR04`) linked by `108` directed edges, verified cycle-free on prerequisite edges with zero tier-monotonicity violations.
- **44 Psychometrically Balanced Diagnostic Quizzes (`8` `L0` Public + `36` `L1`–`L3` Graduate)**: Synchronized 100% between app, textbook, and `data/tutor_hints.json` (`L0/L1/L2/L3 = 8/12/12/12`; balanced answer keys `A/B/C/D = 11/11/11/11`; audited against option-length cues).

---

## 5 Structured Learning Paths (`P0`–`P4`, 29 Steps) & Path Transition Map

> **Two Study-Time Metrics:**
> - **Interactive Browsing & Exploration (`~1.5–3 h` per path):** Reading public intuition hooks, experimenting with interactive simulation sliders, and taking quick quizzes inside `dist/index.html`.
> - **Full Rigorous Self-Study (`12–64 h` per path):** Working through hand derivations, reading full textbook chapters, running `examples/` Python scripts, and consulting external public references (`R01`–`R20`).

| Path | Track Name | Audience | Steps / Full Self-Study Hours | Sequence |
| :---: | :--- | :--- | :---: | :--- |
| **P0** | Public Curiosity On-Ramp | Curious general readers, interdisciplinary learners & early undergraduates (zero-calculus entry) | 8 steps / 12 h (~2.5 h interactive) | `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10` (last 4 as intuition tour) |
| **P1** | Core Mathematics & Analytical Foundations | STEM learners building rigorous linear algebra, calculus, complex & probability foundations | 6 steps / 50 h | `PR01 → M01 → M02 → M03 → M04 → M05` |
| **P2** | Frequency Domain, Dynamical Systems & Numerical Bridge | Learners modeling oscillations, spectra, ODE stability & numerical discretization | 5 steps / 44 h | `PR02 → M04 → M06 → M07 → M12` |
| **P3** | Classical Physics, Statistical Mechanics, Quantum & Unified Bridges | Self-learners unifying analytical mechanics, thermodynamics, Fourier/quantum theory & isomorphisms | 6 steps / 64 h | `PR01 → M08 → M09 → M06 → M10 → M12` |
| **P4** | Scientific Measurement Thinking & Reproducible Research | Experimentalists and graduate researchers mastering metrology, covariance & reproducibility | 4 steps / 38 h | `PR03 → PR04 → M05 → M11` |

### Path Transition Map (`P0 → P1 → P2 / P3 / P4`)

```text
P0 (Zero-Calculus Public On-Ramp: PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10)
  │  Build dimensional, numerical, probabilistic & physical intuition
  ▼
P1 (Core Mathematics Base: PR01 → M01 Linear Algebra → M02/M03 Calculus → M04 Complex → M05 Probability)
  ├──► P2 (Frequency & Dynamics: PR02 → M04 → M06 Fourier → M07 ODEs → M12 Bridges)
  ├──► P3 (Physics & Unified View: PR01 → M08 Mechanics → M09 Thermo/Stat → M06 Fourier → M10 Quantum → M12 Bridges)
  └──► P4 (Scientific Measurement: PR03 → PR04 → M05 Statistics → M11 Advanced Measurement)
```

> **Cross-Path Jump-Read Note:** `P0` starts with all four standalone `L0` primers (`PR01`–`PR04`) followed by an intuition tour of `M01/M05/M08/M10` without multivariable calculus prerequisites, whereas `P2`, `P3`, and `P4` assume basic calculus/linear-algebra readiness or familiarity with `P1` (readers may jump back to `P1` whenever formal derivations are needed).

---

## Curriculum Overview: 4 Primers + 12 Core Modules

### 4 Standalone Original Primers (`PR01`–`PR04`, Tier `L0`)

| ID | Topic | Scope | Chapter |
| :---: | :--- | :--- | :--- |
| **PR01** | Dimensional Analysis, Scaling Laws & Order-of-Magnitude Thinking | Dimensional homogeneity, Buckingham $\Pi$, surface-to-volume scaling, log/dB scales, Fermi estimation & 1D Taylor truncation/catastrophic cancellation | [PR01_量纲尺度与数量级思维.md](textbook/primers/PR01_量纲尺度与数量级思维.md) |
| **PR02** | Numerical Error, Finite Differences & Discrete Sampling Primer | IEEE 754 float64 precision, finite-difference truncation–rounding U-curve, composite trapezoidal $O(h^2)$ vs Simpson $O(h^4)$ quadrature, Runge interpolation oscillation & Chebyshev nodes, Nyquist sampling aliasing | [PR02_数值误差与离散采样入门.md](textbook/primers/PR02_数值误差与离散采样入门.md) |
| **PR03** | Measurement Basics, Uncertainty & Honest Data Visualization | Accuracy vs precision, $1/\sqrt{n}$ scaling, GUM Type A/B budgets & SD/SEM/CI error bars | [PR03_测量不确定度与诚实图表入门.md](textbook/primers/PR03_测量不确定度与诚实图表入门.md) |
| **PR04** | Scientific Reproducibility & Statistical Intuition Pitfalls | Repeatability vs computational/cross-lab reproducibility, $p$-values & Bayesian base-rate false positive report probability (FPRP), multiple-testing FWER/Bonferroni, correlation vs causation, Simpson's paradox & reproducibility checklist | [PR04_科学可复现性与统计直觉防坑.md](textbook/primers/PR04_科学可复现性与统计直觉防坑.md) |

### 12 Core Modules (`M01`–`M12`)

| Module | Domain | Core Topics & Prototypes | Textbook |
| :---: | :---: | :--- | :---: |
| **M01** | `math` | Linear Algebra: basis change, Hermitian/symmetric spectral theorem, SVD, condition number, coupled oscillators | [textbook/01](textbook/01_线性代数_变换谱分解与SVD.md) |
| **M02** | `math` | Multivariable Calculus: Jacobian linearization, Hessian classification, monkey saddle, Lagrange multipliers, variations | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M03** | `math` | Vector Calculus: grad/div/curl, Green/Gauss/Stokes theorems & punctured-plane irrotational vortex counterexample | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M04** | `math` | Complex Analysis: Euler's formula, RLC impedance phasors & conjugate power, Cauchy–Riemann & residue theorem | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M05** | `math` | Probability & Statistics: Bayes updates, covariance matrices, LLN/CLT & Cauchy counterexample, MLE boundaries | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M06** | `math` | Fourier Mathematics: orthogonal series, 8.949% Wilbraham–Gibbs overshoot, Parseval energy & time–frequency uncertainty | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M07** | `math` | ODEs & Dynamical Systems: $\tau$–$\Delta$ phase plane, $\zeta < 1/\sqrt{2}$ resonance threshold & stiff ODE stability | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M08** | `physics` | Classical Mechanics: least action, Noether's theorem, Kepler effective potential & symplectic Verlet, tennis-racket theorem | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M09** | `physics` | Thermodynamics & Statistical Physics: four laws, Carnot bound, free-expansion entropy, partition functions & Maxwell speed | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M10** | `physics` | Introductory Quantum Theory: Hilbert space, commutator uncertainty, infinite-well beats & all-regime barrier tunneling | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |
| **M11** | `measurement` | Advanced Scientific Measurement: pendulum model mismatch, correlated GUM covariance, inter-lab $E_n$ & dark uncertainty $\tau$ | [textbook/07](textbook/07_科学测量思维进阶.md) |
| **M12** | `bridge` | Cross-Disciplinary Isomorphisms: Hermitian eigenmodes $O(1/N^2)$ continuum limit, Green/transfer duality & variational unity | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |

> Also included: [textbook/00](textbook/00_前言与全书符号约定.md) (Preface & Unified Notation), [textbook/08](textbook/08_分层题库与全解解析.md) (44 Balanced Quizzes with Full Solutions: `8` L0 + `36` L1–L3), and [textbook/09](textbook/09_原始公开参考来源与延伸阅读.md) (20 Verified External Public References `R01`–`R20`).

---

## Repository Structure

```text
Math-Physics-Atlas/
├── VERSION                      # Single Source of Truth semantic version (1.0.0-rc.4)
├── .gitattributes               # Cross-platform LF line-ending & binary archive rules
├── README.md / README.en.md     # Chinese & English documentation
├── CHANGELOG.md                 # Keep a Changelog history (v1.0.0-rc.4)
├── CONTRIBUTING.md              # Contribution, errata, accessibility & quiz fairness rules
├── CODE_OF_CONDUCT.md           # Contributor Covenant v2.1 (upstream CC-BY-4.0 preserved)
├── SECURITY.md                  # Offline CSP/XSS, serve.py allowlist, read-only MCP & errata policy
├── Makefile                     # Cross-platform build, check-build, serve, agent-cli/mcp, test, examples, release
├── pyproject.toml               # PEP 621/639 metadata (zero runtime dependencies; non-PyPI standalone repo)
├── requirements-dev.txt         # Optional scientific verification deps (NumPy/SciPy/SymPy)
├── LICENSES/                    # Official verbatim PolyForm-Noncommercial-1.0.0.txt & CC-BY-NC-SA-4.0.txt
├── data/                        # Canonical atlas_content.json, tutor_hints.json + 4 CSV tables
├── schemas/                     # Draft 2020-12 JSON Schemas (tutor_hints, agent_catalog, tool_io)
├── skills/                      # Portable Agent Skill (skills/math-physics-tutor/SKILL.md + references/)
├── textbook/                    # 10 core chapters (00-09) + 4 primers (primers/PR01-PR04)
├── src/                         # Modular static web app sources (templates/ styles/ js/)
├── scripts/                     # build.py, serve.py, export_release.py, atlas_core.py, atlas_cli.py, atlas_mcp.py
├── dist/                        # 5 compiled outputs (index.html, bundle JSON, merged book, agent_catalog.json, llms.txt)
├── examples/                    # 5 runnable classroom & agent-tutoring Python scripts (01-05) + README.md
├── tests/                       # 5 automated verification suites (including verify_agent_interfaces.py)
└── docs/                        # ARCHITECTURE.md, VERIFICATION.md, AUDIT_REPORT.md, and AGENT_GUIDE.md
```

---

## Verification & Classroom / Agent Examples

Core builds, the Agent interface E2E suite, and all 5 examples run on **Python 3.9+ standard library alone**. Install `requirements-dev.txt` (`numpy`, `scipy`, `sympy`) to run the complete symbolic and numerical verification suite:

```bash
python3 -m pip install -r requirements-dev.txt

# 1. Verify reproducible build parity across all 5 dist/ outputs
python3 scripts/build.py --check

# 2. Run all 5 automated verification suites
python3 -u tests/verify_math_physics.py
python3 -u tests/verify_atlas_graph.py
python3 -u tests/verify_html_app.py
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_release_hygiene.py

# 3. Run all 5 classroom & agent-tutoring Python examples
make examples
```

See [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/VERIFICATION.md](docs/VERIFICATION.md), [docs/AUDIT_REPORT.md](docs/AUDIT_REPORT.md), and [examples/README.md](examples/README.md) for full details.

---

## License & Third-Party Attribution

Maintained by **Kralie** (<https://github.com/Kralie/Math-Physics-Atlas>) under clean-room principles (see [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) and [LICENSE](LICENSE) for the complete 77-file path-level manifest):

- **Original Software, Scripts, Tests & Repository Configuration** (`scripts/`, `src/`, `tests/`, `examples/*.py`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`): **[PolyForm Noncommercial License 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)** (`PolyForm-Noncommercial-1.0.0`, noncommercial use only).
- **Original Educational Content, Diagrams, Exercises, Hints, Schemas, Agent Skills & Structured Data** (`textbook/`, `data/`, `schemas/`, `skills/`, `docs/`, `examples/README.md`, `README.md`, `README.en.md`, etc.): **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](LICENSES/CC-BY-NC-SA-4.0.txt)** (`CC-BY-NC-SA-4.0`). The compiled standalone `dist/index.html` is dual-licensed (`PolyForm-Noncommercial-1.0.0` for embedded viewer code + `CC-BY-NC-SA-4.0` for embedded content and datasets); `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, and `dist/llms.txt` are licensed under `CC-BY-NC-SA-4.0`.
- **Third-Party Texts & External References (Original Licenses Preserved — Never Relicensed)**:
  - `CODE_OF_CONDUCT.md` is adapted from Contributor Covenant v2.1 (`Copyright © 2014–2020 Coraline Ada Ehmke`), preserving its original upstream `CC-BY-4.0` license and attribution intact;
  - `LICENSES/` reproduces the official PolyForm Project and Creative Commons legal texts verbatim without modification;
  - External references (`R01`–`R20`: MIT OCW, OpenStax, NIST DLMF, JCGM GUM, JCGM VIM, NIST TN 1900, IUPAC 2024, etc.) are cited strictly via bibliographic metadata and external links without copying or redistributing third-party works.

## Citation

```bibtex
@software{math_physics_atlas_2026,
  title   = {Math & Physics Knowledge Atlas: Standalone Offline Interactive Knowledge Atlas, Textbook, and Agent-Native Socratic Tutoring Resource for Foundational Mathematics, Physics, and Scientific Measurement},
  author  = {Kralie},
  version = {1.0.0-rc.4},
  year    = {2026},
  license = {PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0},
  url     = {https://github.com/Kralie/Math-Physics-Atlas}
}
```
