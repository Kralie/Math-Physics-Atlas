# Sources, Provenance & Path-Level License Inventory (`Kralie/Math-Physics-Atlas` v1.0.0-rc.4)

Copyright (c) 2026 Kralie  
Public Maintainer: **Kralie** (<https://github.com/Kralie/Math-Physics-Atlas>)

> **非商业许可声明（非 OSI 开源 / Not OSI Open Source）**：本仓库采用**代码与内容分离的双重非商业许可协议**——原创软件与配置采用官方 **PolyForm Noncommercial License 1.0.0（`PolyForm-Noncommercial-1.0.0`）**，原创教材、图示、练习、分层提示、Agent Skill、Schema 与结构化数据采用 **CC BY-NC-SA 4.0（`CC-BY-NC-SA-4.0`）**。因为限制商业获利，本项目属于**公开非商业源可用（Source-Available Noncommercial）教学项目**，**不称且不属于 OSI 认证开源软件**。仓库内任何第三方来源、官方许可法律原文以及外部参考文献均**逐项保留其原始著作权署名与原许可协议，绝不重新许可无权变更的材料**。

---

## 1. Path-Level Inventory of All Repository Files (`77` Files Total)

### 1.1 Original Software, Scripts, Tests & Repository Configuration — `PolyForm-Noncommercial-1.0.0`

| Path / Pattern | Category | Authorship / Copyright | SPDX License | License File / Source |
| --- | --- | --- | --- | --- |
| `src/templates/index.html.tmpl` | Vanilla HTML5 viewer template (note: compiled `dist/index.html` is composite) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` (source template) | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/styles/atlas.css` | Vanilla CSS3 accessible light/dark/print design system | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/js/kernels.js` | 16 interactive mathematical & physical numerical kernels | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/js/app.js` | Interactive browser application, offline chapter reader & graph UI | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/build.py` | Zero-dependency deterministic build compiler (5 `dist/` outputs) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/serve.py` | Hardened loopback (`127.0.0.1`) offline preview HTTP server | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/export_release.py` | Deterministic `.tar.gz`/`.zip`/`SHA256SUMS.txt` release packager | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_core.py` | Shared zero-dependency curriculum query, DAG & anti-spoiler tutoring kernel | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_cli.py` | 13-subcommand structured Agent CLI (JSON/Markdown) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_mcp.py` | Zero-dependency MCP JSON-RPC 2.0 stdio server (`tools`/`resources`/`prompts`) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `examples/01_svd_coupled_oscillator.py` – `05_agent_socratic_tutoring_demo.py` | 5 runnable classroom physics & Agent Socratic tutoring scripts | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `tests/verify_math_physics.py`, `verify_atlas_graph.py`, `verify_html_app.py`, `verify_agent_interfaces.py`, `verify_release_hygiene.py` | 5 automated verification & regression suites | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/workflows/ci.yml`, `.github/ISSUE_TEMPLATE/*.md` | Build automation, CI workflows, issue templates & repo config | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |

### 1.2 Original Educational Content, Diagrams, Exercises, Hints, Schemas, Skills & Datasets — `CC-BY-NC-SA-4.0`

| Path / Pattern | Category | Authorship / Copyright | SPDX License | License File / Source |
| --- | --- | --- | --- | --- |
| `textbook/00_前言与全书符号约定.md` | Original textbook preface & notation | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/01_线性代数_变换谱分解与SVD.md` | Original chapter (M01) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/02_微积分与矢量分析_局部线性化与三大定理.md` | Original chapter (M02, M03) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/03_复数与傅里叶数学_相量频域与不确定性.md` | Original chapter (M04, M06) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/04_概率统计与常微分方程_随机收敛与动力系统.md` | Original chapter (M05, M07) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/05_经典力学与热学统计基础.md` | Original chapter (M08, M09) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/06_基础量子理论与跨学科同构.md` | Original chapter (M10, M12) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/07_科学测量思维进阶.md` | Original chapter (M11) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/08_分层题库与全解解析.md` | Original exercises & full solutions (`44` quizzes: `8` L0 + `36` L1–L3) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/09_原始公开参考来源与延伸阅读.md` | Original bibliographic study guide (links only) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/primers/PR01_量纲尺度与数量级思维.md` | Original primer (`PR01`, L0) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/primers/PR02_数值误差与离散采样入门.md` | Original primer (`PR02`, L0) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/primers/PR03_测量不确定度与诚实图表入门.md` | Original primer (`PR03`, L0) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/primers/PR04_科学可复现性与统计直觉防坑.md` | Original primer (`PR04`, L0) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/atlas_content.json` | Canonical modules (`M01`–`M12`), primers (`PR01`–`PR04`) & `44` quizzes | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/tutor_hints.json` | 3-tier Socratic hints (`132`), distractor diagnostics (`132`) & transfer probes (`44`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/knowledge_graph_nodes.csv` | Structured knowledge graph nodes (`48` nodes: `44` core + `4` primers) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/knowledge_graph_edges.csv` | Structured knowledge graph edges (`108` directed edges, strict DAG) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/learning_paths.csv` | Structured learning paths (`5` paths `P0`–`P4`, `29` steps total) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/verified_references.csv` | Curated bibliographic index metadata (`R01`–`R20`, links only) | Original metadata (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `schemas/` (`schemas/tutor_hints.schema.json`, `schemas/agent_catalog.schema.json`, `schemas/tool_io.schema.json`) | Draft 2020-12 JSON Schema contracts for agent data and tool I/O | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `skills/math-physics-tutor/` (`skills/math-physics-tutor/SKILL.md`, `skills/math-physics-tutor/references/tool_reference.md`) | Portable Socratic AI tutoring Agent Skill & command reference | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `docs/ARCHITECTURE.md`, `docs/VERIFICATION.md`, `docs/AUDIT_REPORT.md`, `docs/AGENT_GUIDE.md` | Architecture, verification, independent audit & Agent guide docs | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `README.md`, `README.en.md`, `examples/README.md` | Bilingual README & classroom/agent demo documentation prose | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `SOURCES_AND_LICENSES.md`, `CITATION.cff`, `NOTICE`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md` | Governance, provenance, citation & security documentation | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, `dist/llms.txt` | Compiled offline textbook, data bundle & spoiler-free agent catalogs | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |

### 1.3 Composite Compiled Artifact (`dist/index.html`) — Dual Noncommercial License

| Path | Category | Authorship / Copyright | SPDX License | License Files |
| --- | --- | --- | --- | --- |
| `dist/index.html` | Compiled single-file offline web atlas (combines `src/` software with `data/` + `textbook/` educational content) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` & `LICENSES/CC-BY-NC-SA-4.0.txt` |

### 1.4 Third-Party Governance & Official Legal Texts in Repository (Original Licenses & Attribution Preserved — Never Relicensed)

| Path | Upstream Work & Copyright Holder | Original Upstream License | Handling in This Repo | Official Upstream URL |
| --- | --- | --- | --- | --- |
| `CODE_OF_CONDUCT.md` | Adapted from **Contributor Covenant v2.1** (`Copyright © 2014–2020 Coraline Ada Ehmke`) | `CC-BY-4.0` | Adapted with full attribution; upstream `CC-BY-4.0` terms preserved intact (NOT relicensed under `CC-BY-NC-SA-4.0`) | https://www.contributor-covenant.org/version/2/1/code_of_conduct.html |
| `LICENSES/PolyForm-Noncommercial-1.0.0.txt` | **PolyForm Noncommercial License 1.0.0** (PolyForm Project) | Official legal text (PolyForm Project) | Reproduced verbatim (`4,563` bytes) solely as license text without modification or relicensing | https://polyformproject.org/licenses/noncommercial/1.0.0.txt |
| `LICENSES/CC-BY-NC-SA-4.0.txt` | **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International Legal Code** (Creative Commons Corporation) | Official legal code (Creative Commons Corporation) | Reproduced verbatim (`20,850` bytes) solely as license text without modification or relicensing | https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt |

---

## 2. Runtime Browser Dependencies

- **Count: ZERO (`0`) third-party browser dependencies.**
- The interactive web interface is authored in pure vanilla HTML5, CSS3, and ES6+ JavaScript with native inline SVG/Canvas rendering.
- **Zero** external CDN scripts, stylesheets, icon fonts, MathJax/KaTeX bundles, D3/Cytoscape bundles, or telemetry endpoints are loaded.

---

## 3. Build, Local Serve & Agent CLI/MCP Dependencies

- **Python 3.9+ Standard Library only** (runtime governed by the Python Software Foundation License Version 2, `PSF-2.0`, installed by the user's OS/environment and not bundled or relicensed in this repository).
- **Zero** third-party `pip` or `npm` packages (and zero external MCP SDKs) are required to build, validate, locally serve, or run the Agent CLI and MCP stdio server.

---

## 4. Optional Verification & Numerical Example Dependencies (Not Bundled)

The following optional third-party Python packages are **not required** to read the textbook, run the interactive web atlas, or use the Agent CLI/MCP interfaces, and are **not bundled** in this repository. Each retains its own original upstream license when installed separately by the user:

| Package | Purpose (Optional) | Original SPDX License | Bundled in Repo? | Official URL |
| --- | --- | --- | --- | --- |
| NumPy | Numerical array & linear algebra verification (SVD, eigenvalues, FFT, Monte Carlo) | `BSD-3-Clause` | No | https://numpy.org/ |
| SciPy | ODE integration, special functions & statistical distribution verification | `BSD-3-Clause` | No | https://scipy.org/ |
| SymPy | Symbolic algebra, calculus & analytical identity cross-checks | `BSD-3-Clause` | No | https://www.sympy.org/ |
| jsonschema | Optional Draft 2020-12 JSON Schema validation inside `tests/verify_agent_interfaces.py` | `MIT` | No | https://python-jsonschema.readthedocs.io/ |

---

## 5. External Bibliographic References (`R01`–`R20`, Original Licenses Preserved — Not Redistributed)

> **Explicit Non-Redistribution & Non-Relicensing Statement:** All 20 entries below are **external bibliographic references only** (`External bibliographic link only (not redistributed)`). No text, figures, PDFs, problem sets, or datasets from any of these third-party works are copied into, hosted by, or redistributed with `Kralie/Math-Physics-Atlas`. Every entry preserves its exact original author attribution and original publisher license.

| Ref ID | Title | Authors / Organization | Year / Edition | Access Type | Original License (Preserved Verbatim) | Redistribution Status | URL / DOI | Covered Modules |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| R01 | Calculus Volume 1–3 | Gilbert Strang, Edwin "Jed" Herman (OpenStax, Rice University) | 2016 (1st ed.) | Open Access Web & PDF | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://openstax.org/details/books/calculus-volume-1 | PR01;PR02;M02;M03;M07 |
| R02 | MIT 18.02SC: Multivariable Calculus | Prof. Denis Auroux (MIT OpenCourseWare) | Fall 2010 (OCW Scholar) | Open Courseware (Videos, Notes & Solutions) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/18-02sc-multivariable-calculus-fall-2010/ | M02;M03 |
| R03 | MIT 18.06: Linear Algebra | Prof. Gilbert Strang (MIT OpenCourseWare) | Spring 2010 | Open Courseware (Videos, Notes & Exams) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/18-06-linear-algebra-spring-2010/ | M01;M12 |
| R04 | Linear Algebra Done Right | Sheldon Axler (Springer Undergraduate Texts in Mathematics) | 4th ed., 2024 (Open Access) | Open Access Textbook (Springer DOI & Author PDF) | CC BY-NC 4.0 | External bibliographic link only (not redistributed) | https://doi.org/10.1007/978-3-031-41026-0 | M01;M10;M12 |
| R05 | MIT 18.03: Differential Equations | Prof. Haynes Miller, Prof. Arthur Mattuck (MIT OpenCourseWare) | Spring 2010 | Open Courseware (Videos, Notes & Exercises) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/18-03-differential-equations-spring-2010/ | M04;M06;M07;M12 |
| R06 | EE 261: The Fourier Transform and its Applications (Lecture Notes) | Prof. Brad Osgood (Stanford University) | Fall 2007 Lecture Notes | Open Access Lecture Notes (PDF) | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://see.stanford.edu/materials/lsoftaee261/book-fall-07.pdf | PR02;M04;M06;M12 |
| R07 | Introduction to Probability (2nd ed.) & Harvard Stat 110 | Joseph K. Blitzstein, Jessica Hwang (Harvard University / Chapman & Hall/CRC) | 2nd ed., 2019 | Free Official Online Book & Course | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://stat110.hsites.harvard.edu/ | PR04;M05;M09;M11 |
| R08 | NIST Digital Library of Mathematical Functions (DLMF) | F. W. J. Olver, A. B. Olde Daalhuis, D. W. Lozier et al. (NIST) | Continuously Maintained Official Reference (NIST) | Public Federal Reference Database | Public Domain (US Federal Work) | External bibliographic link only (not redistributed) | https://dlmf.nist.gov/ | PR02;M02;M04;M06;M07;M08;M10;M11 |
| R09 | University Physics Volume 1–3 | William Moebs, Samuel J. Ling, Jeff Sanny (OpenStax, Rice University) | 2016 (1st ed.) | Open Access Web & PDF | CC BY 4.0 | External bibliographic link only (not redistributed) | https://openstax.org/details/books/university-physics-volume-1 | PR01;PR03;M08;M09;M10;M11 |
| R10 | The Feynman Lectures on Physics, Vol. I–III (Online Edition) | Richard P. Feynman, Robert B. Leighton, Matthew Sands (Caltech) | Definitive Edition (Caltech Online Edition, 2013–) | Free Official Online Edition | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://www.feynmanlectures.caltech.edu/ | M03;M04;M07;M08;M09;M10;M12 |
| R11 | MIT 8.01SC: Classical Mechanics | Prof. Deepto Chakrabarty, Dr. Peter Dourmashkin, Dr. Michelle Tomasik, Prof. Anna Frebel, Prof. Vladan Vuletic (MIT OpenCourseWare) | Fall 2016 (OCW Scholar) | Open Courseware (Videos, Notes & Problems) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/8-01sc-classical-mechanics-fall-2016/ | M08 |
| R12 | MIT 8.03SC: Physics III: Vibrations and Waves | Prof. Yen-Jie Lee (MIT OpenCourseWare) | Fall 2016 (OCW Scholar) | Open Courseware (Videos & Notes) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/8-03sc-physics-iii-vibrations-and-waves-fall-2016/ | M04;M06;M07;M12 |
| R13 | Cambridge Lecture Notes on Theoretical Physics (Classical Dynamics, Electromagnetism, Statistical Physics, Quantum Mechanics) | Prof. David Tong (DAMTP, University of Cambridge) | 2004–2024 (Continuously Maintained Online) | Free Official Lecture Notes (HTML & PDF) | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://www.damtp.cam.ac.uk/user/dt281/teaching.html | M02;M03;M08;M09;M10;M12 |
| R14 | MIT 8.04: Quantum Physics I | Prof. Barton Zwiebach (MIT OpenCourseWare) | Spring 2016 | Open Courseware (Videos, Lecture Notes & Assignments) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/8-04-quantum-physics-i-spring-2016/ | M10;M12 |
| R15 | CODATA Recommended Values of the Fundamental Physical Constants: 2022 | Peter J. Mohr, David B. Newell, Barry N. Taylor et al. (CODATA TGFC / NIST) | 2022 Adjustment (Rev. Mod. Phys. 97, 025002, 2025) | Open Access Reference Paper & NIST Database | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://doi.org/10.1103/RevModPhys.97.025002 | PR01;M09;M10;M11 |
| R16 | JCGM 100:2008 (GUM): Evaluation of Measurement Data — Guide to the Expression of Uncertainty in Measurement | Joint Committee for Guides in Metrology (BIPM / JCGM) | 2008 (GUM 1995 with minor corrections) | Free Official International Standard (PDF & DOI) | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://www.bipm.org/en/doi/10.59161/jcgm100-2008e | PR03;M11 |
| R17 | JCGM 200:2012 (VIM): International Vocabulary of Metrology — Basic and General Concepts and Associated Terms | Joint Committee for Guides in Metrology (BIPM / JCGM) | 3rd ed., 2012 (2008 version with minor corrections) | Free Official International Standard (PDF & DOI) | Free Official Online / Publisher Terms | External bibliographic link only (not redistributed) | https://www.bipm.org/en/doi/10.59161/jcgm200-2012 | PR03;PR04;M11 |
| R18 | Simple Guide for Evaluating and Expressing the Uncertainty of NIST Measurement Results (NIST Technical Note 1900) | Antonio Possolo (National Institute of Standards and Technology, NIST) | 2015 | Open Access Technical Report (PDF & DOI) | Public Domain (US Federal Work) | External bibliographic link only (not redistributed) | https://doi.org/10.6028/NIST.TN.1900 | PR03;PR04;M05;M11 |
| R19 | MIT 18.04: Complex Variables with Applications | Dr. Jeremy Orloff (MIT OpenCourseWare) | Spring 2018 | Open Courseware (Lecture Notes, Recitations & Problem Sets) | CC BY-NC-SA 4.0 | External bibliographic link only (not redistributed) | https://ocw.mit.edu/courses/18-04-complex-variables-with-applications-spring-2018/ | M04;M06;M07 |
| R20 | A Brief Guide to Measurement Uncertainty (IUPAC Technical Report) | Antonio Possolo, David Brynn Hibbert, Jürgen Stohner, Juris Meija et al. (IUPAC / Pure and Applied Chemistry) | 2024 (Pure Appl. Chem. 96, 113–134) | Open Access Technical Report (DOI & NRC Archive PDF) | CC BY 4.0 | External bibliographic link only (not redistributed) | https://doi.org/10.1515/pac-2022-1203 | PR03;PR04;M05;M11 |

---

## 6. Exclusion & Standalone Clean-Room Audit

Prior to tagging `v1.0.0-rc.4`, all `77` repository files were audited against strict standalone public noncommercial release boundaries:

- **Zero private project files, credentials, or private contact information:** No unpublished experimental datasets, private contact emails, institutional plans, or placeholder URLs remain anywhere in the repository.
- **Zero proprietary hardware or device-level engineering designs:** Scope is strictly bounded to foundational mathematics (`M01`–`M07`), physics (`M08`–`M10`), scientific measurement thinking (`M11`), cross-disciplinary mathematical isomorphisms (`M12`), and four standalone L0 primers (`PR01`–`PR04`).
- **Zero machine learning / AI course modules:** Strictly general academic math, physics, and metrology curriculum.
- **Zero unauthorized relicensing & zero OSI Open Source misrepresentation:** Every original path is mapped to `PolyForm-Noncommercial-1.0.0` (software) or `CC-BY-NC-SA-4.0` (educational content/data), while third-party governance text (`CODE_OF_CONDUCT.md`), official license texts (`LICENSES/`), optional dependencies, and external references (`R01`–`R20`) preserve their original licenses verbatim.
