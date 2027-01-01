# Sources, Provenance & Path-Level License Inventory (`Kralie/Math-Physics-Atlas` v3.0.0-rc.1)

Copyright (c) 2026 Kralie  
Public Maintainer: **Kralie** (<https://github.com/Kralie/Math-Physics-Atlas>)

> **非商业许可声明（非 OSI 开源 / Not OSI Open Source）**：本仓库采用**代码与内容分离的双重非商业许可协议**——原创软件与配置采用官方 **PolyForm Noncommercial License 1.0.0（`PolyForm-Noncommercial-1.0.0`）**，原创教材、桥接短课、精讲指南、课程主干架构、模板清单、原创 SVG 示意图（`assets/diagrams/*.svg`）、练习、分层提示、Agent Skill、Schema 与结构化数据采用 **CC BY-NC-SA 4.0（`CC-BY-NC-SA-4.0`）**。因为限制商业获利，本项目属于**公开非商业源可用（Source-Available Noncommercial）教学项目**，**不称且不属于 OSI 认证开源软件**。仓库内任何第三方来源（包括 `CODE_OF_CONDUCT.md`、`assets/media/*` 38 项 Wikimedia Commons 公有领域/CC0/CC-BY 视觉素材）、官方许可法律原文以及外部参考文献（`R01`–`R20`）均**逐项保留其原始著作权署名与原许可协议，绝不重新许可无权变更的材料**。

---

## 1. Path-Level Inventory of Repository Files (`v3.0.0-rc.1`)

### 1.1 Original Software, Scripts, Tests & Repository Configuration — `PolyForm-Noncommercial-1.0.0`

| Path / Pattern | Category | Authorship / Copyright | SPDX License | License File / Source |
| --- | --- | --- | --- | --- |
| `src/templates/index.html.tmpl` | Vanilla HTML5 viewer template (note: compiled `dist/index.html` is composite) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` (source template) | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/styles/atlas.css` | Vanilla CSS3 editorial light/dark/print accessible design system | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/js/kernels.js` | 16 interactive mathematical & physical numerical kernels | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `src/js/app.js` | Interactive browser application, 4-pillar backbone, curiosity sparks, 3-layer depth, JIT bridge drawer, route wizard, POE labs, inline Socratic hints, Aha! log, media lightbox, offline reader & semantic-zoom graph UI | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/build.py` | Zero-dependency deterministic build compiler (5 `dist/` outputs + Base64 offline media embedding) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/serve.py` | Hardened loopback (`127.0.0.1`) offline preview HTTP server | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/export_release.py` | Deterministic `.tar.gz`/`.zip`/`SHA256SUMS.txt` release packager | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_core.py` | Shared zero-dependency manifest-driven curriculum, backbone, route personalization, curiosity sparks, UCO scaffold, bridge, lesson-guide, media, DAG & anti-spoiler tutoring kernel | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_cli.py` | Structured Agent CLI (JSON/Markdown, including `backbone`, `route`, `sparks`, `scaffold`, `bridges`, `lesson` & `media` queries) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `scripts/atlas_mcp.py` | Zero-dependency MCP JSON-RPC 2.0 stdio server (`20` tools / `29` static resources / `5` prompts) | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `examples/01_svd_coupled_oscillator.py` – `05_agent_socratic_tutoring_demo.py` | 5 runnable classroom physics & Agent Socratic tutoring scripts | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `tests/verify_math_physics.py`, `verify_atlas_graph.py`, `verify_html_app.py`, `verify_agent_interfaces.py`, `verify_template_contract.py`, `verify_release_hygiene.py` | 6 automated verification, template-portability & regression suites | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |
| `Makefile`, `pyproject.toml`, `requirements-dev.txt`, `VERSION`, `.gitattributes`, `.gitignore`, `.editorconfig`, `.github/workflows/ci.yml`, `.github/ISSUE_TEMPLATE/*.md` | Build automation, CI workflows, issue templates & repo config | Original (`Copyright (c) 2026 Kralie`) | `PolyForm-Noncommercial-1.0.0` | `LICENSES/PolyForm-Noncommercial-1.0.0.txt` |

### 1.2 Original Educational Content, Bridges, Lesson Guides, Curriculum Architecture, Template Manifest, Original SVGs, Exercises, Hints, Schemas, Skills & Datasets — `CC-BY-NC-SA-4.0`

| Path / Pattern | Category | Authorship / Copyright | SPDX License | License File / Source |
| --- | --- | --- | --- | --- |
| `textbook/00_前言与全书符号约定.md` | Original textbook preface & notation | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/01_线性代数_变换谱分解与SVD.md` | Original chapter (`M01`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/02_微积分与矢量分析_局部线性化与三大定理.md` | Original chapter (`M02`, `M03`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/03_复数与傅里叶数学_相量频域与不确定性.md` | Original chapter (`M04`, `M06`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/04_概率统计与常微分方程_随机收敛与动力系统.md` | Original chapter (`M05`, `M07`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/05_经典力学与热学统计基础.md` | Original chapter (`M08`, `M09`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/06_基础量子理论与跨学科同构.md` | Original chapter (`M10`, `M12`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/07_科学测量思维进阶.md` | Original chapter (`M11`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/08_分层题库与全解解析.md` | Original exercises & full solutions (`44` quizzes: `8` L0 + `36` L1–L3) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/09_原始公开参考来源与延伸阅读.md` | Original bibliographic study guide (links only) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/primers/PR01_量纲尺度与数量级思维.md` – `PR04_科学可复现性与统计直觉防坑.md` | 4 original L0 primers (`PR01`–`PR04`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `textbook/bridges/B01_向量点积与矩阵乘法入门.md` – `B06_简谐波相量势能与场入门.md` | 6 original L0 high-school zero-jump bridge chapters (`B01`–`B06`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `assets/diagrams/*.svg` (`13` original SVG diagrams; full inventory in §2.2) | Original pedagogical SVG schematic diagrams | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `template_manifest.json` | Reusable STEM teaching template manifest decoupling subject data, taxonomy, anti-spoiler rules & runtime identity | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/atlas_content.json` | Canonical modules (`M01`–`M12`), primers (`PR01`–`PR04`) & `44` quizzes | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/bridge_courses.json` | Structured L0 bridge courses (`B01`–`B06`), symbol glossaries, zero-skip derivations & 12 self-check quizzes | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/lesson_guides.json` | 16 high-school-friendly structured lesson guides (`PR01`–`PR04`, `M01`–`M12`) with symbol glossaries, zero-skip derivations & POE labs | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/curriculum_architecture.json` | 4-pillar knowledge backbone (`11` backbone + `5` branches + `6` JIT bridges), `16` curiosity sparks, textbook blind spots, real-world lenses, route templates & `51` transitive shortcuts | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/media_manifest.json` | Provenance, checksum & caption metadata index for all `51` visual assets (`38` Wikimedia Commons + `13` original SVGs) | Original metadata (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` (metadata only; third-party files keep original licenses) | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/tutor_hints.json` | 3-tier Socratic hints (`132`), distractor diagnostics (`132`) & transfer probes (`44`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/knowledge_graph_nodes.csv` | Structured knowledge graph nodes (`54` nodes: `44` core + `4` primers + `6` bridges `B01-01`..`B06-01`) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/knowledge_graph_edges.csv` | Structured knowledge graph edges (`149` directed edges including `41` `bridge_for` edges, strict DAG) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/learning_paths.csv` | Structured learning paths (`6` paths `P0`–`P5`, `39` steps total) | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `data/verified_references.csv` | Curated bibliographic index metadata (`R01`–`R20`, links only) | Original metadata (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `schemas/` (`schemas/tutor_hints.schema.json`, `schemas/agent_catalog.schema.json`, `schemas/tool_io.schema.json`, `schemas/bridge_courses.schema.json`, `schemas/lesson_guides.schema.json`, `schemas/media_manifest.schema.json`, `schemas/template_manifest.schema.json`, `schemas/curriculum_architecture.schema.json`) | Draft 2020-12 JSON Schema contracts for agent data, bridges, lesson guides, curriculum architecture, template manifest, media manifest, and tool I/O | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `skills/math-physics-tutor/` (`skills/math-physics-tutor/SKILL.md`, `skills/math-physics-tutor/references/tool_reference.md`) | Portable Socratic AI tutoring Agent Skill & command reference | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `docs/ARCHITECTURE.md`, `docs/TEMPLATE_ARCHITECTURE.md`, `docs/DEEP_REVIEW_V3_REPORT.md`, `docs/VERIFICATION.md`, `docs/AUDIT_REPORT.md`, `docs/AGENT_GUIDE.md` | Architecture, reusable template spec, v3 Deep Review report, verification, independent audit & Agent guide docs | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `README.md`, `README.en.md`, `examples/README.md` | Bilingual README & classroom/agent demo documentation prose | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `SOURCES_AND_LICENSES.md`, `CITATION.cff`, `NOTICE`, `LICENSE`, `CHANGELOG.md`, `CONTRIBUTING.md`, `SECURITY.md` | Governance, provenance, citation & security documentation | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |
| `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, `dist/llms.txt` | Compiled offline textbook, data bundle & spoiler-free agent catalogs | Original (`Copyright (c) 2026 Kralie`) | `CC-BY-NC-SA-4.0` | `LICENSES/CC-BY-NC-SA-4.0.txt` |

### 1.3 Composite Compiled Artifact (`dist/index.html`) — Dual Noncommercial License + Preserved Third-Party Figures

| Path | Category | Authorship / Copyright | License Scope | License Files & Notices |
| --- | --- | --- | --- | --- |
| `dist/index.html` | Compiled single-file offline web atlas combining `src/` software, `data/` + `textbook/` + `assets/diagrams/` original educational content, and Base64-embedded third-party Wikimedia Commons PD/CC0/CC-BY figures from `assets/media/` | Original software & prose (`Copyright (c) 2026 Kralie`); embedded `assets/media/*` retain original authors' copyright/public-domain status | `PolyForm-Noncommercial-1.0.0 AND CC-BY-NC-SA-4.0` for original code & content; each embedded Wikimedia Commons figure remains governed solely by its original `Public domain` / `CC0` / `CC BY 2.5/3.0/4.0` license (never relicensed) | `LICENSES/PolyForm-Noncommercial-1.0.0.txt`, `LICENSES/CC-BY-NC-SA-4.0.txt`, and §2.1 below |

### 1.4 Third-Party Governance & Official Legal Texts in Repository (Original Licenses & Attribution Preserved — Never Relicensed)

| Path | Upstream Work & Copyright Holder | Original Upstream License | Handling in This Repo | Official Upstream URL |
| --- | --- | --- | --- | --- |
| `CODE_OF_CONDUCT.md` | Adapted from **Contributor Covenant v2.1** (`Copyright © 2014–2020 Coraline Ada Ehmke`) | `CC-BY-4.0` | Adapted with full attribution; upstream `CC-BY-4.0` terms preserved intact (NOT relicensed under `CC-BY-NC-SA-4.0`) | https://www.contributor-covenant.org/version/2/1/code_of_conduct.html |
| `LICENSES/PolyForm-Noncommercial-1.0.0.txt` | **PolyForm Noncommercial License 1.0.0** (PolyForm Project) | Official legal text (PolyForm Project) | Reproduced verbatim (`4,563` bytes) solely as license text without modification or relicensing | https://polyformproject.org/licenses/noncommercial/1.0.0.txt |
| `LICENSES/CC-BY-NC-SA-4.0.txt` | **Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International Legal Code** (Creative Commons Corporation) | Official legal code (Creative Commons Corporation) | Reproduced verbatim (`20,850` bytes) solely as license text without modification or relicensing | https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt |

---

## 2. Complete Visual Asset Provenance Inventory (`51` Assets in `data/media_manifest.json`)

> **Strict Non-Relicensing & License-Compatibility Policy for Bundled Visual Media:**
> All `38` third-party visual assets under `assets/media/` were sourced exclusively from Wikimedia Commons under strictly verified **`Public domain`**, **`CC0`**, or **`CC BY 2.5 / 3.0 / 4.0`** licenses (ZERO `SA`, `NC`, `ND`, `GFDL`, `GPL`, `Fair Use`, or `All Rights Reserved` files). Each third-party file retains its **original license and author attribution verbatim** both on disk and when embedded as a Base64 data URI inside offline `dist/index.html` — it is **NEVER** relicensed under `PolyForm-Noncommercial-1.0.0` or `CC-BY-NC-SA-4.0`. The `13` original schematic diagrams under `assets/diagrams/` are authored natively for `Kralie/Math-Physics-Atlas` under `CC-BY-NC-SA-4.0`.

### 2.1 Third-Party Wikimedia Commons Visual Assets (`assets/media/*`, `38` Files — Original Licenses Preserved Verbatim)

| Asset ID | Local Path | Original License (Preserved Verbatim) | Author / Credit | Source URL | SHA-256 Prefix |
| --- | --- | --- | --- | --- | --- |
| `fig_pr01_vernier` | `assets/media/fig_pr01_vernier.svg` | CC BY 2.5 | Joaquim Alves Gaspar , modified by ed g2s | https://commons.wikimedia.org/wiki/File:Vernier_caliper.svg | `738a6e07770c` |
| `fig_pr01_reynolds` | `assets/media/fig_pr01_reynolds.svg` | Public domain | Original: Anonymous NASA author (editor: Nancy Hall) Vectorization by User:Kraaiennest Edits by Olivier Cleynen | https://commons.wikimedia.org/wiki/File:Drag_coefficient_on_a_sphere_vs._Reynolds_number_-_main_trends.svg | `1065cc186e7a` |
| `fig_pr01_galileo` | `assets/media/fig_pr01_galileo.png` | Public domain | Galileo Galilei | https://commons.wikimedia.org/wiki/File:Pendolointerrotto.png | `71e973ad7434` |
| `fig_pr02_riemann` | `assets/media/fig_pr02_riemann.svg` | CC0 | Brad219 | https://commons.wikimedia.org/wiki/File:Riemann_sum_convergence.svg | `bc90ce1183ac` |
| `fig_pr03_accuracy_precision` | `assets/media/fig_pr03_accuracy_precision.svg` | Public domain | DarkEvil | https://commons.wikimedia.org/wiki/File:High_precision_Low_accuracy.svg | `6ea130ccea17` |
| `fig_pr03_micrometer` | `assets/media/fig_pr03_micrometer.jpg` | Public domain | Splarka at English Wikipedia | https://commons.wikimedia.org/wiki/File:Micrometers.jpg | `5efc692aa5f3` |
| `fig_pr04_hist_skew` | `assets/media/fig_pr04_hist_skew.svg` | CC BY 4.0 | Derek Jansen | https://commons.wikimedia.org/wiki/File:Histogram_shape_-_skewed_right.svg | `e625c96312cd` |
| `fig_pr04_hist_bimodal` | `assets/media/fig_pr04_hist_bimodal.svg` | CC BY 4.0 | Derek Jansen | https://commons.wikimedia.org/wiki/File:Histogram_shape_-_bimodal.svg | `ff9e3c5f7510` |
| `fig_b01_vec_add` | `assets/media/fig_b01_vec_add.png` | CC0 | Tarnoob | https://commons.wikimedia.org/wiki/File:Vector-addition-associativity.png | `9a2715b59d01` |
| `fig_b02_tangent_anim` | `assets/media/fig_b02_tangent_anim.gif` | CC0 | Users: Ferbr1, Thenewdawn and Shim'on. | https://commons.wikimedia.org/wiki/File:Graph_of_sliding_derivative_line_no_text.gif | `af80b6abd6c0` |
| `fig_m01_svd_anim` | `assets/media/fig_m01_svd_anim.gif` | Public domain | Lucas Vieira | https://commons.wikimedia.org/wiki/File:Singular_value_decomposition.gif | `9fd19e5897d2` |
| `fig_m02_gradient` | `assets/media/fig_m02_gradient.png` | Public domain | Author not machine-tagged (see Wikimedia Commons file page) | https://commons.wikimedia.org/wiki/File:Gradient_ascent_(surface).png | `0e7891f68b64` |
| `fig_m02_lagrange3d` | `assets/media/fig_m02_lagrange3d.png` | Public domain | Nexcis | https://commons.wikimedia.org/wiki/File:LagrangeMultipliers3D.png | `9127e93f813a` |
| `fig_m03_curl_em` | `assets/media/fig_m03_curl_em.svg` | CC0 | Maschen | https://commons.wikimedia.org/wiki/File:Curl_theorem_in_EM.svg | `0c1ff2333809` |
| `fig_m04_complex_polar` | `assets/media/fig_m04_complex_polar.svg` | CC0 | Subjektivisti | https://commons.wikimedia.org/wiki/File:Complex_number_in_polar_coordinates.svg | `c8ce83f0c51f` |
| `fig_m04_argand` | `assets/media/fig_m04_argand.png` | Public domain | Reinerpope at English Wikibooks | https://commons.wikimedia.org/wiki/File:Argand_plane.png | `8007ab2a970c` |
| `fig_m05_galton` | `assets/media/fig_m05_galton.png` | Public domain | w: Francis Galton | https://commons.wikimedia.org/wiki/File:Quincunx_(Galton_Box)_-_Galton_1889_diagram.png | `86c80a8f3cfc` |
| `fig_m05_normal_pdf` | `assets/media/fig_m05_normal_pdf.svg` | Public domain | Inductiveload | https://commons.wikimedia.org/wiki/File:Normal_Distribution_PDF.svg | `672063a74354` |
| `fig_m05_dice_sum` | `assets/media/fig_m05_dice_sum.svg` | CC0 | Cdang | https://commons.wikimedia.org/wiki/File:Somme_n_tirages_d6_1_a_5.svg | `37e2df340bfa` |
| `fig_m06_fourier_anim` | `assets/media/fig_m06_fourier_anim.gif` | Public domain | Lucas Vieira | https://commons.wikimedia.org/wiki/File:Fourier_transform_time_and_frequency_domains.gif | `fc2acb940465` |
| `fig_m06_square_anim` | `assets/media/fig_m06_square_anim.gif` | CC BY 3.0 | Peretuset | https://commons.wikimedia.org/wiki/File:SquareWave.gif | `a8dc8c984faf` |
| `fig_m06_prism` | `assets/media/fig_m06_prism.jpg` | CC0 | Kelvinsong | https://commons.wikimedia.org/wiki/File:Dispersive_prism.png | `58c9f83fc3a9` |
| `fig_m07_gain_curve` | `assets/media/fig_m07_gain_curve.svg` | Public domain | Keenan Pepper | https://commons.wikimedia.org/wiki/File:Harmonic_oscillator_gain.svg | `424d0044d3c5` |
| `fig_m07_tacoma` | `assets/media/fig_m07_tacoma.png` | CC0 | Barney Elliot | https://commons.wikimedia.org/wiki/File:Tacoma_bridge_torsional_instability.png | `10a2166331fe` |
| `fig_m08_foucault` | `assets/media/fig_m08_foucault.jpg` | CC0 | Stephen Rahn | https://commons.wikimedia.org/wiki/File:Foucault_pendulum_in_Tellus_Science_Museum,_2013.jpg | `31510fa58bf4` |
| `fig_m08_kepler_anim` | `assets/media/fig_m08_kepler_anim.gif` | CC BY 3.0 | WillowW | https://commons.wikimedia.org/wiki/File:Classical_Kepler_orbit_80frames_e0.6_smaller.gif | `b41679279826` |
| `fig_m08_atwood` | `assets/media/fig_m08_atwood.svg` | Public domain | Indolences | https://commons.wikimedia.org/wiki/File:Atwood_machine.svg | `2817253425b4` |
| `fig_m09_carnot` | `assets/media/fig_m09_carnot.svg` | Public domain | Derkleinebauer | https://commons.wikimedia.org/wiki/File:Carnot-cycle-p-V-diagram.svg | `a4f36a651075` |
| `fig_m09_maxwell` | `assets/media/fig_m09_maxwell.svg` | Public domain | The original uploader was Pdbailey at English Wikipedia . Later versions were uploaded by Cryptic C62 at en.wikipedia . Convert into SVG by Lilyu from Image:MaxwellBoltzmann.gif . | https://commons.wikimedia.org/wiki/File:MaxwellBoltzmann-en.svg | `2b6e547d20df` |
| `fig_m09_brownian` | `assets/media/fig_m09_brownian.jpg` | Public domain | Bernard H. Lavenda | https://commons.wikimedia.org/wiki/File:Brownian_motion_gamboge.jpg | `e3a14ca1ef81` |
| `fig_m10_double_slit` | `assets/media/fig_m10_double_slit.jpg` | Public domain | Inductiveload | https://commons.wikimedia.org/wiki/File:Two_Slit_Interference,_800nm_wl,_0.1mm_d,_close_up_average.png | `072fae7ea840` |
| `fig_m10_hydrogen` | `assets/media/fig_m10_hydrogen.jpg` | Public domain | PoorLeno ( talk ) | https://commons.wikimedia.org/wiki/File:Hydrogen_Density_Plots.png | `f97bd3d57a6c` |
| `fig_m10_photoelectric` | `assets/media/fig_m10_photoelectric.svg` | CC BY 3.0 | Klaus-Dieter Keller | https://commons.wikimedia.org/wiki/File:Photoelectric_effect_diagram.svg | `0efa19fa06b2` |
| `fig_m11_residuals_good` | `assets/media/fig_m11_residuals_good.svg` | CC0 | Justinkunimune | https://commons.wikimedia.org/wiki/File:Linear_regression_residuals.svg | `b2fbf637ca15` |
| `fig_m11_residuals_parabolic` | `assets/media/fig_m11_residuals_parabolic.svg` | CC0 | Justinkunimune | https://commons.wikimedia.org/wiki/File:Linear_regression_residuals_parabolic.svg | `b30075c8455e` |
| `fig_m11_ligo` | `assets/media/fig_m11_ligo.jpg` | Public domain | NASA/METI/AIST/Japan Space Systems, and U.S./Japan ASTER Science Team | https://commons.wikimedia.org/wiki/File:Gravity_Wave_Detectors_(ASTER).jpg | `84c0ffabfdf0` |
| `fig_m12_standing_anim` | `assets/media/fig_m12_standing_anim.gif` | Public domain | Lucas Vieira | https://commons.wikimedia.org/wiki/File:Standing_wave_2.gif | `1b01fb30542c` |
| `fig_m12_quad_pendulum` | `assets/media/fig_m12_quad_pendulum.gif` | CC0 | Jacopo Bertolotti | https://commons.wikimedia.org/wiki/File:Quadruple_pendulum_normal_modes.gif | `efa1436c846c` |

### 2.2 Original Pedagogical SVG Diagrams (`assets/diagrams/*`, `13` Files — `CC-BY-NC-SA-4.0`)

| Asset ID | Local Path | SPDX License | Author / Credit | Source / Repo Reference | SHA-256 Prefix |
| --- | --- | --- | --- | --- | --- |
| `diag_hs_to_grad_roadmap` | `assets/diagrams/diag_hs_to_grad_roadmap.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `7ba41ce1de4c` |
| `diag_b01_matrix_transform` | `assets/diagrams/diag_b01_matrix_transform.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `861b302e45b8` |
| `diag_b02_derivative_integral_bridge` | `assets/diagrams/diag_b02_derivative_integral_bridge.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `053892035748` |
| `diag_b03_euler_circle` | `assets/diagrams/diag_b03_euler_circle.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `2dbd20fba8ce` |
| `diag_b04_expectation_variance` | `assets/diagrams/diag_b04_expectation_variance.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `219fcfb009f1` |
| `diag_b05_ode_slope_field` | `assets/diagrams/diag_b05_ode_slope_field.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `49e62e714969` |
| `diag_b06_wave_field_energy` | `assets/diagrams/diag_b06_wave_field_energy.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `94029c709ee8` |
| `diag_pr02_roundoff_truncation` | `assets/diagrams/diag_pr02_roundoff_truncation.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `1b904ab1c76d` |
| `diag_m03_div_curl_intuition` | `assets/diagrams/diag_m03_div_curl_intuition.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `91e42b2898be` |
| `diag_m07_stability_eigenvalues` | `assets/diagrams/diag_m07_stability_eigenvalues.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `0791e977d225` |
| `diag_m10_quantum_tunneling` | `assets/diagrams/diag_m10_quantum_tunneling.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `322d84679eb6` |
| `diag_m12_unified_isomorphism` | `assets/diagrams/diag_m12_unified_isomorphism.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `1b3136799771` |
| `diag_pr03_uncertainty_budget` | `assets/diagrams/diag_pr03_uncertainty_budget.svg` | `CC-BY-NC-SA-4.0` | Math-Physics Atlas Contributors (Original Pedagogical Diagram) | https://github.com/Kralie/Math-Physics-Atlas | `771e23d52441` |

---

## 3. Runtime Browser Dependencies

- **Count: ZERO (`0`) third-party browser runtime libraries or network calls.**
- The interactive web interface is authored in pure vanilla HTML5, CSS3, and ES6+ JavaScript with native inline SVG/Canvas rendering and offline Base64-embedded visual assets.
- **Zero** external CDN scripts, stylesheets, remote `<img src="http(s)://...">` loads, icon fonts, MathJax/KaTeX bundles, D3/Cytoscape bundles, or telemetry endpoints are loaded.

---

## 4. Build, Local Serve & Agent CLI/MCP Dependencies

- **Python 3.9+ Standard Library only** (runtime governed by the Python Software Foundation License Version 2, `PSF-2.0`, installed by the user's OS/environment and not bundled or relicensed in this repository).
- **Zero** third-party `pip` or `npm` packages (and zero external MCP SDKs) are required to build, validate, locally serve, or run the Agent CLI and MCP stdio server.

---

## 5. Optional Verification & Numerical Example Dependencies (Not Bundled)

The following optional third-party Python packages are **not required** to read the textbook, run the interactive web atlas, or use the Agent CLI/MCP interfaces, and are **not bundled** in this repository. Each retains its own original upstream license when installed separately by the user:

| Package | Purpose (Optional) | Original SPDX License | Bundled in Repo? | Official URL |
| --- | --- | --- | --- | --- |
| NumPy | Numerical array & linear algebra verification (SVD, eigenvalues, FFT, Monte Carlo) | `BSD-3-Clause` | No | https://numpy.org/ |
| SciPy | ODE integration, special functions & statistical distribution verification | `BSD-3-Clause` | No | https://scipy.org/ |
| SymPy | Symbolic algebra, calculus & analytical identity cross-checks | `BSD-3-Clause` | No | https://www.sympy.org/ |
| jsonschema | Optional Draft 2020-12 JSON Schema validation inside `tests/verify_agent_interfaces.py` | `MIT` | No | https://python-jsonschema.readthedocs.io/ |

---

## 6. External Bibliographic References (`R01`–`R20`, Original Licenses Preserved — Not Redistributed)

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

## 7. Exclusion & Standalone Clean-Room Audit

Prior to tagging `v2.0.0-rc.4`, the repository and all `51` bundled visual assets were audited against strict standalone public noncommercial release boundaries:

- **Zero private project files, credentials, or private contact information:** No unpublished experimental datasets, private contact emails, institutional plans, or placeholder URLs remain anywhere in the repository.
- **Zero proprietary hardware or device-level engineering designs:** Scope is strictly bounded to foundational mathematics (`M01`–`M07`), physics (`M08`–`M10`), scientific measurement thinking (`M11`), cross-disciplinary mathematical isomorphisms (`M12`), four standalone L0 primers (`PR01`–`PR04`), and six L0 high-school zero-jump bridge courses (`B01`–`B06`).
- **Zero machine learning / AI course modules:** Strictly general academic math, physics, and metrology curriculum.
- **Zero unauthorized relicensing & zero OSI Open Source misrepresentation:** Every original path is mapped to `PolyForm-Noncommercial-1.0.0` (software) or `CC-BY-NC-SA-4.0` (educational content, original SVGs, guides, bridges & datasets), while third-party Wikimedia Commons figures (`assets/media/*`, strictly `Public domain`, `CC0`, or `CC BY 2.5/3.0/4.0`), `CODE_OF_CONDUCT.md` (`CC-BY-4.0`), official license texts (`LICENSES/`), optional dependencies, and external references (`R01`–`R20`) preserve their original licenses and attributions verbatim.
