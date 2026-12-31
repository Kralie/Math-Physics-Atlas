# Math-Physics Atlas (`Kralie/Math-Physics-Atlas`)

> **Version**: `v2.0.0-rc.4` · **Maintainer**: [Kralie](https://github.com/Kralie) · **Software License**: [PolyForm-Noncommercial-1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt) · **Original Educational Content, Bridges, Original SVGs & Exercises**: [CC-BY-NC-SA-4.0](LICENSES/CC-BY-NC-SA-4.0.txt) · **Third-Party Visual Media**: Original Wikimedia Commons `PD`/`CC0`/`CC BY` Licenses Preserved · **Source-Available Noncommercial (Not OSI Open Source)** · [中文版 README](README.md) · [Agent Integration Guide](docs/AGENT_GUIDE.md)

> **Language Notice:** The textbook prose (`textbook/`, `20` chapters including `B01`–`B06` bridges and `PR01`–`PR04` primers), the 16 structured lesson guides with POE labs (`data/lesson_guides.json`), the 44-item diagnostic quiz bank (`8` L0 + `36` L1–L3) plus 12 bridge self-check items, the progressive Socratic hints (`data/tutor_hints.json`), and the offline `dist/index.html` user interface are currently authored in **Simplified Chinese (`zh-CN`)**. English repository metadata, bilingual concept titles, documentation (`README.en.md`, `docs/`, `LICENSE`, `NOTICE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`), JSON Schemas (`schemas/`), Agent Skill interfaces (`skills/math-physics-tutor/`), and Python code/test comments are provided, and noncommercial internationalization (i18n) / translation contributions are warmly welcomed.

**Math-Physics Atlas** is a **public, zero-dependency, 100% offline, source-available noncommercial** interactive knowledge graph, **high-school zero-jump bridge curriculum**, textbook, visual **Predict-Observe-Explain (POE)** classroom lab suite, and **Agent-Native Socratic tutoring resource** for foundational mathematics, classical/statistical/quantum physics, and scientific measurement thinking. It is built for **high-school-level self-learners**, **STEM undergraduates/graduate students and instructors**, and **AI tutoring agents** that need verifiable curriculum grounding without spoiling answers for learners.

> **Noncommercial Scope Notice (Not OSI Open Source):** Commercial use is restricted. Original software is licensed under **PolyForm Noncommercial License 1.0.0**, and original educational prose, bridge courses, lesson guides, original SVG diagrams (`assets/diagrams/*.svg`), exercises, hints, schemas, skills, and structured datasets are licensed under **CC BY-NC-SA 4.0**. Because commercial use is prohibited, this project is **not** OSI-approved Open Source and **not** a Free Cultural Work. Bundled third-party Wikimedia Commons visual assets (`assets/media/*`, `38` files) and `CODE_OF_CONDUCT.md` retain their exact original licenses and attributions verbatim and are **never** relicensed.

Every topic relies exclusively on timeless academic classroom prototypes (coupled oscillators, punctured-plane irrotational vortices, RLC phasors, square-wave Gibbs overshoot, symplectic Kepler orbits, Carnot cycles, 1D quantum barrier tunneling, nonlinear pendulum model bias, and inter-laboratory dark uncertainty $\tau$), structured around a consistent **7-element pedagogical loop** with high-school entry stories, plain-language symbol glossaries, zero-skip derivations, POE interactive labs, and 51 offline-embedded visual figures. In `v2.0.0-rc.4`, a focused pedagogical revision adds the `M06` two-point hand-calculation bridge ($f_2(\pi/2)=2/3$, $f_2(\pi/6)=5/6$) before $4/\pi$ scaling, fixed y-axis `[-1.45, +1.45]` neutral `M=4/16/45` comparisons, `±2` vs `±1` jump-vs-plateau (`8.95%` vs `17.90%`) checks, a collapsible advanced panel for Gaussian/Parseval details, and cross-unit 3-layer POE anti-spoiler gating across all 16 units. **Empirical Scope Disclosure:** While all equations, numerical kernels, and anti-spoiler workflows are verified automatically, **real high-school student testing has not been performed yet**.

---

## v2.0.0-rc.4 · Pre-release candidate

**What's new?** All 16 interactive learning units offer two modes: strict predict-first (default) keeps the intuition, hand calculations and prediction question visible before unlocking experiments, formulas, derivations and worked examples; free self-study browsing opens the complete lesson immediately. Open `dist/index.html` offline in a modern browser; no Python installation is required for reading.

- M06 Fourier square-wave lesson: high-school-level two-point hand-calculation bridge, fixed-axis comparisons and clear separation of two overshoot ratios.
- Strict mode does not force prediction: explicitly skip the current unit's prediction or return to free browsing at any time.
- Agent CLI and MCP support the strict predict-first option while retaining backward-compatible default calls.

Independently validated on Windows / Edge offline. Real high-school student outcomes have not yet been studied; software tests are not evidence of learning effectiveness. [Changelog](CHANGELOG.md) · [Pre-release downloads](https://github.com/Kralie/Math-Physics-Atlas/releases/tag/v2.0.0-rc.4)

---

## 30-Second Offline Quickstart (Choose Your Track)

No Node.js, no frontend bundler, no internet connection, and zero telemetry:

| Audience | Fastest Zero-Friction Entry | Recommended First Step |
| :--- | :--- | :--- |
| **High-School / Zero-Jump Self-Learners** | Download and extract the latest `math-physics-atlas-v2.0.0-rc.4.zip` archive from **GitHub Releases**, then double-click `dist/index.html` (no `git` or terminal required) | Start **`P5` (High-School Zero-Jump Complete On-Ramp)**: `PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07` (or **`P0`** Public Curiosity On-Ramp), using the 6 bridge courses, POE lab cards, lightbox figures, and built-in offline chapter reader |
| **STEM Undergraduates / Graduates / Instructors** | Clone the repository and launch `python3 scripts/serve.py --port 8000` (or open `dist/index.html`), pairing the 20-chapter textbook with `examples/` scripts and `tests/` verification suites | Follow **`P1 → P2/P3/P4`** with hand derivations, complete all `44` balanced diagnostic quizzes (`8` `L0` + `36` `L1`–`L3`), and run the reproducible Python classroom benchmarks |
| **AI Tutoring Agents / Agent Clients** | Connect via the zero-dependency CLI (`scripts/atlas_cli.py`), local MCP stdio server (`scripts/atlas_mcp.py`), portable Skill (`skills/math-physics-tutor/SKILL.md`), or spoiler-free catalogs (`dist/agent_catalog.json`, `dist/llms.txt`) | Follow [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) and [`skills/math-physics-tutor/SKILL.md`](skills/math-physics-tutor/SKILL.md) to query bridge courses, lesson guides, media catalogs, DAG prerequisite planning, 3-tier Socratic hints, and distractor diagnosis without solving problems for the learner |

### Option A: Download Release `.zip` & Open Directly in Any Browser (Zero Commands)
Download and unzip `math-physics-atlas-v2.0.0-rc.4.zip` from GitHub Releases, then double-click or open the compiled single-file offline web application:

```text
dist/index.html
```

> **Zero Dead Links & Zero Remote Image Calls on `file://`:** `dist/index.html` embeds all **20 textbook chapters** (core, primers, and bridges) and all **51 visual assets** as Base64 data URIs alongside **URL hash routing**, **local bookmarks**, **POE lab workflows**, **bridge views**, and a **figure lightbox**, working identically from local disk (`file://`) with zero internet access.

### Option B: Local Offline Preview Server (Python 3.9+ Standard Library)
```bash
git clone https://github.com/Kralie/Math-Physics-Atlas.git
cd Math-Physics-Atlas
python3 scripts/serve.py --port 8000
# Open http://127.0.0.1:8000/
```

### Option C: Zero-Dependency AI Tutoring Agent Integration (CLI / MCP / Skill)
```bash
# 1. Structured CLI (--format json|md and --compact; v2 adds bridges, bridge, and media commands)
python3 scripts/atlas_cli.py catalog --format md
python3 scripts/atlas_cli.py bridges
python3 scripts/atlas_cli.py bridge B01                          # Spoiler-free by default (self-check answerIndex withheld)
python3 scripts/atlas_cli.py media --unit M06
python3 scripts/atlas_cli.py search "tunneling" --limit 5
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py plan M10-04 --mastered PR01,PR02,M01 --max-minutes 90
python3 scripts/atlas_cli.py lesson M01 --section all            # Includes lesson_guide (symbolGlossary + spoiler-free poeLab)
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

## Key Features (`v2.0.0-rc.4`)

- **6 High-School Zero-Jump Bridge Courses (`B01`–`B06`, Tier `L0`)**: Dedicated stepping-stone chapters (`textbook/bridges/B01`–`B06`) and structured JSON (`data/bridge_courses.json`) bridging high-school intuition into linear algebra, calculus/partial derivatives, complex numbers/Euler's formula, probability/Bayes, ODE slope fields, and waves/phasors/potentials, with 12 self-check items.
- **16 Zero-Skip Lesson Guides & Predict-Observe-Explain (POE) Interactive Labs (`data/lesson_guides.json`)**: Every primer (`PR01`–`PR04`) and core module (`M01`–`M12`) includes a high-school entry story, plain-language symbol glossary, step-by-step zero-skip derivations, and a structured POE lab workflow paired with the 16 real-time numerical kernels.
- **51 Verified Offline-Embedded Visual Assets (`data/media_manifest.json`)**: `38` third-party Wikimedia Commons scientific figures and animations (`assets/media/*`, strictly verified `Public domain`, `CC0`, or `CC BY 2.5/3.0/4.0` — never relicensed) plus `13` original pedagogical SVG diagrams (`assets/diagrams/*.svg`, `CC-BY-NC-SA-4.0`), all embedded as offline Base64 data URIs with click-to-zoom lightbox support and SHA-256 provenance tracking.
- **Modern Editorial Offline UI, Built-In 20-Chapter Reader & Strict CSP**: No CDN fonts, remote scripts, remote `<img src="http(s)://...">` tags, backend servers, or analytics. Includes URL hash routing, local bookmarks, WCAG 2.1 AA light/dark themes, keyboard navigation, and ARIA live readouts.
- **54-Node / 149-Edge Acyclic Knowledge Graph (DAG)**: `44` core concept nodes across `M01`–`M12`, `4` original primers (`PR01`–`PR04`), and `6` bridge nodes (`B01-01`..`B06-01`, `L0`) linked by `149` directed edges (including `41` `bridge_for` edges matched 1-to-1 to `bridge_courses.json` `unlocksModules`), verified strictly cycle-free on `prerequisite ∪ primer_for ∪ bridge_for` with zero tier-monotonicity violations.
- **44 Psychometrically Balanced Diagnostic Quizzes (`8` `L0` + `36` `L1`–`L3`) + 12 Bridge Self-Check Items**: Main quiz bank 100% synced across app, textbook Chapter 08, and `data/tutor_hints.json` (`L0/L1/L2/L3 = 8/12/12/12`; `A/B/C/D = 11/11/11/11`; `132` progressive hints, `132` distractor diagnostics, `44` transfer probes).
- **Four-Layer Zero-Dependency Agent-Native Interface (Strict Anti-Spoiler Guardrails)**: Spoiler-free static catalogs (`dist/agent_catalog.json`, `dist/llms.txt`, `schemas/*.schema.json`), structured CLI (`scripts/atlas_cli.py` including `bridges`, `bridge`, `media`), local MCP stdio server (`scripts/atlas_mcp.py` including `atlas_list_bridges`, `atlas_get_bridge`, `atlas_list_media`), and portable Agent Skill (`skills/math-physics-tutor/`), withholding quiz answers, Chapter 08 solutions, POE answer keys (`predictAnswerIndex`/`checkAnswerIndex`), and bridge self-check `answerIndex` by default.

---

## 6 Structured Learning Paths (`P0`–`P5`, 39 Steps) & Path Transition Map

> **Two Study-Time Metrics:**
> - **Interactive Browsing & Exploration (`~1.5–4 h` per path):** Reading entry hooks and figures, exploring POE interactive labs, and taking quick self-checks inside `dist/index.html`.
> - **Full Rigorous Self-Study (`12–64 h` per path):** Working through hand derivations, reading full textbook chapters, running `examples/` Python scripts, and consulting external public references (`R01`–`R20`).

| Path | Track Name | Audience | Steps / Full Self-Study Hours | Sequence |
| :---: | :--- | :--- | :---: | :--- |
| **P5** | High-School Zero-Jump Complete On-Ramp | Self-learners with high-school math/physics bridging smoothly into university core modules | 10 steps / 36 h | `PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07` |
| **P0** | Public Curiosity On-Ramp | Curious general readers, interdisciplinary learners & early undergraduates (zero-calculus entry) | 8 steps / 12 h (~2.5 h interactive) | `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10` (last 4 as intuition tour) |
| **P1** | Core Mathematics & Analytical Foundations | STEM learners building rigorous linear algebra, calculus, complex & probability foundations | 6 steps / 50 h | `PR01 → M01 → M02 → M03 → M04 → M05` |
| **P2** | Frequency Domain, Dynamical Systems & Numerical Bridge | Learners modeling oscillations, spectra, ODE stability & numerical discretization | 5 steps / 44 h | `PR02 → M04 → M06 → M07 → M12` |
| **P3** | Classical Physics, Statistical Mechanics, Quantum & Unified Bridges | Self-learners unifying analytical mechanics, thermodynamics, Fourier/quantum theory & isomorphisms | 6 steps / 64 h | `PR01 → M08 → M09 → M06 → M10 → M12` |
| **P4** | Scientific Measurement Thinking & Reproducible Research | Experimentalists and graduate researchers mastering metrology, covariance & reproducibility | 4 steps / 38 h | `PR03 → PR04 → M05 → M11` |

### Path Transition Map (`P5 / P0 → P1 → P2 / P3 / P4`)

```text
P5 (High-School Zero-Jump On-Ramp: PR01 → B01..B06 Bridges → M01 → M02 → M07)
   or P0 (Zero-Calculus Public On-Ramp: PR01..PR04 → M01/M05/M08/M10)
  │  Bridge high-school math/physics into university notation & analytical intuition
  ▼
P1 (Core Mathematics Base: PR01 → M01 Linear Algebra → M02/M03 Calculus → M04 Complex → M05 Probability)
  ├──► P2 (Frequency & Dynamics: PR02 → M04 → M06 Fourier → M07 ODEs → M12 Bridges)
  ├──► P3 (Physics & Unified View: PR01 → M08 Mechanics → M09 Thermo/Stat → M06 Fourier → M10 Quantum → M12 Bridges)
  └──► P4 (Scientific Measurement: PR03 → PR04 → M05 Statistics → M11 Advanced Measurement)
```

---

## Curriculum Overview: 6 Bridges + 4 Primers + 12 Core Modules (20 Textbook Chapters)

### 6 High-School Zero-Jump Bridge Courses (`B01`–`B06`, Tier `L0`)

| ID | Topic | Unlocks Units | Bridge Chapter |
| :---: | :--- | :--- | :--- |
| **B01** | Vector Dot Products & Matrix Multiplication Primer | `M01`, `M02`, `M03`, `M08`, `M12` | [B01_向量点积与矩阵乘法入门.md](textbook/bridges/B01_向量点积与矩阵乘法入门.md) |
| **B02** | Limits, Derivatives, Definite Integrals & Partial Derivatives Primer | `PR02`, `M02`, `M03`, `M07`, `M08`, `M09` | [B02_极限导数定积分与偏导数入门.md](textbook/bridges/B02_极限导数定积分与偏导数入门.md) |
| **B03** | Imaginary Numbers, Complex Plane & Euler's Formula Primer | `M04`, `M06`, `M07`, `M10` | [B03_虚数复平面与欧拉公式入门.md](textbook/bridges/B03_虚数复平面与欧拉公式入门.md) |
| **B04** | Random Variables, Expectation, Variance & Bayes Primer | `PR03`, `PR04`, `M05`, `M09`, `M11` | [B04_随机变量期望方差与贝叶斯入门.md](textbook/bridges/B04_随机变量期望方差与贝叶斯入门.md) |
| **B05** | Ordinary Differential Equations & Solution Curves Primer | `M07`, `M08`, `M09`, `M10` | [B05_常微分方程与解曲线入门.md](textbook/bridges/B05_常微分方程与解曲线入门.md) |
| **B06** | Harmonic Waves, Phasors, Potential Energy & Fields Primer | `M03`, `M06`, `M08`, `M10`, `M12` | [B06_简谐波相量势能与场入门.md](textbook/bridges/B06_简谐波相量势能与场入门.md) |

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

> Also included: [textbook/00](textbook/00_前言与全书符号约定.md) (Preface & Unified Notation), [textbook/08](textbook/08_分层题库与全解解析.md) (44 Balanced Quizzes with Full Solutions: `8` L0 + `36` L1–L3), and [textbook/09](textbook/09_原始公开参考来源与延伸阅读.md) (20 Verified External Public References `R01`–`R20`), totaling **20 offline textbook chapters**.

---

## Repository Structure

```text
Math-Physics-Atlas/
├── VERSION                      # Single Source of Truth semantic version (2.0.0-rc.4)
├── .gitattributes               # Cross-platform LF line-ending & binary archive rules
├── README.md / README.en.md     # Chinese & English documentation
├── CHANGELOG.md                 # Keep a Changelog history (v2.0.0-rc.4)
├── CONTRIBUTING.md              # Contribution, errata, accessibility & quiz fairness rules
├── CODE_OF_CONDUCT.md           # Contributor Covenant v2.1 (upstream CC-BY-4.0 preserved)
├── SECURITY.md                  # Offline CSP/XSS, serve.py allowlist, read-only MCP & errata policy
├── Makefile                     # Cross-platform build, check-build, serve, agent-cli/mcp, test, examples, release
├── pyproject.toml               # PEP 621/639 metadata (2.0.0rc4; zero runtime dependencies; non-PyPI standalone repo)
├── requirements-dev.txt         # Optional scientific verification deps (NumPy/SciPy/SymPy)
├── LICENSES/                    # Official verbatim PolyForm-Noncommercial-1.0.0.txt & CC-BY-NC-SA-4.0.txt
├── assets/                      # 51 visual assets: media/ (38 Wikimedia PD/CC0/CC BY) + diagrams/ (13 original SVGs)
├── data/                        # atlas_content, bridge_courses, lesson_guides, media_manifest, tutor_hints + 4 CSV tables
├── schemas/                     # Draft 2020-12 JSON Schemas (tutor_hints, agent_catalog, tool_io)
├── skills/                      # Portable Agent Skill (skills/math-physics-tutor/SKILL.md + references/)
├── textbook/                    # 20 chapters: 10 core (00-09) + 4 primers (primers/) + 6 bridges (bridges/)
├── src/                         # Modular static web app sources (templates/ styles/ js/)
├── scripts/                     # build.py, serve.py, export_release.py, atlas_core.py, atlas_cli.py, atlas_mcp.py
├── dist/                        # 5 compiled outputs (index.html, bundle JSON, merged book, agent_catalog.json, llms.txt)
├── examples/                    # 5 runnable classroom & agent-tutoring Python scripts (01-05) + README.md
├── tests/                       # 5 automated verification suites (math/physics, graph, HTML, agent E2E, hygiene/media)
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

## Dual Noncommercial License & Third-Party Boundaries (Not OSI Open Source)

Maintained by **Kralie** (<https://github.com/Kralie/Math-Physics-Atlas>) under clean-room principles (see [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) and [LICENSE](LICENSE) for the complete path-level manifest and 51-asset provenance tables):

- **Original Software, Scripts, Tests & Repository Configuration** (`scripts/`, `src/`, `tests/`, `examples/*.py`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`): **[PolyForm Noncommercial License 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)** (`PolyForm-Noncommercial-1.0.0`, noncommercial use only).
- **Original Educational Content, Bridges, Lesson Guides, Original SVG Diagrams, Exercises, Hints, Schemas, Agent Skills & Structured Data** (`textbook/`, `assets/diagrams/*.svg`, `data/`, `schemas/`, `skills/`, `docs/`, `examples/README.md`, `README.md`, `README.en.md`, etc.): **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](LICENSES/CC-BY-NC-SA-4.0.txt)** (`CC-BY-NC-SA-4.0`). The compiled standalone `dist/index.html` is a composite build (`PolyForm-Noncommercial-1.0.0` for embedded viewer code + `CC-BY-NC-SA-4.0` for embedded original content and datasets, while embedded Wikimedia Commons figures from `assets/media/*` retain their original `Public domain` / `CC0` / `CC BY` licenses verbatim); `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, and `dist/llms.txt` are licensed under `CC-BY-NC-SA-4.0`.
- **Third-Party Visual Media, Governance Texts & External References (Original Licenses Preserved — Never Relicensed)**:
  - `assets/media/*` (`38` Wikimedia Commons scientific figures & animations): strictly verified `Public domain`, `CC0`, or `CC BY 2.5 / 3.0 / 4.0` with full author credit, license, source URL, and SHA-256 prefix documented in [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) §2.1 and [NOTICE](NOTICE);
  - `CODE_OF_CONDUCT.md` is adapted from Contributor Covenant v2.1 (`Copyright © 2014–2020 Coraline Ada Ehmke`), preserving its original upstream `CC-BY-4.0` license and attribution intact;
  - `LICENSES/` reproduces the official PolyForm Project and Creative Commons legal texts verbatim without modification;
  - External references (`R01`–`R20`: MIT OCW, OpenStax, NIST DLMF, JCGM GUM, JCGM VIM, NIST TN 1900, IUPAC 2024, etc.) are cited strictly via bibliographic metadata and external links without copying or redistributing third-party works.

## Citation

```bibtex
@software{math_physics_atlas_2026,
  title   = {Math & Physics Knowledge Atlas: Standalone Offline Interactive Knowledge Atlas, High-School Bridge Curriculum, Textbook, Visual POE Lab Suite, and Agent-Native Socratic Tutoring Resource for Foundational Mathematics, Physics, and Scientific Measurement},
  author  = {Kralie},
  version = {2.0.0-rc.4},
  year    = {2026},
  license = {PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0},
  url     = {https://github.com/Kralie/Math-Physics-Atlas}
}
```
