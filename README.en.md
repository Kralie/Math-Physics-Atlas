# Math-Physics Atlas (`Kralie/Math-Physics-Atlas`)

> **Version**: `v3.0.0-rc.1` · **Maintainer**: [Kralie](https://github.com/Kralie) · **Software License**: [PolyForm-Noncommercial-1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt) · **Original Educational Content, Bridges, Original SVGs & Exercises**: [CC-BY-NC-SA-4.0](LICENSES/CC-BY-NC-SA-4.0.txt) · **Third-Party Visual Media**: Original Wikimedia Commons `PD`/`CC0`/`CC BY` Licenses Preserved · **Source-Available Noncommercial (Not OSI Open Source)** · [中文版 README](README.md) · [Agent Integration Guide](docs/AGENT_GUIDE.md) · [Template Architecture](docs/TEMPLATE_ARCHITECTURE.md) · [v3 Deep Review Report](docs/DEEP_REVIEW_V3_REPORT.md)

> **Language Notice:** The textbook prose (`textbook/`, `20` chapters including `B01`–`B06` bridges and `PR01`–`PR04` primers), the 16 structured lesson guides with POE labs (`data/lesson_guides.json`), the 16 curiosity sparks & textbook blind spots (`data/curriculum_architecture.json`), the 44-item diagnostic quiz bank (`8` L0 + `36` L1–L3) plus 12 bridge self-check items, the progressive Socratic hints (`data/tutor_hints.json`), and the offline `dist/index.html` user interface are currently authored in **Simplified Chinese (`zh-CN`)**. English repository metadata, bilingual concept titles, documentation (`README.en.md`, `docs/`, `LICENSE`, `NOTICE`, `CONTRIBUTING.md`, `CODE_OF_CONDUCT.md`, `SECURITY.md`), JSON Schemas (`schemas/`), Agent Skill interfaces (`skills/math-physics-tutor/`), and Python code/test comments are provided, and noncommercial internationalization (i18n) / translation contributions are warmly welcomed.

**Math-Physics Atlas** is a **public, zero-dependency, 100% offline, source-available noncommercial** interactive knowledge graph, **4-pillar cognitive backbone**, **high-school zero-jump bridge curriculum**, textbook, visual **Predict-Observe-Explain (POE)** classroom lab suite, **Agent-Native Socratic tutoring resource**, and **manifest-driven reusable STEM teaching template**. It is built for **high-school-level self-learners**, **STEM undergraduates/graduate students and instructors**, **AI tutoring agents**, and **educators adapting the template to new STEM domains**.

> **Noncommercial Scope Notice (Not OSI Open Source):** Commercial use is restricted. Original software is licensed under **PolyForm Noncommercial License 1.0.0**, and original educational prose, bridge courses, lesson guides, curriculum architecture, template manifest, original SVG diagrams (`assets/diagrams/*.svg`), exercises, hints, schemas, skills, and structured datasets are licensed under **CC BY-NC-SA 4.0**. Because commercial use is prohibited, this project is **not** OSI-approved Open Source and **not** a Free Cultural Work. Bundled third-party Wikimedia Commons visual assets (`assets/media/*`, `38` files) and `CODE_OF_CONDUCT.md` retain their exact original licenses and attributions verbatim and are **never** relicensed.

Every topic relies exclusively on timeless academic classroom prototypes (coupled oscillators, punctured-plane irrotational vortices, RLC phasors, square-wave Gibbs overshoot, symplectic Kepler orbits, Carnot cycles, 1D quantum barrier tunneling, nonlinear pendulum model bias, and inter-laboratory dark uncertainty $\tau$). In `v3.0.0-rc.1`, while preserving 100% of `v2.0.0-rc.4` rigor, `6` high-school bridges, `51` offline figures, `16` numerical POE labs, and the strict dual-mode (`🔒 严格先预测` vs `📖 自由自学浏览`) anti-spoiler architecture, Atlas addresses cognitive overload and fragmentation by reorganizing all `22` units into **4 Pillars (`PL1`–`PL4`)**, **11 Backbone units**, **5 Elective Branches**, and **6 Just-in-Time (JIT) Bridges**, adding a **Curiosity Spark Home**, **3-Layer Progressive Depth**, **Zero-Shame Inline JIT Bridge Drawer**, **Inline 3-Tier Socratic Quiz Hints**, **Aha! Discovery Log**, **Personalized Route Wizard**, **Semantic-Zoom Knowledge Graph** (decluttering `51` transitive shortcut edges), **20 read-only MCP tools**, and a **Manifest-Driven Reusable Template Contract** (`template_manifest.json`). **Empirical Scope Disclosure:** Independent Windows release acceptance passed **553/553 checks** across six verification suites and **28/28 checks** through the offline headless Edge user interface (no JavaScript exceptions or external HTTP requests), covering the curriculum backbone, study modes, anti-spoiler boundaries, semantic graph, hints, and template contracts. **Real-student empirical classroom RCTs have not yet been conducted**; these checks do not establish educational outcomes.

---

## 30-Second Offline Quickstart (Choose Your Track)

No Node.js, no frontend bundler, no internet connection, and zero telemetry:

| Audience | Fastest Zero-Friction Entry | Recommended First Step |
| :--- | :--- | :--- |
| **High-School / Curious Public Learners** | Download and extract `math-physics-atlas-v3.0.0-rc.1.zip` (**`.zip` recommended on Windows**), then double-click `dist/index.html` | Start from the **Curiosity Spark Home** or **Personalized Route Wizard** in **`🌱 好奇直觉`** depth mode with **`🔒 严格先预测`** enabled; open the **Inline JIT Bridge Drawer (`B01`–`B06`)** whenever a prerequisite symbol feels unfamiliar |
| **STEM Undergraduates / Graduates / Instructors** | Clone the repository and launch `python3 scripts/serve.py --port 8000` (or open `dist/index.html`), pairing the 20-chapter textbook with `examples/` and `tests/` | Switch to **`📐 零跳步推演`** or **`🧭 进阶与前沿`**, follow the **4-Pillar Backbone (11 units)** and **5 Elective Branches**, inspect post-lab textbook blind spots & real-world lenses, and complete all `44` balanced diagnostic quizzes |
| **AI Tutoring Agents / Agent Clients** | Connect via the zero-dependency CLI (`scripts/atlas_cli.py`), local MCP stdio server (`scripts/atlas_mcp.py`), portable Skill (`skills/math-physics-tutor/SKILL.md`), or spoiler-free catalogs (`dist/agent_catalog.json`, `dist/llms.txt`) | Follow [`docs/AGENT_GUIDE.md`](docs/AGENT_GUIDE.md) and [`skills/math-physics-tutor/SKILL.md`](skills/math-physics-tutor/SKILL.md) to query `backbone`, `route`, `sparks`, and 5-level `scaffold` (`l0`–`l4`) without spoiling answers |
| **STEM Curriculum Authors (Template Reuse)** | Inspect [`docs/TEMPLATE_ARCHITECTURE.md`](docs/TEMPLATE_ARCHITECTURE.md) and `template_manifest.json` | Swap `template_manifest.json`, `data/`, and `textbook/` to reuse the zero-dependency engine, CLI, MCP, anti-spoiler guardrails, and test contract without editing Python engine code (verified on synthetic Statistical Ecology in `tests/verify_template_contract.py`) |

### Option A: Download Release `.zip` & Open Directly in Any Browser (Recommended on Windows)
Download and unzip `math-physics-atlas-v3.0.0-rc.1.zip`, then double-click or open the compiled single-file offline web application:

```text
dist/index.html
```

> **Zero Dead Links & Zero Remote Image Calls on `file://`:** `dist/index.html` embeds all **20 textbook chapters**, **51 visual assets** as Base64 data URIs, **44 inline Socratic hint profiles**, **16 curiosity sparks**, and the **4-pillar backbone architecture**, working identically from local disk (`file://`) with zero internet access.

### Option B: Local Offline Preview Server (Python 3.9+ Standard Library)
```bash
git clone https://github.com/Kralie/Math-Physics-Atlas.git
cd Math-Physics-Atlas
python3 scripts/serve.py --port 8000
# Open http://127.0.0.1:8000/
```

### Option C: Zero-Dependency AI Tutoring Agent Integration (CLI / MCP / Skill)
```bash
# 1. Structured CLI (--format json|md and --compact; v3 adds backbone, route, sparks, scaffold)
python3 scripts/atlas_cli.py backbone --format md
python3 scripts/atlas_cli.py route --goal M10-04 --background high_school --budget 90
python3 scripts/atlas_cli.py sparks --unit M06                    # Spoiler-free by default (withholds textbookBlindSpot & 8.95%)
python3 scripts/atlas_cli.py scaffold --quiz Q30 --level l4 --state frustrated --choice B --attempt 2
python3 scripts/atlas_cli.py bridges
python3 scripts/atlas_cli.py bridge B01                           # Spoiler-free by default (self-check answerIndex withheld)
python3 scripts/atlas_cli.py media --unit M06
python3 scripts/atlas_cli.py search "tunneling" --limit 5
python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,PR02,M01
python3 scripts/atlas_cli.py lesson M06 --section all --strict-predict-first
python3 scripts/atlas_cli.py quiz Q30                             # Spoiler-free by default (answer & explanation withheld)
python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B         # Progressive 3-tier Socratic hints
python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1     # Misconception diagnosis + prerequisite backtrack

# 2. Launch zero-dependency local MCP stdio server (20 tools, 29 static resources, 5 prompts)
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

## Key Features (`v3.0.0-rc.1`)

- **4-Pillar Knowledge Backbone (`11` Backbone + `5` Elective Branches + `6` JIT Bridges — `data/curriculum_architecture.json`)**: Reorganizes the `22` curriculum units into `PL1`–`PL4` without deleting any rigor or atom (`M04` is further split into `coreAtoms` `M04-01/02` vs `deepeningAtoms` `M04-03/04`), cutting perceived cognitive fragmentation while keeping all `54` nodes and `149` edges intact.
- **Anti-Aversion Learning Design (Zero Cheap Gamification)**: Grounded in Cognitive Load Theory, Epistemic Curiosity, and Self-Determination Theory — featuring **16 spoiler-free Curiosity Sparks**, **3-Layer Progressive Depth (`🌱 好奇直觉` / `📐 零跳步推演` / `🧭 进阶与前沿`)**, **Zero-Shame Inline JIT Bridge Drawer (`B01`–`B06`)**, **Inline 3-Tier Socratic Quiz Hints**, **Aha! Discovery Log**, plus post-lab **Textbook/LLM Blind Spots** and **Real-World Lenses**.
- **Orthogonal Dual-Mode Anti-Spoiler Preservation**: `depthLayer` never weakens `strictPredictMode`; in **`🔒 严格先预测`** mode, curiosity sparks, POE Steps 2–4, derivations, worked examples, and post-lab blind spots keep `M06` strictly free of pre-prediction leaks (`8.95%`, `0.1790`, `17.90%`, `0.08949`, `永不消失`), while **`📖 自由自学浏览`** or submitting Step 1 Predict restores 100% of full content in place.
- **51 Verified Offline-Embedded Visual Assets (`data/media_manifest.json`)**: `38` third-party Wikimedia Commons scientific figures and animations (`assets/media/*`, strictly verified `Public domain`, `CC0`, or `CC BY 2.5/3.0/4.0` — never relicensed) plus `13` original pedagogical SVG diagrams (`assets/diagrams/*.svg`, `CC-BY-NC-SA-4.0`), all embedded as offline Base64 data URIs with lightbox inspection and SHA-256 provenance tracking.
- **54-Node / 149-Edge Acyclic Knowledge Graph (DAG) with Semantic Zoom**: Persists the exact `51` transitive shortcut edges (`35.2%` of `145` unique directed pairs) so interactive exploration opens on the 4-Pillar macro overview (`pillar` -> `module` -> `atom`) with one-click shortcut decluttering while keeping all `149` edges queryable.
- **44 Psychometrically Balanced Diagnostic Quizzes (`8` `L0` + `36` `L1`–`L3`) + 12 Bridge Self-Check Items**: Synced across app, textbook Chapter 08, and `data/tutor_hints.json` (`132` progressive hints, `132` distractor diagnostics, `44` transfer probes), now surfaced inline inside both the browser quiz runner and Agent interfaces.
- **Four-Layer Zero-Dependency Agent Interface (`20` Tools / `29` Static Resources / `5` Prompts) & Reusable STEM Template**: Adds `get_curriculum_backbone`, `personalize_route`, `get_curiosity_sparks`, and 5-level `adaptive_scaffold` (`l0`–`l4`), all driven by `template_manifest.json` and validated for zero-code-change non-physics reuse in `tests/verify_template_contract.py`.

---

## 4 Knowledge Pillars & 6 Backward-Compatible Learning Paths (`P0`–`P5`)

> **Two Study-Time Metrics:**
> - **Curiosity Spark / Interactive Exploration (`15 min – 4 h`):** Entering through sparks, personalized budgeted routes, POE labs, and inline Socratic self-checks inside `dist/index.html`.
> - **Full Rigorous Self-Study (`12–64 h` per path):** Working through hand derivations, reading full textbook chapters, running `examples/` Python scripts, and consulting external public references (`R01`–`R20`).

### 4 Knowledge Pillars (`11` Backbone + `5` Elective Branches + `6` JIT Bridges)

| Pillar | Title | Big Idea | Backbone Units (11) | Elective Branches (5) | Primary JIT Bridges |
| :---: | :--- | :--- | :--- | :--- | :--- |
| **PL1** | Geometry, Linearization & Scaling | How do dimensional scaling, linear decomposition, and local calculus reduce complex systems to clear geometric axes? | `PR01`, `M01`, `M02` | `M03` (Vector Calculus) | `B01`, `B02` |
| **PL2** | Oscillations, Spectra & Dynamics | How do time-evolving systems oscillate, resonate, decompose into harmonic spectra, and stay faithful under discrete sampling? | `M04`, `M06`, `M07` | `PR02` (Numerical Error & Sampling) | `B03`, `B05`, `B06` |
| **PL3** | Uncertainty, Inference & Measurement | How do we quantify uncertainty honestly under noise, finite samples, and model bias without falling for false significance? | `PR03`, `M05` | `PR04` (Reproducibility), `M11` (Advanced Metrology) | `B04` |
| **PL4** | Laws of Nature & Cross-Domain Unification | How do the mathematical skeletons of `PL1`–`PL3` unify classical mechanics, irreversibility, quantum tunneling, and cross-domain isomorphisms? | `M08`, `M10`, `M12` | `M09` (Thermodynamics & Stat Mech) | Dynamic from `PL1`–`PL3` (e.g., `B01`/`B05`/`B06`) |

### 6 Legacy Learning Paths (`P0`–`P5`, 39 Steps — Fully Preserved)

| Path | Track Name | Audience | Steps / Full Self-Study Hours | Sequence |
| :---: | :--- | :--- | :---: | :--- |
| **P5** | High-School Zero-Jump Complete On-Ramp | Self-learners with high-school math/physics bridging smoothly into university core modules | 10 steps / 36 h | `PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07` |
| **P0** | Public Curiosity On-Ramp | Curious general readers, interdisciplinary learners & early undergraduates (zero-calculus entry) | 8 steps / 12 h (~2.5 h interactive) | `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10` (last 4 as intuition tour) |
| **P1** | Core Mathematics & Analytical Foundations | STEM learners building rigorous linear algebra, calculus, complex & probability foundations | 6 steps / 50 h | `PR01 → M01 → M02 → M03 → M04 → M05` |
| **P2** | Frequency Domain, Dynamical Systems & Numerical Bridge | Learners modeling oscillations, spectra, ODE stability & numerical discretization | 5 steps / 44 h | `PR02 → M04 → M06 → M07 → M12` |
| **P3** | Classical Physics, Statistical Mechanics, Quantum & Unified Bridges | Self-learners unifying analytical mechanics, thermodynamics, Fourier/quantum theory & isomorphisms | 6 steps / 64 h | `PR01 → M08 → M09 → M06 → M10 → M12` |
| **P4** | Scientific Measurement Thinking & Reproducible Research | Experimentalists and graduate researchers mastering metrology, covariance & reproducibility | 4 steps / 38 h | `PR03 → PR04 → M05 → M11` |

---

## Curriculum Overview: 6 Bridges + 4 Primers + 12 Core Modules (20 Textbook Chapters)

### 6 High-School Zero-Jump Bridge Courses (`B01`–`B06`, Tier `L0`, Inline JIT-Callable)

| ID | Topic | Unlocks Units | Bridge Chapter |
| :---: | :--- | :--- | :--- |
| **B01** | Vector Dot Products & Matrix Multiplication Primer | `M01`, `M02`, `M03`, `M08`, `M12` | [B01_向量点积与矩阵乘法入门.md](textbook/bridges/B01_向量点积与矩阵乘法入门.md) |
| **B02** | Limits, Derivatives, Definite Integrals & Partial Derivatives Primer | `PR02`, `M02`, `M03`, `M07`, `M08`, `M09` | [B02_极限导数定积分与偏导数入门.md](textbook/bridges/B02_极限导数定积分与偏导数入门.md) |
| **B03** | Imaginary Numbers, Complex Plane & Euler's Formula Primer | `M04`, `M06`, `M07`, `M10` | [B03_虚数复平面与欧拉公式入门.md](textbook/bridges/B03_虚数复平面与欧拉公式入门.md) |
| **B04** | Random Variables, Expectation, Variance & Bayes Primer | `PR03`, `PR04`, `M05`, `M09`, `M11` | [B04_随机变量期望方差与贝叶斯入门.md](textbook/bridges/B04_随机变量期望方差与贝叶斯入门.md) |
| **B05** | Ordinary Differential Equations & Solution Curves Primer | `M07`, `M08`, `M09`, `M10` | [B05_常微分方程与解曲线入门.md](textbook/bridges/B05_常微分方程与解曲线入门.md) |
| **B06** | Harmonic Waves, Phasors, Potential Energy & Fields Primer | `M03`, `M06`, `M08`, `M10`, `M12` | [B06_简谐波相量势能与场入门.md](textbook/bridges/B06_简谐波相量势能与场入门.md) |

### 4 Standalone Original Primers (`PR01`–`PR04`, Tier `L0`)

| ID | Role | Topic | Scope | Chapter |
| :---: | :---: | :--- | :--- | :--- |
| **PR01** | Backbone | Dimensional Analysis, Scaling Laws & Order-of-Magnitude Thinking | Dimensional homogeneity, Buckingham $\Pi$, surface-to-volume scaling, log/dB scales, Fermi estimation & 1D Taylor truncation/catastrophic cancellation | [PR01_量纲尺度与数量级思维.md](textbook/primers/PR01_量纲尺度与数量级思维.md) |
| **PR02** | Branch | Numerical Error, Finite Differences & Discrete Sampling Primer | IEEE 754 float64 precision, finite-difference truncation–rounding U-curve, composite trapezoidal $O(h^2)$ vs Simpson $O(h^4)$ quadrature, Runge interpolation oscillation & Chebyshev nodes, Nyquist sampling aliasing | [PR02_数值误差与离散采样入门.md](textbook/primers/PR02_数值误差与离散采样入门.md) |
| **PR03** | Backbone | Measurement Basics, Uncertainty & Honest Data Visualization | Accuracy vs precision, $1/\sqrt{n}$ scaling, GUM Type A/B budgets & SD/SEM/CI error bars | [PR03_测量不确定度与诚实图表入门.md](textbook/primers/PR03_测量不确定度与诚实图表入门.md) |
| **PR04** | Branch | Scientific Reproducibility & Statistical Intuition Pitfalls | Repeatability vs computational/cross-lab reproducibility, $p$-values & Bayesian base-rate false positive report probability (FPRP), multiple-testing FWER/Bonferroni, correlation vs causation, Simpson's paradox & reproducibility checklist | [PR04_科学可复现性与统计直觉防坑.md](textbook/primers/PR04_科学可复现性与统计直觉防坑.md) |

### 12 Core Modules (`M01`–`M12`)

| Module | Pillar / Role | Domain | Core Topics & Prototypes | Textbook |
| :---: | :---: | :---: | :--- | :---: |
| **M01** | `PL1` Backbone | `math` | Linear Algebra: basis change, Hermitian/symmetric spectral theorem, SVD, condition number, coupled oscillators | [textbook/01](textbook/01_线性代数_变换谱分解与SVD.md) |
| **M02** | `PL1` Backbone | `math` | Multivariable Calculus: Jacobian linearization, Hessian classification, monkey saddle, Lagrange multipliers, variations | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M03** | `PL1` Branch | `math` | Vector Calculus: grad/div/curl, Green/Gauss/Stokes theorems & punctured-plane irrotational vortex counterexample | [textbook/02](textbook/02_微积分与矢量分析_局部线性化与三大定理.md) |
| **M04** | `PL2` Backbone | `math` | Complex Analysis: Euler's formula, RLC impedance phasors & conjugate power (core atoms); Cauchy–Riemann & residue theorem (deepening atoms) | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M05** | `PL3` Backbone | `math` | Probability & Statistics: Bayes updates, covariance matrices, LLN/CLT & Cauchy counterexample, MLE boundaries | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M06** | `PL2` Backbone | `math` | Fourier Mathematics: two-point hand-calc bridge, orthogonal series, 8.949% Wilbraham–Gibbs overshoot, Parseval energy & time–frequency uncertainty | [textbook/03](textbook/03_复数与傅里叶数学_相量频域与不确定性.md) |
| **M07** | `PL2` Backbone | `math` | ODEs & Dynamical Systems: $\tau$–$\Delta$ phase plane, $\zeta < 1/\sqrt{2}$ resonance threshold & stiff ODE stability | [textbook/04](textbook/04_概率统计与常微分方程_随机收敛与动力系统.md) |
| **M08** | `PL4` Backbone | `physics` | Classical Mechanics: least action, Noether's theorem, Kepler effective potential & symplectic Verlet, tennis-racket theorem | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M09** | `PL4` Branch | `physics` | Thermodynamics & Statistical Physics: four laws, Carnot bound, free-expansion entropy, partition functions & Maxwell speed | [textbook/05](textbook/05_经典力学与热学统计基础.md) |
| **M10** | `PL4` Backbone | `physics` | Introductory Quantum Theory: Hilbert space, commutator uncertainty, infinite-well beats & all-regime barrier tunneling | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |
| **M11** | `PL3` Branch | `measurement` | Advanced Scientific Measurement: pendulum model mismatch, correlated GUM covariance, inter-lab $E_n$ & dark uncertainty $\tau$ | [textbook/07](textbook/07_科学测量思维进阶.md) |
| **M12** | `PL4` Backbone | `bridge` | Cross-Disciplinary Isomorphisms: Hermitian eigenmodes $O(1/N^2)$ continuum limit, Green/transfer duality & variational unity | [textbook/06](textbook/06_基础量子理论与跨学科同构.md) |

> Also included: [textbook/00](textbook/00_前言与全书符号约定.md) (Preface & Unified Notation), [textbook/08](textbook/08_分层题库与全解解析.md) (44 Balanced Quizzes with Full Solutions: `8` L0 + `36` L1–L3), and [textbook/09](textbook/09_原始公开参考来源与延伸阅读.md) (20 Verified External Public References `R01`–`R20`), totaling **20 offline textbook chapters**.

---

## Repository Structure

```text
Math-Physics-Atlas/
├── VERSION                      # Single Source of Truth semantic version (3.0.0-rc.1)
├── template_manifest.json       # Reusable STEM teaching template manifest decoupling subject data & runtime
├── .gitattributes               # Cross-platform LF line-ending & binary archive rules
├── README.md / README.en.md     # Chinese & English documentation
├── CHANGELOG.md                 # Keep a Changelog history (v3.0.0-rc.1)
├── CONTRIBUTING.md              # Contribution, errata, accessibility & quiz fairness rules
├── CODE_OF_CONDUCT.md           # Contributor Covenant v2.1 (upstream CC-BY-4.0 preserved)
├── SECURITY.md                  # Offline CSP/XSS, serve.py allowlist, read-only MCP & errata policy
├── Makefile                     # Cross-platform build, check-build, serve, agent-cli/mcp, test, examples, release
├── pyproject.toml               # PEP 621/639 metadata (3.0.0rc1; zero runtime dependencies; non-PyPI standalone repo)
├── requirements-dev.txt         # Optional scientific verification deps (NumPy/SciPy/SymPy/jsonschema)
├── LICENSES/                    # Official verbatim PolyForm-Noncommercial-1.0.0.txt & CC-BY-NC-SA-4.0.txt
├── assets/                      # 51 visual assets: media/ (38 Wikimedia PD/CC0/CC BY) + diagrams/ (13 original SVGs)
├── data/                        # atlas_content, bridge_courses, lesson_guides, curriculum_architecture, media_manifest, tutor_hints + 4 CSV tables
├── schemas/                     # Draft 2020-12 JSON Schemas (including template_manifest & curriculum_architecture)
├── skills/                      # Portable Agent Skill (skills/math-physics-tutor/SKILL.md + references/)
├── textbook/                    # 20 chapters: 10 core (00-09) + 4 primers (primers/) + 6 bridges (bridges/)
├── src/                         # Modular static web app sources (templates/ styles/ js/)
├── scripts/                     # build.py, serve.py, export_release.py, atlas_core.py, atlas_cli.py, atlas_mcp.py
├── dist/                        # 5 compiled outputs (index.html, bundle JSON, merged book, agent_catalog.json, llms.txt)
├── examples/                    # 5 runnable classroom & agent-tutoring Python scripts (01-05) + README.md
├── tests/                       # 6 automated verification suites (math/physics, graph/backbone, HTML, agent E2E, template contract, hygiene/media)
└── docs/                        # ARCHITECTURE.md, TEMPLATE_ARCHITECTURE.md, DEEP_REVIEW_V3_REPORT.md, VERIFICATION.md, AUDIT_REPORT.md, and AGENT_GUIDE.md
```

---

## Verification & Classroom / Agent Examples

Core builds, the Agent interface E2E suite, the template contract test, and all 5 examples run on **Python 3.9+ standard library alone**. Install `requirements-dev.txt` (`numpy`, `scipy`, `sympy`, `jsonschema`) to run the complete symbolic, numerical, and schema verification suite:

```bash
python3 -m pip install -r requirements-dev.txt

# 1. Verify reproducible build parity across all 5 dist/ outputs
python3 scripts/build.py --check

# 2. Run all 6 automated verification suites
python3 -u tests/verify_math_physics.py
python3 -u tests/verify_atlas_graph.py
python3 -u tests/verify_html_app.py
python3 -u tests/verify_agent_interfaces.py
python3 -u tests/verify_template_contract.py
python3 -u tests/verify_release_hygiene.py

# 3. Run all 5 classroom & agent-tutoring Python examples
make examples
```

See [docs/AGENT_GUIDE.md](docs/AGENT_GUIDE.md), [docs/TEMPLATE_ARCHITECTURE.md](docs/TEMPLATE_ARCHITECTURE.md), [docs/DEEP_REVIEW_V3_REPORT.md](docs/DEEP_REVIEW_V3_REPORT.md), [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/VERIFICATION.md](docs/VERIFICATION.md), [docs/AUDIT_REPORT.md](docs/AUDIT_REPORT.md), and [examples/README.md](examples/README.md) for full details.

---

## Dual Noncommercial License & Third-Party Boundaries (Not OSI Open Source)

Maintained by **Kralie** (<https://github.com/Kralie/Math-Physics-Atlas>) under clean-room principles (see [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) and [LICENSE](LICENSE) for the complete path-level manifest and 51-asset provenance tables):

- **Original Software, Scripts, Tests & Repository Configuration** (`scripts/`, `src/`, `tests/`, `examples/*.py`, `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/**`): **[PolyForm Noncommercial License 1.0.0](LICENSES/PolyForm-Noncommercial-1.0.0.txt)** (`PolyForm-Noncommercial-1.0.0`, noncommercial use only).
- **Original Educational Content, Bridges, Lesson Guides, Curriculum Architecture, Template Manifest, Original SVG Diagrams, Exercises, Hints, Schemas, Agent Skills & Structured Data** (`textbook/`, `assets/diagrams/*.svg`, `template_manifest.json`, `data/`, `schemas/`, `skills/`, `docs/`, `examples/README.md`, `README.md`, `README.en.md`, etc.): **[Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International](LICENSES/CC-BY-NC-SA-4.0.txt)** (`CC-BY-NC-SA-4.0`). The compiled standalone `dist/index.html` is a composite build (`PolyForm-Noncommercial-1.0.0` for embedded viewer code + `CC-BY-NC-SA-4.0` for embedded original content and datasets, while embedded Wikimedia Commons figures from `assets/media/*` retain their original `Public domain` / `CC0` / `CC BY` licenses verbatim); `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, and `dist/llms.txt` are licensed under `CC-BY-NC-SA-4.0`.
- **Third-Party Visual Media, Governance Texts & External References (Original Licenses Preserved — Never Relicensed)**:
  - `assets/media/*` (`38` Wikimedia Commons scientific figures & animations): strictly verified `Public domain`, `CC0`, or `CC BY 2.5 / 3.0 / 4.0` with full author credit, license, source URL, and SHA-256 prefix documented in [SOURCES_AND_LICENSES.md](SOURCES_AND_LICENSES.md) §2.1 and [NOTICE](NOTICE);
  - `CODE_OF_CONDUCT.md` is adapted from Contributor Covenant v2.1 (`Copyright © 2014–2020 Coraline Ada Ehmke`), preserving its original upstream `CC-BY-4.0` license and attribution intact;
  - `LICENSES/` reproduces the official PolyForm Project and Creative Commons legal texts verbatim without modification;
  - External references (`R01`–`R20`: MIT OCW, OpenStax, NIST DLMF, JCGM GUM, JCGM VIM, NIST TN 1900, IUPAC 2024, etc.) are cited strictly via bibliographic metadata and external links without copying or redistributing third-party works.

## Citation

```bibtex
@software{math_physics_atlas_2026,
  title   = {Math & Physics Knowledge Atlas: Standalone Offline Interactive Knowledge Atlas, 4-Pillar Cognitive Backbone, Reusable STEM Teaching Template, and Agent-Native Socratic Tutoring Resource for Foundational Mathematics, Physics, and Scientific Measurement},
  author  = {Kralie},
  version = {3.0.0-rc.1},
  year    = {2026},
  license = {PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0},
  url     = {https://github.com/Kralie/Math-Physics-Atlas}
}
```
