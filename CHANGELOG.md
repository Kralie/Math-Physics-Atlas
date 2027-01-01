# Changelog

All notable changes to `math-physics-atlas` are documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.0-rc.1] - 2026-12-31

This future-oriented cognitive-architecture, anti-aversion UX, Agent-tutoring, and reusable-template pre-release (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) builds directly on `v2.0.0-rc.4` — preserving 100% of its `54` nodes, `149` edges, `6` high-school bridges (`B01`–`B06`), `4` primers (`PR01`–`PR04`), `12` core modules (`M01`–`M12`), `16` interactive numerical kernels, `44` balanced diagnostic quizzes, `51` verified offline visual assets, strict `v2.0.0-rc.4` dual-mode (`🔒 严格先预测` vs `📖 自由自学浏览`) zero-spoiler gating, dual-noncommercial licensing (`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`, NOT OSI Open Source), and zero-dependency offline runtime — while solving the core fragmentation & cognitive-overload pain point ("现有知识点太细、太杂") and turning Atlas into a manifest-driven, reusable STEM teaching template.

### Added

- **4-Pillar Knowledge Backbone, Elective Branches & Just-in-Time Bridges (`data/curriculum_architecture.json`, `schemas/curriculum_architecture.schema.json`)**:
  - Reorganized the `22` curriculum units into **4 coherent Pillars (`PL1`–`PL4`)**, **11 Backbone units** (`PR01, M01, M02` · `M04, M06, M07` · `PR03, M05` · `M08, M10, M12`), **5 Elective Advanced Branches** (`M03, PR02, PR04, M11, M09`), and **6 Just-in-Time (JIT) Bridges** (`B01`–`B06`, with symptom-triggered `jitBridgeRules`), without deleting any fine-grained rigor or atom.
  - Split `M04` into `coreAtoms` (`M04-01`, `M04-02`) vs `deepeningAtoms` (`M04-03`, `M04-04`) to prevent contour-integration overload on the main path.
  - Computed and persisted the exact `51` transitive shortcut edges out of `145` unique directed pairs (`35.2%`) so both UI and Agent views can present a decluttered Hasse/Backbone skeleton by default while keeping all `149` edges intact for full graph queries.
- **Anti-Aversion Learning Experience (Zero Cheap Gamification — `src/templates/index.html.tmpl`, `src/styles/atlas.css`, `src/js/app.js`)**:
  - **Curiosity Spark Home (`#spark-home-section`, 16 `curiositySparks`)**: Opens with paradoxical, knowable, spoiler-free questions (`spoilerSafeBlindSpot`) and real-world stakes rather than an intimidating wall of formulas; post-lab `textbookBlindSpot` and `realWorldLens` unlock cleanly after POE prediction (strictly honoring `🔒 严格先预测`).
  - **3-Layer Progressive Depth Switch (`#depth-layer-toggle`: `✨ 直觉火花` / `📐 严格推导` / `🔭 学科视野`)**: Independently modulates reading depth (orthogonal to `strictPredictMode`, never weakening anti-spoiler protection).
  - **Zero-Shame Inline JIT Bridge Drawer (`#jit-bridge-drawer`)**: Summon any required bridge (`B01`–`B06`) inline alongside the current module without losing place or returning to a remedial track.
  - **Inline Socratic 3-Tier Quiz Hints & Aha! Discovery Log (`#aha-log-section`)**: Surfaces `ATLAS_DATA.tutorHints` (`132` progressive hints + `132` distractor diagnostics) right inside the offline quiz runner without spoiling answers, and lets learners capture personal "Aha!" moments (persisted in `localStorage` and round-tripped in JSON export/import).
  - **Personalized Route Wizard (`#route-wizard-panel`) & Semantic-Zoom Knowledge Graph**: Generates budgeted backbone + branch + JIT bridge routes tailored to background, goal, and time budget, and adds Pillar/Backbone semantic zoom with transitive-edge decluttering.
- **4 New Agent-Native Tools, 2 Static Resources & 2 Prompts (`scripts/atlas_core.py`, `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`, `schemas/tool_io.schema.json`)**:
  - Expanded CLI (`backbone`, `route`, `sparks`, `scaffold`, plus normalized `--domain bridge`) and MCP server (`20` read-only tools, `29` static resources including `atlas://backbone` and spoiler-free `atlas://sparks`, `5` prompts adding `curiosity_spark_onboarding` and `adaptive_deescalation_coach`).
  - Implemented MSMS-inspired budgeted route personalization (`personalize_route`) and 5-level UCO cognitive-load + affective-state scaffolding (`adaptive_scaffold` `l0`–`l4`, with `l4` returning a same-unit worked analog while strictly preserving `answer_revealed: false`).
- **Manifest-Driven Reusable STEM Template Contract (`template_manifest.json`, `schemas/template_manifest.schema.json`, `docs/TEMPLATE_ARCHITECTURE.md`, `tests/verify_template_contract.py`)**:
  - Decoupled subject metadata, taxonomy, data paths, textbook redaction rules, anti-spoiler rules, and agent runtime identifiers into `template_manifest.json`, verified via an automated zero-code-change portability test running `AtlasEngine` and `AtlasMCPServer` on a synthetic Statistical Ecology curriculum.
- **Deep Review & Future Innovation Research Report (`docs/DEEP_REVIEW_V3_REPORT.md`)**:
  - Documented the 4-role multi-agent deep review, peer-reviewed learning-science synthesis (Cognitive Load Theory, Epistemic Curiosity, Self-Determination Theory, Conceptual Change, and Socratic AI tutoring), architectural redesign, and independent verification evidence.

---

## [2.0.0-rc.4] - 2026-12-30

This focused pedagogical interaction release (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) builds directly on `v2.0.0-rc.3` (preserving all 6 high-school bridges `B01`–`B06`, `M06` hand-calculation bridge `2/3` & `5/6`, Steps 2–4 POE gating, `M = 4/16/45` active-term feedback, cross-platform IEEE-754 error envelopes, 51 verified visual assets, dual-noncommercial licensing, and zero-dependency Agent CLI/MCP interfaces) to resolve the final same-page spoiler friction without sacrificing free self-study browsing or any derivation depth.

### Added

- **Dual-Mode Learner Switch (`🔒 严格先预测` vs `📖 自由自学浏览`) Across All 16 POE Units (`src/js/app.js`, `src/styles/atlas.css`)**:
  - Added a persistent, accessible segmented mode toggle (`#study-mode-toggle`, `APP_STATE.strictPredictMode`, defaulting to strict predict-first with 1-click switch to free self-study browsing in both the lesson header and lock banners).
  - In **`🔒 严格先预测`** mode before Step 1 Predict is submitted, Sections 5–6 (`#sec-derivations` core equations/definitions, zero-skip derivation titles & steps, conditions/counterexamples, pitfalls, and `#sec-examples` worked examples & quiz CTA) are cleanly gated alongside POE Steps 2–4 via `.poe-postlab-gated` (`display: none`, `aria-hidden="true"`, `inert`), guaranteeing **zero** pre-prediction exposure of `8.95%`, `0.1790`, `17.90%`, `0.08949`, or non-vanishing-overshoot conclusions on `M06` (and across all 16 units).
  - Submitting Step 1 Predict — or clicking **`📖 自由自学浏览`** — immediately reveals 100% of core equations, zero-skip derivations, conditions/counterexamples, pitfalls, and worked examples in place with zero truncation.
- **Agent CLI & MCP `strict_predict_first` Mode (`scripts/atlas_core.py`, `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`, `schemas/tool_io.schema.json`)**:
  - Added optional `--strict-predict-first` (CLI `lesson`) and `strict_predict_first: boolean` (MCP `get_concept_lesson`, default `false` for backward-compatible free browsing) that withholds all post-lab equations, derivation steps, `zeroSkipDerivations`, `conditionsAndCounterexamples`, `workedExamples`, `pitfalls`, `applicability`, and `observePrompts` (`post_lab_redacted: true`, `observe_redacted: true`) while keeping pre-lab story, hand-calc bridge, glossary, figures, and Step 1 Predict intact, and restoring 100% of full derivations on `include_poe_answers=true` or `strict_predict_first=false`.
- **Targeted `v2.0.0-rc.4` Regression Locks (`tests/verify_html_app.py`, `tests/verify_agent_interfaces.py`)**:
  - Locked CSS/DOM/JS dual-mode gating of Sections 5–6, `M06` pre-prediction visible surface zero-leak check, CLI `--strict-predict-first` full-payload check, and MCP `strict_predict_first=true` sweep across all 16 units.

---

## [2.0.0-rc.3] - 2026-12-30

This focused Windows/Edge offline-acceptance revision (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) builds directly on `v2.0.0-rc.2` (preserving all 6 high-school bridge courses `B01`–`B06`, `M06` two-point hand-calculation bridge `2/3` & `5/6`, fixed-axis `M = 4/16/45` square-wave lab, 51 verified visual assets, dual-noncommercial licensing, and Agent CLI/MCP/Skill interfaces) to close three specific user-acceptance gaps reported from offline Windows + Microsoft Edge testing and cross-unit POE inspection.

### Fixed

- **Complete Pre-Predict POE Gating (Steps 2, 3, and 4) Across All 16 Units (`PR01`–`PR04`, `M01`–`M12`)**:
  - Locked Step 2 (`#poe-presets-host` and `#lab-mount`, preventing early exposure of presets, sliders, canvas curves, and live numeric readouts), Step 3 (`.poe-observe-list`), and the entirety of Step 4 (both `.poe-synthesis-box` and `#poe-check-host`, eliminating pre-Predict leaks such as `M06`'s `M = 45` `8.95%` / `+0.1790`, `M08`'s `r_min = 0.625`, `PR04`'s `FPRP 83.1%`, and `M04`'s resonance hints) behind `data-poe-unlocked="0"` with CSS `display: none`, `aria-hidden="true"`, and HTML `inert` until Step 1 Predict submission or accessible skip (`#poe-skip-predict-btn`).
  - Added immediate plus `requestAnimationFrame` canvas redraw on unlock (`src/js/app.js`) so canvases revealed from hidden containers re-measure layout width accurately on desktop Edge and mobile viewports.
  - Neutralized remaining pre-POE spoiler phrasing in `PR02.intuition` (`data/atlas_content.json`) and four lab titles (`PR02`, `M01`, `M03`, `M05` in `data/lesson_guides.json`).
  - Extended Agent CLI/MCP default POE redaction (`scripts/atlas_core.py`, `schemas/tool_io.schema.json`) to withhold `checkQuestion`, `checkOptions`, and `checkChoices` (`check_redacted: true`) alongside answers and synthesis notes whenever `include_poe_answers=False`.
- **Accurate Active-Term Dynamic Lab Feedback (`M06`, `PR03`, `M10`)**:
  - Fixed `M06` square-wave live feedback (`src/js/kernels.js`) so `M = 4` (`94.96%`) and `M = 16` (`98.73%`) explicitly report the active term count (`当前 M = ${M}` and `当前帕塞瓦尔能量保留率为 ...%`), clearly separated from the `M → ∞` asymptotic limit (`≈ 8.95%` of total jump, `100%` energy) instead of misattributing active-`M` energy to `"即使把 M 拖到 45"`.
  - Fixed `PR03` live variance-budget recommendation (`u(V)` vs `u(R)` now follows `shareV >= 0.5`) and `M10` live wave-packet description (`非零叠加态 (c₁, c₂)` with dynamic period `T21_fs`).
- **Cross-Platform IEEE-754 Numerical Error Envelopes (`tests/verify_math_physics.py`)**:
  - Replaced glibc-specific exact floating-point rounding assertions at `PR02` (`cd_opt` at `h = 6e-6`, `cd_15` at `h = 1e-15`) and `PR01` (`naive7` catastrophic cancellation) with cross-platform IEEE-754 error envelopes and 5-point U-curve monotonicity checks (`1e-1 > 1e-3 > 6e-6 < 1e-12 < 1e-15`), eliminating false failures caused by legitimate ±1 ULP differences between Windows UCRT, macOS Apple `libm`, and Linux `glibc`.

### Added

- **Targeted `v2.0.0-rc.3` Regression Checks**:
  - Extended `tests/verify_html_app.py` Gate 2 to assert Steps 2–4 DOM/CSS/`inert`/`rAF` gating and `M06` active-`M` energy copy accuracy.
  - Extended `tests/verify_agent_interfaces.py` to assert zero leak of `checkQuestion`/`checkOptions` (e.g., `8.95%`, `+0.179`) before reveal across `M06` and all 16 interactive units.

---

## [2.0.0-rc.2] - 2026-12-29

This focused pedagogical and interaction-quality release candidate (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) builds directly on `v2.0.0-rc.1` (preserving all 6 high-school bridge courses `B01`–`B06`, 51 verified offline visual assets, 16 simulation kernels, 44 diagnostic quizzes, dual-noncommercial licensing, and zero-dependency Agent CLI/MCP/Skill interfaces) to fix real try-out pedagogy gaps discovered in `M06` and systematically eliminate pre-prediction ("spoiler before POE") leaks across all 16 interactive units (`PR01`–`PR04`, `M01`–`M12`).

### Added

- **High-School Hand-Calculation Bridge for `M06` (Fourier Series) Before `4/π` Normalization**:
  - Added a step-by-step two-point hand calculation on `f₂(t) = sin(t) + (1/3)sin(3t)` (`f₂(π/2) = 1 − 1/3 = 2/3 ≈ 0.667` flattening the peak; `f₂(π/6) = 1/2 + 1/3 = 5/6 ≈ 0.833` lifting the shoulders) in `data/lesson_guides.json` (`M06`), `textbook/03_复数与傅里叶数学_相量频域与不确定性.md` (§2.0), and a dedicated high-school warm-up worked example, before explaining why `4/π` rescales the natural `1 − 1/3 + 1/5 − … = π/4` plateau to `±1`.
- **Three-Layer POE Anti-Spoiler Architecture Across All 16 Units (`PR01`–`PR04`, `M01`–`M12`)**:
  - Reordered unit reading view so **Section 4 (POE Interactive Lab)** precedes **Section 5 (Zero-Skip Derivations, Core Equations & Counterexamples)** (`src/js/app.js`).
  - Added pre-Predict gating (`data-poe-unlocked="0"` / `data-poe-predicted="0"`, `src/js/app.js`, `src/styles/atlas.css`, `src/js/kernels.js`) that keeps `poe-preset-hint`, `poe-synthesis-box`, static conclusion notes, and all 16 kernels' live feedback conclusion banners hidden until the learner submits Step 1 Predict (with an accessible `"跳过预测，直接展开提示与结论"` override button persisted in `localStorage`).
- **Fixed-Axis `M06` Square-Wave Comparison (`M = 4 / 16 / 45`) & `±2` vs `±1` Overshoot Scaling Transfer Check**:
  - Upgraded `M06` interactive kernel (`src/js/kernels.js`) with explicit fixed y-axis guides/ticks (`[−1.45, +1.45]`), default `M = 4`, neutral waveform chips, readouts explicitly distinguishing **overshoot relative to total jump height (`Δy = 2`, `≈ 8.95%`)** vs **single-sided plateau height (`+1`, `≈ 17.90%`)**, and collapsed Gaussian/chirp `(σ, β)` controls into `<details id="m6-advanced-panel">` for the advanced path while preserving all rigorous derivations.
  - Replaced `M06` POE presets with neutral few/medium/many square-wave comparisons (`M = 4`, `16`, `45`) and updated Step 4 Check to test `±2` vs `±1` square-wave scaling (absolute overshoot doubles from `+0.1790` to `+0.3580`, while relative-to-total-jump proportion stays `≈ 8.95%`).
- **Targeted Pedagogical & Anti-Spoiler Automated Regression Tests**:
  - Extended `tests/verify_math_physics.py`, `tests/verify_html_app.py`, and `tests/verify_agent_interfaces.py` to verify `M06` hand-calc points (`2/3`, `5/6`), `4/π` normalization, `M = 4/16/45` kernel metrics, `±2` vs `±1` linear scaling invariance (`8.95%` of total jump vs `17.90%` of plateau), POE-before-Derivations ordering, pre-Predict gating hooks, and neutral preset titles across all 16 units.

### Changed

- **Cross-Unit Pre-POE Text, Preset Title, Kernel Chip & Media Caption Cleanup**:
  - Neutralized all `48` `poeLab.presets[*].name` titles and spoiler-bearing kernel chips (`PR01`, `PR02`, `M04`, `M05`, `M06`, `M07`), cleaned pre-POE Predict/Check spoilers from `data/lesson_guides.json` (`PR01`–`PR04`, `M01`–`M12`) and `data/media_manifest.json`, and resolved the sign-dependent correlation wording in `diag_pr03_uncertainty_budget` so it is consistent with `M11` (`g = 4π²L/T²`).
- **Version Parity (`2.0.0-rc.2` / `2.0.0rc2`)**:
  - Synchronized `VERSION`, `pyproject.toml`, `CITATION.cff`, `NOTICE`, `LICENSE`, `Makefile`, `README.md`, `README.en.md`, `SECURITY.md`, `SOURCES_AND_LICENSES.md`, `docs/*.md`, `skills/math-physics-tutor/*`, `src/`, `scripts/`, and `tests/verify_*.py` to `v2.0.0-rc.2`.

---

## [2.0.0-rc.1] - 2026-12-29

This major pre-release candidate (`Kralie/Math-Physics-Atlas`, maintained by **Kralie**) delivers the **High-School Zero-Jump Pedagogy & Visual Atlas Overhaul** on top of the `v1.0.0-rc.4` dual-noncommercial foundation (**Source-Available Noncommercial; NOT OSI Open Source**). While preserving 100% of rigorous undergraduate/graduate derivations, 16 interactive numerical kernels, 44 psychometrically balanced diagnostic quizzes, and strict anti-spoiler Socratic Agent guardrails, `v2.0.0-rc.1` bridges high-school learners smoothly into advanced mathematics and physics through six dedicated L0 bridge courses (`B01`–`B06`), 16 structured zero-skip lesson guides with Predict-Observe-Explain (POE) interactive labs, 51 verified offline-embedded visual assets, a redesigned modern editorial UI with lightbox inspection, and expanded zero-dependency Agent CLI/MCP interfaces.

### Added

- **6 High-School Zero-Jump Bridge Courses (`B01`–`B06`, Tier `L0`)**:
  - Authored six standalone bridge chapters under `textbook/bridges/` (`B01` Vector Dot Products & Matrix Multiplication, `B02` Limits/Derivatives/Definite Integrals & Partial Derivatives, `B03` Imaginary Numbers/Complex Plane & Euler's Formula, `B04` Random Variables/Expectation/Variance & Bayes' Theorem, `B05` ODEs & Slope/Solution Curves, `B06` Harmonic Waves/Phasors/Potential Energy & Fields) paired with structured `data/bridge_courses.json` (`12` self-check quizzes, symbol glossaries, zero-skip derivations, worked examples, and pitfalls).
  - Integrated `B01-01`–`B06-01` into `data/knowledge_graph_nodes.csv` (**`54` nodes total**: `44` core + `4` primers + `6` bridges), connected via `41` typed `bridge_for` edges in `data/knowledge_graph_edges.csv` (**`149` edges total**, strict DAG on `prerequisite ∪ primer_for ∪ bridge_for` with zero tier-monotonicity violations), and added **`P5` (`高中零跳跃完整启航路径`, `10` steps)** to `data/learning_paths.csv` (**`6` paths `P0`–`P5`, `39` steps total**).
- **16 Structured Zero-Skip Lesson Guides & Predict-Observe-Explain (POE) Labs (`data/lesson_guides.json`)**:
  - Covered all `16` core and primer units (`PR01`–`PR04`, `M01`–`M12`) with high-school entry stories (`hsEntryStory`), plain-language symbol glossaries (`symbolGlossary`), step-by-step zero-skip derivations (`zeroSkipDerivations`), worked examples, counterexamples, and structured **POE interactive labs (`poeLab`)** combining Predict questions, Observe parameter prompts, and Explain synthesis checks.
- **51 Verified Offline-Embedded Visual Assets (`assets/media/*`, `assets/diagrams/*`, `data/media_manifest.json`)**:
  - Curated **`38` third-party Wikimedia Commons scientific figures & animations** (`assets/media/*`) strictly verified under **`Public domain`**, **`CC0`**, or **`CC BY 2.5 / 3.0 / 4.0`** licenses (ZERO `SA`/`NC`/`ND`/`GFDL`/`GPL`/`Fair Use` assets), preserving every original author credit, license, and source URL verbatim without relicensing.
  - Authored **`13` original pedagogical SVG diagrams** (`assets/diagrams/*.svg`) under `CC-BY-NC-SA-4.0`.
  - Embedded all `51` assets into offline `dist/index.html` as Base64 `data:image/...` URIs (zero remote `<img src="http(s)://...">` requests) with exact byte-size and SHA-256 verification and full provenance tables in `SOURCES_AND_LICENSES.md` (§2) and `NOTICE`.
- **Modern Editorial Offline UI Redesign, Bridge View, POE Lab Panel & Media Lightbox**:
  - Redesigned `dist/index.html` with a refined editorial layout, dedicated Bridge Courses (`B01`–`B06`) view, interactive POE Lab workflow cards, click-to-zoom accessible figure lightbox modal, and `20` embedded offline textbook chapters (`textbook/00`–`09`, `primers/PR01`–`PR04`, `bridges/B01`–`B06`).
- **Expanded Zero-Dependency Agent CLI & MCP Interfaces (Anti-Spoiler Preserved)**:
  - Added CLI subcommands `bridges`, `bridge <B01..B06>`, and `media [--unit ...]` in `scripts/atlas_cli.py`, and MCP tools `atlas_list_bridges`, `atlas_get_bridge`, and `atlas_list_media` in `scripts/atlas_mcp.py`.
  - Enriched unit lesson payloads with `lesson_guide` (`symbolGlossary`, `zeroSkipDerivations`, and spoiler-free `poeLab`), strictly withholding `predictAnswerIndex`, `checkAnswerIndex`, and bridge `selfCheckQuiz` `answerIndex` by default.

### Changed

- **Upgraded All 5 Automated Verification Suites (`tests/verify_*.py`)**:
  - Updated `verify_atlas_graph.py` (`54` nodes, `149` edges including `41` `bridge_for` edges synced to `unlocksModules`, `6` paths / `39` steps including `P5`, `20` refs), `verify_html_app.py` (bridges, `16` lesson guides, `51` Base64 media URIs, `20` chapters, lightbox/bridge/POE hooks, zero remote `<img>` tags), `verify_agent_interfaces.py` (v2 counts, bridge/media CLI & MCP tools, POE & bridge self-check anti-spoiler enforcement), `verify_release_hygiene.py` (`2.0.0-rc.1` / `2.0.0rc1` parity, disk size & SHA-256 validation of all `51` media files, strict third-party license compliance and `SOURCES_AND_LICENSES.md` provenance coverage), and `verify_math_physics.py` (all `161` core/primer/kernel/example/quiz checks preserved plus `B01`–`B06` arithmetic checks).
- **Updated Documentation & Metadata**: Synchronized `SOURCES_AND_LICENSES.md`, `NOTICE`, `CITATION.cff`, `pyproject.toml` (`2.0.0rc1`), `README.md`, `README.en.md`, `docs/*.md`, and `scripts/export_release.py` to `v2.0.0-rc.1` while preserving strict dual noncommercial (`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`) boundaries and original third-party licenses.

---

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
