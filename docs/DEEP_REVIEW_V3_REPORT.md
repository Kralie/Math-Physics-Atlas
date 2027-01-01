# Deep Review & Future-Oriented Innovation Research Report (`Kralie/Math-Physics-Atlas` v3.0.0-rc.1)

> **Scope & Licensing**: This clean-room research and architecture report documents the multi-perspective Deep Review and learning-science innovation upgrade from `v2.0.0-rc.4` to **`v3.0.0-rc.1`** for **`Kralie/Math-Physics-Atlas`** (public source-available noncommercial release — **Not OSI Open Source**; original software under `PolyForm-Noncommercial-1.0.0`, original educational content and reports under `CC-BY-NC-SA-4.0`, third-party assets preserved verbatim per [`SOURCES_AND_LICENSES.md`](../SOURCES_AND_LICENSES.md)).

---

## 1. Executive Summary

Starting from the published `v2.0.0-rc.4` baseline (`54` concept nodes, `149` directed edges, `6` high-school bridges, `4` public primers, `12` core modules, `16` interactive numerical kernels, `44` balanced quizzes, `51` verified visual assets, and strict zero-spoiler Predict–Observe–Explain workflows), we conducted a quantitative structural audit, a peer-reviewed learning-science and AI-tutoring literature synthesis, and four independent specialist architectural reviews:

1. **Curriculum Backbone & Cognitive Load Architecture**
2. **Learning-Science UX & Anti-Aversion Motivation Design**
3. **Differentiation, Tacit Knowledge, Textbook/LLM Blind Spots & Real-World Lenses**
4. **Agent-Native Adaptive Tutoring & Reusable STEM Template Architecture**

The review identified **one root structural tension** behind the author's real-world reading feedback ("知识点太细、太杂，容易产生厌学心理"): `v2.0.0-rc.4` achieved high mathematical rigor and zero-spoiler fidelity, yet exposed all `54` fine-grained atoms, `149` edges (`35.2%` of which are redundant transitive shortcuts), `16` ungrouped units, and `9,204`–`14,906` Chinese characters of long-form prose simultaneously on first view.

`v3.0.0-rc.1` resolves this tension **without removing a single derivation, node, edge, numerical kernel, visual asset, or strict anti-spoiler guarantee** through five coordinated innovations:

| Innovation Pillar | Core Architectural Change in `v3.0.0-rc.1` | Primary Artifact / Contract |
| :--- | :--- | :--- |
| **1. Four-Pillar Knowledge Backbone & Semantic Zoom** | Reorganizes `22` units (`16` core + `6` bridges) into **`4` overarching pillars (`PL1`–`PL4`)**, **`11` backbone units**, **`5` elective advanced branches**, and **`6` Just-in-Time (JIT) bridges**; adds 3-level Semantic Zoom (`pillar` 4 Pillars default → `module` 22 Units → `atom` All `54` Atoms) and flags `51` redundant transitive shortcut edges (`35.2%`) for optional decluttering. | [`data/curriculum_architecture.json`](../data/curriculum_architecture.json), [`schemas/curriculum_architecture.schema.json`](../schemas/curriculum_architecture.schema.json) |
| **2. Anti-Aversion UX Without Cheap Gamification** | Replaces high-friction entry walls with **16 Curiosity Sparks** (4 featured on Home), **3-Layer Progressive Depth** (`🌱 好奇直觉` / `📐 零跳步推演` / `🧭 进阶与前沿`), **Zero-Shame Inline JIT Bridge Drawers** (`.jit-escape-drawer`), **3-tier Socratic Quiz Hints**, and a private **Aha! Discovery Log** — zero XP, streaks, or leaderboards. | [`src/templates/index.html.tmpl`](../src/templates/index.html.tmpl), [`src/styles/atlas.css`](../src/styles/atlas.css), [`src/js/app.js`](../src/js/app.js) |
| **3. Tacit Knowledge, Textbook/LLM Blind Spots & Real-World Lenses** | Adds per-unit `thinkingMethod` heuristics, pre-lab `spoilerSafeBlindSpot`, post-lab gated `textbookBlindSpot` (`trap` + `scientistHeuristic`), and `realWorldLens` engineering/scientific anchors (domain teasers pre-lab, full mechanisms unlocked post-lab) across all `16` core units, strictly orthogonal to `🔒 严格先预测`. | [`data/curriculum_architecture.json`](../data/curriculum_architecture.json) (`curiositySparks`) |
| **4. Adaptive Agent-Native Tutoring Protocol** | Expands CLI & MCP from `16` to **`20` tools**, `29` static resources, and **`5` prompts**, adding `get_curriculum_backbone`, `personalize_route` (`15m_spark` / `2h_sprint` / `full_mastery`), `get_curiosity_sparks` (spoiler-safe), and UCO-grounded 5-level `adaptive_scaffold` (`l0`–`l4` with affect-aware de-escalation, `UNIT_QUIZ_MISMATCH` checking, and strictly spoiler-free worked-analog `l4`). | [`scripts/atlas_core.py`](../scripts/atlas_core.py), [`scripts/atlas_cli.py`](../scripts/atlas_cli.py), [`scripts/atlas_mcp.py`](../scripts/atlas_mcp.py), [`docs/AGENT_GUIDE.md`](AGENT_GUIDE.md) |
| **5. Manifest-Driven Reusable STEM Template** | Externalizes domain taxonomy, ID regexes, data paths, textbook `rootDir` & redaction rules, anti-spoiler policies, and UI defaults into [`template_manifest.json`](../template_manifest.json) with zero-code-change portability verified on a synthetic domain (`Statistical Ecology 0.1.0-toy`) across `AtlasEngine`, `AtlasMCPServer`, and `scripts/build.py`. | [`template_manifest.json`](../template_manifest.json), [`docs/TEMPLATE_ARCHITECTURE.md`](TEMPLATE_ARCHITECTURE.md), [`tests/verify_template_contract.py`](../tests/verify_template_contract.py) |

---

## 2. Empirical Baseline Audit of `v2.0.0-rc.4`

Before designing changes, we ran a programmatic audit against the exact `v2.0.0-rc.4` repository files:

1. **Graph Edge Redundancy & Visual Clutter**:
   - Across `54` nodes and `149` directed edges (`145` unique `(source, target)` pairs), **`51` directed edges (`35.2%`) are transitive shortcuts** already implied by multi-hop prerequisite chains.
   - Among the `41` `bridge_for` edges connecting high-school bridges (`B01`–`B06`) to upper modules, **`26` (`63.4%`) are transitive shortcuts**, producing dense "spaghetti" crossings on the default graph canvas.
2. **Flat Unit Listing & Page-Depth Overload**:
   - The `v2.0.0-rc.4` concept view rendered `16` unit cards as a flat grid without pillar hierarchy or backbone-vs-branch distinction.
   - `data/lesson_guides.json` totaled `203,181` characters across `16` units; combined unit reading lengths ranged from `9,204` to `14,906` Chinese characters per page (e.g., `M06` had `5,149` pre-lab characters and `14,906` total characters), confronting beginners with full university-grade walls of prose immediately upon entry.
3. **Quiz Scaffolding Asymmetry**:
   - Although `data/tutor_hints.json` already contained `132` progressive Socratic hints and `132` distractor diagnostics (`124,577` bytes), the human browser UI exposed only a binary submit-and-grade workflow, reserving Socratic scaffolding exclusively for external AI Agents.
4. **Hardcoded Domain Coupling & Canonical Domain Mismatch**:
   - `scripts/atlas_core.py` and `scripts/build.py` hardcoded `math-physics` file paths, regexes, and `08` chapter redaction logic; meanwhile `data/knowledge_graph_nodes.csv` used the Chinese string `桥接短课` in the `domain` column while CLI/MCP search expected English `bridge`.

---

## 3. Learning-Science & AI-Tutoring Evidence Base

Every major design decision in `v3.0.0-rc.1` is grounded in peer-reviewed cognitive, motivational, and AI-in-education research:

- **Cognitive Load Theory (CLT), Fragmentation & Expertise Reversal**:
  - Sweller (2023, *Educational Psychology Review*, DOI `10.1007/s10648-023-09817-2`) distinguishes intrinsic element interactivity from extraneous load caused by suboptimal presentation.
  - van Nooijen et al. (2024, *Educational Psychology Review*, DOI `10.1007/s10648-024-09848-3`) show that expert scaffolding works through **visual cueing + hierarchical chunking** and explaining *why* a structure matters before *what* steps to execute.
  - Schreiber, Andaloussi & Weber (2024, *Information Systems*, DOI `10.1016/j.is.2024.102424`) demonstrate empirically (`N=46, p<.001, r^2=0.754`) that unguided modular fragmentation inflates global perceived difficulty (`M=1.891, SD=0.772`) over local difficulty (`M=0.62, SD=0.521`).
  - Qiu & Qiu (2026, *PLOS ONE*, DOI `10.1371/journal.pone.0347566`) link multi-fragment interface load to tool fatigue (`beta=-0.768, p<.001`) and demotivation.
  - Kalyuga, Ayres, Chandler & Sweller (2014, *Educational Psychologist*, DOI `10.1207/s15326985ep3801_4`) and Zheng & Gupta (2020, DOI `10.20897/ejsteme/9252`) establish the **Expertise Reversal Effect**: novice-helpful scaffolding impedes advanced learners unless depth is progressively layered and user-controllable.
  - Evans, Vansteenkiste et al. (2024, *Educational Psychology Review*, DOI `10.1007/s10648-023-09841-2`) integrate CLT with Self-Determination Theory (SDT), showing that **load-reduction instruction directly prevents disengagement and learning aversion**.
- **Epistemic Curiosity, SDT, Control-Value Theory & Anti-Gamification**:
  - Erdemli, Audrin & Sander (2025, *Affective Science*, DOI `10.1007/s42761-025-00328-7`) propose the Integrative Appraisal Model of Epistemic Curiosity (IAMEC): novel complexity triggers **curiosity** only when learners appraise both relevance and coping potential; low coping appraisal flips the same stimulus into threat and anxiety.
  - Recht & Yeung (2026, *Cognition*, DOI `10.1016/j.cognition.2026.106626`) show that perceived *knowability* ("almost knowing") predicts curiosity and retention.
  - Pekrun (2024) Control-Value Theory and Respondek et al. (2015) report that perceived Academic Control correlates positively with Enjoyment (`r=.32`) and strongly negatively with Hopelessness (`r=-.65`) and Anxiety (`r=-.54`).
  - Di Domenico & Ryan (2017, *Frontiers in Human Neuroscience*, DOI `10.3389/fnhum.2017.00145`) and Chiu (2022, DOI `10.21203/rs.3.rs-1504429/v1`) show that supporting autonomy, competence, and relatedness drives durable STEM interest and identity.
  - Recent gamification syntheses (2024–2025) warn that extrinsic point/leaderboard mechanics show non-significant impact on conceptual competency (`g=0.325, p=0.575`) and motivate only a minority (`29.68%`), justifying our explicit rejection of XP, streaks, and leaderboards in favor of intrinsic curiosity sparks and mastery autonomy.
- **Conceptual Change, Productive Failure & Math Anxiety**:
  - Sari, Santyasa & Gunadi (2021, *Jurnal Pendidikan Fisika Indonesia*, DOI `10.15294/jpfi.v17i2.27585`) show Conceptual Change Models reduce physics misconceptions by `48.94%` vs `26.06%` for direct instruction.
  - Sinha & Kapur (2021) and Lodge et al. (2018) demonstrate that productive failure requires timely resolution before unresolved confusion deteriorates into frustration in the Zone of Sub-Optimal Confusion (ZOSOC).
- **AI Tutoring, Knowledge-Graph Routing & Anti-Leakage Guardrails**:
  - Wei et al. (2025, *UCO*, DOI `10.48550/arxiv.2511.08873`) formalize five progressive scaffolding levels (`l0`–`l4`) and document how unguided LLMs skip verification and spoil answers.
  - Degen & Asanov (2025, DOI `10.48550/arxiv.2508.05116`) show that pure Socratic questioning without affective support and trajectory navigation stalls learners; effective AI tutoring combines trajectory guidance, emotional de-escalation, and epistemic agency.
  - Answer-leakage benchmarks (2026) report `0.64`–`0.75` leakage rates under adversarial prompts and `82.8%` leakage share among dialog tutoring failures, while the SID Benchmark (2025) highlights LLM failures in cross-disciplinary scientific integration.
  - Knowledge-graph routing frameworks (GraphMASAL 2025, KGCD 2024 reporting `+25%` knowledge gain per unit time in a 6-week `N=100` study, and RPKT 2025) motivate minimum-new-concept prerequisite closure and recursive prerequisite remediation.

---

## 4. Architectural Innovations Implemented in `v3.0.0-rc.1`

### 4.1 Four-Pillar Knowledge Backbone & 3-Level Semantic Zoom

Instead of flattening 22 units or deleting fine-grained nodes, `data/curriculum_architecture.json` imposes a strict three-tier cognitive hierarchy:

| Pillar | Title | Backbone Units (`11`) | Elective Branches (`5`) | Primary JIT Bridges |
| :---: | :--- | :--- | :--- | :--- |
| **PL1** | 空间、变化与尺度骨架 (*Geometry, Linearization & Scaling*) | `PR01`, `M01`, `M02` | `M03` | `B01`, `B02` |
| **PL2** | 振动、频谱与演化规律 (*Oscillations, Spectra & Dynamics*) | `M04` (`coreAtoms`: `M04-01, M04-02`; `deepeningAtoms`: `M04-03, M04-04`), `M06`, `M07` | `PR02` | `B03`, `B05`, `B06` |
| **PL3** | 随机性、证据与科学测量 (*Uncertainty, Inference & Measurement*) | `PR03`, `M05` | `PR04`, `M11` | `B04` |
| **PL4** | 自然定律与大统一同构 (*Laws of Nature & Cross-Domain Unification*) | `M08`, `M10`, `M12` | `M09` | — (draws JIT prerequisites dynamically from `PL1`–`PL3`) |

- **Default Graph Decluttering**: The interactive graph opens at **Level 1 (`pillar`, 4 Pillars)** inside `#graph-semantic-zoom` so beginners grasp the entire atlas in four chunks, drilling smoothly into **Level 2 (`module`, 22 Units)** (with dynamically sized SVG width preventing column clipping) and **Level 3 (`atom`, All `54` Atoms)** with the **Hide `51` Transitive Shortcuts** toggle (`#toggle-hide-shortcuts`, enabled by default).
- **Goal-Driven Route Templates**: Three built-in route profiles (`15m_spark`, `2h_sprint`, `full_mastery`) compute minimum-cognitive-load prerequisite closures tailored to four learner backgrounds (`high_school`, `undergrad_stem`, `grad_researcher`, `curious_public`) and time budgets (`15`–`600` minutes).

### 4.2 Anti-Aversion Learning Experience (Zero Cheap Gamification)

- **16 Curiosity Sparks (`SPK-PR01`..`SPK-M12`)**: Every unit opens with a counter-intuitive everyday paradox, concrete stakes, and a 3-minute entry point; 4 high-hook sparks (`M06`, `M08`, `M05`, `M10`) appear on the landing page so learners choose *from curiosity* rather than reading a syllabus list.
- **3-Layer Progressive Depth Switcher (`#depth-layer-bar`)**:
  - **`🌱 好奇直觉` (`spark`)**: Paradox hook, hand-calculation intuition bridge, POE micro-lab, and spoiler-safe blind-spot preview — keeping first-screen reading light and actionable.
  - **`📐 零跳步推演` (`rigor`)**: Full core equations, zero-skip derivations (expanded directly in `rigor`), conditions/counterexamples, pitfalls, worked examples, and diagnostic quiz CTA.
  - **`🧭 进阶与前沿` (`horizon`)**: Full textbook/LLM blind-spot analysis (`trap` + `scientistHeuristic`), real-world engineering/scientific lenses, and extended deepening notes.
- **Orthogonality With `🔒 严格先预测` (`strictPredictMode`)**: Switching `depthLayer` NEVER bypasses `strictPredictMode`. While `strictPredictMode=true` and Step 1 Predict is unsubmitted, `.poe-postlab-gated` (including `textbookBlindSpot` and full `realWorldLens` mechanisms) remains strictly hidden and `inert`, guaranteeing zero leakage of `8.95%`, `0.1790`, `17.90%`, `0.08949`, or `"永不消失"` in `M06` and across all 16 units.
- **Zero-Shame Inline JIT Bridge Drawers (`.jit-escape-drawer`)**: Direct bridge drawers inside every lesson open `B01`–`B06` inline (with a quick link to the full bridge view) so learners repair a missing algebra/calculus/complex-number micro-skill in 2–5 minutes without losing their lesson scroll state or feeling "demoted".
- **Socratic 3-Tier Quiz Hints & Private Aha! Discovery Log**: Human learners can request progressive hints (`1/3`, `2/3`, `3/3`) directly in the Quiz UI backed by `ATLAS_DATA.tutorHints`, and log personal conceptual breakthroughs in `APP_STATE.discoveryLog` (persisted via `localStorage` and round-tripped in JSON export/import).

### 4.3 Adaptive Agent-Native Tutoring Protocol (`20` Tools / `29` Resources / `5` Prompts)

`scripts/atlas_core.py`, `scripts/atlas_cli.py`, and `scripts/atlas_mcp.py` preserve 100% backward compatibility with all `16` `v2.0.0-rc.4` tools and add four v3 capabilities:

1. `backbone` / `get_curriculum_backbone`: Returns the 4-pillar architecture, `11` backbone + `5` branch + `6` bridge taxonomy, semantic zoom levels, and transitive shortcut statistics.
2. `route` / `personalize_route`: Computes a minimum-cognitive-load, background- and budget-aware learning route (`15m_spark`, `2h_sprint`, `full_mastery`) with atom-level prerequisite closure and JIT bridge injection.
3. `sparks` / `get_curiosity_sparks`: Returns spoiler-safe curiosity sparks (`paradox`, `stakes`, `thinkingMethod`, `spoilerSafeBlindSpot`, and `realWorldLens` domain teasers) while withholding post-lab `textbookBlindSpot` and full `realWorldLens` mechanisms before prediction unlock.
4. `scaffold` / `adaptive_scaffold`: Implements UCO-grounded 5-level adaptive scaffolding (`l0` metacognitive prompt → `l1` concept cue → `l2` structured hint → `l3` worked step → `l4` strictly spoiler-free same-unit worked analog with `answer_revealed: false`), enforcing `UNIT_QUIZ_MISMATCH` validation, filtering out target-overlapping worked examples, and adapting tone plus JIT bridge recommendations when `learner_state` is `stuck` or `frustrated`.

### 4.4 Reusable Manifest-Driven STEM Template

[`template_manifest.json`](../template_manifest.json) separates domain content from the rendering, graph, build, and MCP engine (`docs/TEMPLATE_ARCHITECTURE.md`). `AtlasEngine(repo_root, manifest_path=...)`, `build_tool_definitions(engine)` in `scripts/atlas_mcp.py`, and `scripts/build.py` read domain enums, legacy aliases (normalizing `桥接短课` → `bridge`), data file paths, textbook `rootDir` & chapter redaction policies, and anti-spoiler rules declaratively. [`tests/verify_template_contract.py`](../tests/verify_template_contract.py) proves **zero-code-change portability** by instantiating a synthetic `Statistical Ecology 0.1.0-toy` domain in a temporary directory (including non-default `domain="ecology"`, custom `rootDir`, and custom redaction rules) and running full `AtlasEngine` + `AtlasMCPServer` + `scripts/build.py` checks without editing a single line of engine code.

---

## 5. Independent Post-Implementation Audit & Remediation Closures

Before locking `v3.0.0-rc.1`, an independent post-implementation auditor inspected the entire codebase, frontend DOM/JS logic, Agent CLI/MCP runtime, curriculum data, and documentation, issuing a **NO-GO** verdict with **3 P0 blockers** and **5 P1 major defects** — every one of which was closed and locked behind new automated regression tests:

| Finding | Severity | Defect Identified | Closure Locked in `v3.0.0-rc.1` |
| :--- | :---: | :--- | :--- |
| **P0-1** | P0 | Clicks inside `<article data-study-mode>` bubbled to `e.target.closest('[data-study-mode]')`, unexpectedly resetting `APP_STATE.poeSkipped` on any lesson click and writing invalid `aria-pressed` onto `<article>`. | Scoped both `syncPoeUnlockState()` and the click handler strictly to `button[data-study-mode]` in `src/js/app.js`. |
| **P0-2** | P0 | Ungated Aha! Discovery Log `<textarea>` placeholder leaked `"吉布斯过冲的 8.95%"` in `M06` before Step 1 Predict. | Replaced placeholder with a neutral, domain-general non-spoiling reflection prompt. |
| **P0-3** | P0 | `adaptive_scaffold(level="l4")` could return a unit worked example sharing exact answer numbers/phrases with the target quiz (e.g., `Q13` `16.67%`, `Q16` `8.95%`/`0.1790`, `Q19` `0.7071`). | Added `_overlaps_target_quiz()` filtering + strictly spoiler-free structural analog fallback (`0` leaks across all `44` quizzes `Q01`–`Q44`) plus `UNIT_QUIZ_MISMATCH` validation. |
| **P1-1** | P1 | Returning from `atom` zoom to `pillar`/`module` stayed trapped when `selectedNodeId`/search filters remained active, and `PL2`'s 7th card (`B06`) clipped past `W = 980`. | Cleared atom selection/filters on zoom-out in `setGraphSemanticLevel()` and computed dynamic canvas width `Math.max(980, 48 + maxCols * 150)` in `renderGraphModuleLevel()`. |
| **P1-2** | P1 | Pre-lab `curiositySparks` wording and unredacted `realWorldLens` mechanisms leaked lab answers in `PR02`, `M05`, `M07`, `M10`, and `M11`. | Neutralized pre-lab teaser wording across all 5 units and gated `real_world_lens` full mechanisms pre-lab in both `get_curiosity_sparks()` and `get_lesson(..., strict_predict_first=True)` (aligned with frontend `.poe-postlab-gated`). |
| **P1-3** | P1 | `AtlasEngine`, `AtlasMCPServer`, and `scripts/build.py` still had residual hardcoded `math`/`physics` enums, `textbook/` paths, and `08` chapter redaction rules. | Wired `textbookLayout`, `prereqEdgeTypes`, `dataFiles`, and dynamic MCP tool schemas directly to `template_manifest.json` and locked live ecology MCP + `build_artifacts(toy_root)` tests. |
| **P1-4 / P1-5** | P1 | Doc drift (stale CI workflow missing `verify_template_contract.py`, `--strict-predict` flag typo, `M06`/`Q21` mismatch, stale DOM/tool names, `开源社区` wording). | Synchronized `.github/workflows/ci.yml`, `README*.md`, `docs/*.md`, `skills/math-physics-tutor/*`, `SECURITY.md`, `CONTRIBUTING.md`, and `pyproject.toml`. |

---

## 6. Verification & Transparency Boundaries

All six automated verification suites under `tests/` and all five runnable examples under `examples/` lock mathematical accuracy, knowledge-graph invariants, offline single-file HTML/CSS/JS integrity, WCAG 2.1 AA contrast, Agent CLI/MCP Draft 2020-12 schema and anti-spoiler compliance, zero-code-change template portability, 51-asset media provenance & third-party licensing, and byte-deterministic release archive packaging. Exact pass counts, file byte sizes, and SHA-256 checksums for `v3.0.0-rc.1` are recorded in [`docs/VERIFICATION.md`](VERIFICATION.md) and [`docs/AUDIT_REPORT.md`](AUDIT_REPORT.md).

**Explicit Limitations (Honest Scope Disclosure)**:
- **No Real-Student Empirical RCT Yet**: Automated suites verify mathematical rigor, graph invariants, schema/anti-spoiler contracts, and offline integrity, but **classroom or longitudinal human-learner comprehension testing has not been performed yet**; empirical learner validation (measuring cognitive load via NASA-TLX / Paas scale, curiosity appraisal, and pre/post conceptual gains) is the top priority for future evaluation.
- **Headless Browser Spot-Check**: Sandbox verification does not include a live Chromium/Edge/Firefox rendering engine; manual offline browser testing of `dist/index.html` across desktop (`1280px`) and mobile (`360px`) viewports in both light and dark modes is recommended prior to final public tagging.
- **Not Yet Published**: Release candidate `v3.0.0-rc.1` is prepared locally in noncommercial clean-room form (`PolyForm-Noncommercial-1.0.0` + `CC-BY-NC-SA-4.0`) and has not been pushed to GitHub.

---

## 6. Future Roadmap (`v3.1` → `v4.0`)

1. **Empirical Learner Pilot (`v3.1`)**: Instrument an opt-in, 100% local/offline anonymous telemetry exporter (time-on-spark, JIT bridge drawer invocations, POE prediction revision rates) to run small-cohort high-school & early-undergraduate think-aloud studies without any cloud tracking.
2. **Second Reference Domain Pack (`v3.2`)**: Author a full non-trivial second STEM domain (e.g., *Biophysics & Statistical Ecology* or *Signal Processing & Control*) solely through `template_manifest.json` + JSON/CSV/Markdown data packs to harden multi-domain template ergonomics.
3. **Interactive Micro-Lab Authoring Kit (`v3.5`)**: Formalize a declarative JSON+JS plugin registry for interactive POE kernels so domain authors can plug custom numerical simulations into `src/js/kernels.js` with automatic SymPy/SciPy verification hooks.
4. **Offline Diagnostic Calibration (`v4.0`)**: Collect anonymized classroom item-response statistics (IRT difficulty/discrimination) to calibrate `Q01`–`Q44` and dynamically tune `adaptive_scaffold` transition thresholds.
