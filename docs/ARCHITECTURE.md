# Architecture Guide (`Kralie/Math-Physics-Atlas` v3.0.0-rc.1)

This document explains the source layout, manifest-driven template contract (`template_manifest.json`), deterministic build pipeline, data schemas (including the 4-pillar cognitive backbone, high-school zero-jump bridges, POE lesson guides, and 51-asset media provenance), four-layer Agent-Native tutoring architecture (20 CLI commands, 20 MCP stdio tools, Agent Skill, spoiler-free catalogs), offline Content Security Policy (CSP), embedded 20-chapter reader, lightbox viewer, hash routing, accessibility architecture, and extension workflow of `Math-Physics-Atlas`.

---

## 1. End-to-End Build & Data Flow

`Math-Physics-Atlas` separates **declarative domain configuration** (`template_manifest.json`), **structured scientific data** (`data/`), **verified local visual media & original SVG diagrams** (`assets/`), **long-form Markdown textbooks** (`textbook/`), **modular web frontend sources** (`src/`), and **shared zero-dependency Agent interfaces** (`scripts/atlas_core.py`, `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`, `schemas/`, `skills/`). A single zero-dependency Python compiler (`scripts/build.py`, Python 3.9+ stdlib only, manifest-driven) deterministically assembles all five offline and agent-ready distribution artifacts under `dist/`.

```mermaid
flowchart LR
    M["template_manifest.json\n(Domain taxonomy, data paths,\nredaction & anti-spoiler rules)"]
    D["data/\n• atlas_content.json\n• curriculum_architecture.json\n• bridge_courses.json\n• lesson_guides.json\n• media_manifest.json\n• tutor_hints.json\n• knowledge_graph_nodes.csv\n• knowledge_graph_edges.csv\n• learning_paths.csv\n• verified_references.csv"]
    A["assets/\n• media/ (38 Wikimedia PD/CC0/CC BY)\n• diagrams/ (13 original SVGs)"]
    S["src/\n• templates/\n• styles/\n• js/"]
    T["textbook/\n• 00..09 core chapters\n• primers/PR01..PR04\n• bridges/B01..B06"]
    C["scripts/atlas_core.py\n(Manifest-driven backbone, MSMS route,\nUCO scaffold, DAG, bridges & anti-spoiler)"]
    B["scripts/build.py\n(Python 3.9+ stdlib)"]
    CLI["scripts/atlas_cli.py\n(20 subcommands)"]
    MCP["scripts/atlas_mcp.py\n(MCP stdio: 20 tools, 29 resources, 5 prompts)"]
    O1["dist/index.html\n(Offline editorial SPA + 51 base64 visuals + 20-chapter reader)"]
    O2["dist/atlas_data_bundle.json\n& dist/textbook_compiled.md"]
    O3["dist/agent_catalog.json\n& dist/llms.txt (spoiler-free)"]
    R["scripts/export_release.py\n(.tar.gz, .zip, SHA256SUMS.txt)"]

    M --> C
    M --> B
    D --> C
    T --> C
    A --> B
    C --> B
    C --> CLI
    C --> MCP
    S --> B
    B --> O1
    B --> O2
    B --> O3
    O1 --> R
    O2 --> R
    O3 --> R
```

*Figure 1: Manifest-driven deterministic build and Agent-Native serving pipeline transforming declarative domain config, 4-pillar curriculum architecture, high-school bridge courses, POE lesson guides, 51 verified visual assets, Socratic hint maps, frontend sources, and 20 Markdown chapters into offline human and AI-agent artifacts.*

### Build, Preview & Agent Runtime Commands

| Command | Role | Runtime Dependencies |
| :--- | :--- | :--- |
| `python3 scripts/build.py` | Reads `template_manifest.json` and compiles `dist/index.html` (with base64 `mediaDataUris`), lightweight `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md` (20 chapters), `dist/agent_catalog.json`, and `dist/llms.txt` | Python 3.9+ stdlib |
| `python3 scripts/build.py --check` | Rebuilds in memory and verifies byte-for-byte parity against all 5 committed `dist/` outputs | Python 3.9+ stdlib |
| `python3 scripts/serve.py --port 8000` | Serves allowlisted static assets (`dist/`, `assets/`, `textbook/`, `data/`, `docs/`, `examples/`, `schemas/`, `skills/`) over `127.0.0.1` with HTTP `403` guard | Python 3.9+ stdlib |
| `python3 scripts/atlas_cli.py <cmd>` | Structured read-only CLI (`20` subcommands including `backbone`, `route`, `sparks`, `scaffold`, `bridges`, `bridge`, `media`; JSON/Markdown; strict anti-spoiler quiz/POE/bridge engine) | Python 3.9+ stdlib |
| `python3 scripts/atlas_mcp.py` | Local MCP JSON-RPC 2.0 stdio server (`20` tools, `29` static resources, `3` URI templates, `5` Socratic/affective prompts, dynamically derived manifest enums) | Python 3.9+ stdlib |
| `python3 scripts/export_release.py` | Runs `scripts/build.py --check`, reads `VERSION`, and exports deterministic `.tar.gz`, `.zip`, and `SHA256SUMS.txt` into `./releases/` (or `--out-dir`) | Python 3.9+ stdlib |

---

## 2. Repository Layout & Data Schema Overview

```text
Math-Physics-Atlas/
├── VERSION                      # Single Source of Truth semantic version (3.0.0-rc.1)
├── template_manifest.json       # Declarative reusable STEM template contract (v1.0.0)
├── .gitattributes               # Cross-platform LF line-ending & binary rules for deterministic archives
├── assets/                      # 51 verified visual assets embedded into dist/index.html
│   ├── media/                   # 38 third-party Wikimedia Commons figures (strictly PD / CC0 / CC BY 2.5/3.0/4.0; never relicensed)
│   └── diagrams/                # 13 original vector diagrams (CC-BY-NC-SA-4.0)
├── data/                        # Single source of truth for modules, backbone, primers, bridges, guides, media, graph, paths, refs, hints
│   ├── atlas_content.json       # 4 primers (PR01-PR04) + 12 modules (M01-M12) + 44 quizzes (8 L0 + 36 L1-L3)
│   ├── curriculum_architecture.json # 4 pillars (PL1-PL4), 11 backbone + 5 branch + 6 JIT bridge roles, 16 sparks, 51 transitive shortcuts
│   ├── bridge_courses.json      # 6 high-school zero-jump bridges (B01-B06) + 12 self-check quizzes + unlocksModules
│   ├── lesson_guides.json       # 16 unit guides (PR01-PR04, M01-M12): symbolGlossary, zeroSkipDerivations, poeLab
│   ├── media_manifest.json      # 51-asset provenance manifest (IDs, local paths, byte sizes, SHA-256, licenses, authors, URLs)
│   ├── tutor_hints.json         # 44 quizzes × (3 progressive Socratic hints + 3 distractor diagnostics + transfer probe)
│   ├── knowledge_graph_nodes.csv# 54 nodes (44 core + 4 primers + 6 L0 bridges B01-01..B06-01)
│   ├── knowledge_graph_edges.csv# 149 directed edges (55 prerequisite, 41 bridge_for, 22 primer_for, 20 tool_for, 11 analogy)
│   ├── learning_paths.csv       # 6 structured paths / 39 steps: P0 (8), P1 (6), P2 (5), P3 (6), P4 (4), P5 (10)
│   └── verified_references.csv  # 20 verified external open references (R01-R20, metadata links only)
├── schemas/                     # Draft 2020-12 JSON Schemas (template_manifest, curriculum_architecture, tutor_hints, agent_catalog, tool_io, etc.)
├── skills/                      # Portable Agent Skill (skills/math-physics-tutor/SKILL.md + references/)
├── textbook/                    # Human-editable Markdown textbook (20 chapters total)
│   ├── 00_*.md .. 09_*.md       # 10 core textbook chapters (preface, modules, quiz bank, references)
│   ├── primers/                 # 4 standalone original primer chapters (PR01-PR04)
│   └── bridges/                 # 6 standalone high-school zero-jump bridge chapters (B01-B06)
├── src/                         # Modular frontend source (vanilla HTML5/CSS3/JS, zero bundler)
│   ├── templates/               # Base HTML shell, strict offline CSP meta tags, semantic-zoom graph, lightbox & chapter reader dialogs
│   ├── styles/                  # Editorial design tokens, light/dark themes, responsive & a11y styles
│   └── js/                      # Semantic-zoom graph, 16 interactive kernels, 3-layer depth, JIT bridge drawer, POE lab controller, quiz hints, Aha! log, lightbox, reader, hash router & storage engine
├── scripts/                     # build.py, serve.py, export_release.py, atlas_core.py, atlas_cli.py, atlas_mcp.py
├── dist/                        # 5 compiled outputs (index.html, bundle JSON, merged 20-chapter book, agent_catalog.json, llms.txt)
├── examples/                    # 5 standalone runnable classroom & agent-tutoring scripts (01-05) + README.md
├── tests/                       # 6 automated verification suites (math/physics, graph/backbone, HTML, agent E2E, template contract, hygiene/media)
├── docs/                        # ARCHITECTURE.md, TEMPLATE_ARCHITECTURE.md, DEEP_REVIEW_V3_REPORT.md, VERIFICATION.md, AUDIT_REPORT.md, and AGENT_GUIDE.md
└── LICENSES/                    # Dual noncommercial license texts: PolyForm-Noncommercial-1.0.0.txt (software) and CC-BY-NC-SA-4.0.txt (original educational content)
```

### Core Data Contracts

1. **`template_manifest.json` & `data/curriculum_architecture.json`**:
   - Decouple domain identity, taxonomy/aliases (`桥接短课` -> `bridge`), data paths, textbook `rootDir` & redaction rules, anti-spoiler policies, and UI/MCP defaults from Python engine code; define the **4 Knowledge Pillars (`PL1`–`PL4`)**, `11` backbone units, `5` elective branches, `6` JIT bridges, `16` spoiler-safe `curiositySparks`, `3` route templates, and `51` collapsible `transitiveShortcuts` (see [`docs/TEMPLATE_ARCHITECTURE.md`](TEMPLATE_ARCHITECTURE.md)).
2. **`data/atlas_content.json`**:
   - Holds metadata, structured 7-element pedagogical sections across `PR01`–`PR04` and `M01`–`M12`, interactive simulation parameter presets, and the complete **44-question diagnostic bank** (`8` `L0` public items + `36` `L1`–`L3` graduate items; `L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`).
3. **`data/bridge_courses.json`**:
   - Defines all **6 high-school zero-jump bridge courses (`B01`–`B06`)** covering vector/matrix geometry, derivatives/integrals/partials, complex numbers/Euler phasors, probability/Bayes, differential equations/equilibrium, and waves/potential wells. Each bridge declares `unlocksModules`, worked checkpoints, and 2 `selfCheckQuiz` items (`12` total, with `answerIndex` stripped by default in Agent APIs).
4. **`data/lesson_guides.json`**:
   - Provides deep learning scaffolds for all **16 units (`PR01`–`PR04`, `M01`–`M12`)**: `hsEntryStory`, `symbolGlossary`, `ladderSteps`, `zeroSkipDerivations`, `conditionsAndCounterexamples`, `workedExamples`, `figureIds`, and a full **POE (Predict–Observe–Explain) lab** (`poeLab`) whose `predictAnswerIndex` and `checkAnswerIndex` are withheld by default in Agent APIs.
5. **`data/media_manifest.json` & `assets/`**:
   - Registers all **51 verified local visual assets** (`38` third-party Wikimedia Commons files under `assets/media/` strictly verified as `Public domain`, `CC0`, or `CC BY 2.5/3.0/4.0`, plus `13` original vector diagrams under `assets/diagrams/` licensed `CC-BY-NC-SA-4.0`), recording exact byte sizes, SHA-256 digests, authors, licenses, and canonical source URLs.
   - At build time, `scripts/build.py` base64-encodes all 51 files into `ATLAS_DATA.mediaDataUris` inside `dist/index.html` (ensuring zero remote `<img src="http(s)://...">` requests) while keeping `dist/atlas_data_bundle.json` lightweight by omitting `mediaDataUris`.
6. **`data/tutor_hints.json` & `schemas/*.schema.json`**:
   - Pairs all `44` quizzes (`Q01`–`Q44`) with `132` progressive 3-tier Socratic hints, `132` distractor-specific misconception records, and `44` post-mastery transfer probes, governed by Draft 2020-12 JSON Schemas.
7. **`data/knowledge_graph_nodes.csv` & `data/knowledge_graph_edges.csv`**:
   - **54 nodes**: `44` core concept nodes (`M01`–`M12`) + `4` primer nodes (`PR01`–`PR04`, `L0`) + `6` bridge nodes (`B01-01`–`B06-01`, `L0`).
   - **149 directed edges**: `55` `prerequisite`, `41` `bridge_for` (100% synced with `bridge_courses.json` `unlocksModules`), `22` `primer_for` (100% synced with `primers[].bridgesTo`), `20` `tool_for`, and `11` `analogy` (`51` transitive shortcuts flagged for optional UI decluttering). Strict DAG acyclicity and tier monotonicity (`tier(src) <= tier(tgt)`) hold across `prerequisite ∪ primer_for ∪ bridge_for`.
8. **`data/learning_paths.csv`**:
   - **6 paths (`39` steps total)**: `P0` (`8` steps), `P1` (`6`), `P2` (`5`), `P3` (`6`), `P4` (`4`), and **`P5` (High-School Zero-Jump Track, `10` steps: `PR01 → B01 → B02 → B03 → B04 → B05 → B06 → M01 → M02 → M07`)**, with zero within-path ordering inversions.
9. **`data/verified_references.csv`**:
   - **20 external open references (`R01`–`R20`)** storing bibliographic metadata and public URLs only; copyrighted third-party textbook prose is never redistributed.

---

## 3. Offline-First Design, Agent-Native Guardrails, Embedded Reader, Lightbox & CSP

The compiled `dist/index.html` and local Agent interfaces (`scripts/atlas_cli.py`, `scripts/atlas_mcp.py`) run identically with **zero internet access**:

- **Zero External Requests & Base64 Offline Media**: No CDN fonts, no remote MathJax/KaTeX scripts, no remote `<img src="http(s)://...">` tags, no analytics beacons, and no remote API/SDK calls from the CLI or MCP server. All 51 figures render locally from `data:image/...;base64,...` URIs with an accessible lightbox modal displaying full title, caption, author, license, and source link.
- **Anti-Spoiler Socratic State Machine (`scripts/atlas_core.py`)**: All agent entry points withhold `Q01`–`Q44` answers, `B01`–`B06` `selfCheckQuiz` `answerIndex`, and `PR01`–`M12` `poeLab` `predictAnswerIndex`/`checkAnswerIndex` by default. Premature reveal without `--learner-attempted` is rejected with a policy notice; wrong attempts return misconception diagnostics and remediation nodes (see [`docs/AGENT_GUIDE.md`](AGENT_GUIDE.md)).
- **Embedded Offline 20-Chapter Reader Modal**: `scripts/build.py` embeds all `20` Markdown chapters (`00`, `PR01`–`PR04`, `B01`–`B06`, `01`–`09`) inside `dist/index.html` for keyboard-accessible in-app reading (Escape-to-close, focus trapping, math-aware pipe-table parsing, allowlisted `<details>`/`<summary>`).
- **URL Hash Routing & Deep Linking**: View state (active tab including Bridges, selected unit, or active learning path) synchronizes with `window.location.hash` against an explicit ID allowlist before DOM updates.
- **Strict CSP & Hardened Local Preview (`scripts/serve.py`)**: `dist/index.html` embeds `default-src 'none'` with zero `http:`/`https:` loads; `scripts/serve.py` binds exclusively to `127.0.0.1` with an explicit allowlist and HTTP `403` guard blocking dotfiles, traversal, and directory listings.
- **Safe Local State Persistence & Bookmarks**: Learner progress, quiz scores, POE lab completions, theme preference, and bookmarks are saved strictly in browser `localStorage` under a versioned namespace with schema-validated JSON import/export.

---

## 4. Accessibility Architecture

- **Semantic HTML5 Landmarks**: `<header>`, `<nav>`, `<main>`, `<section>`, `<dialog>` / modal ARIA roles (`#chapter-modal` and figure lightbox), and `<footer>` with skip-to-content link and logical heading hierarchy (`<h1>` -> `<h2>` -> `<h3>`).
- **Full Keyboard Navigation**: Roving `tabindex` on top navigation tabs, focus restoration across modals/graph/quizzes/examples, `PageUp`/`PageDown` stepping on dense lab sliders, and visible focus rings.
- **ARIA Live Readouts**: All 16 interactive simulation canvases link `aria-describedby="lab-readouts"` so screen readers announce live quantitative outputs alongside visual plots.
- **Visual Ergonomics**: High-contrast editorial light and dark color schemes (WCAG 2.1 AA text `>= 4.5:1`, UI border `>= 3.0:1`), zero `light-dark()` CSS calls for Safari 15/16 compatibility, responsive mobile layout (`<= 640px`), and dark-mode-safe `@media print` token resets.

---

## 5. Extending the Atlas (Adding a New Bridge, Primer, or Module)

To add a new Bridge (`B07`), Primer (`PR05`), or Core Module (`M13`) cleanly:

1. **Author Content & Data**:
   - Add the structured entry to `data/bridge_courses.json` or `data/atlas_content.json` plus a matching guide in `data/lesson_guides.json`.
   - Write the matching Markdown chapter in `textbook/bridges/`, `textbook/primers/`, or `textbook/`.
   - Register concept node(s) in `data/knowledge_graph_nodes.csv`, typed edges in `data/knowledge_graph_edges.csv` (preserving `prerequisite ∪ primer_for ∪ bridge_for` DAG acyclicity and tier monotonicity), and path placement in `data/learning_paths.csv`.
   - If adding any visual asset, verify strict third-party license compatibility (`Public domain`, `CC0`, or `CC BY 2.0/2.5/3.0/4.0` — never `SA`/`NC`/`ND`/`GFDL`/`Fair`/`Copyrighted`), register exact size & SHA-256 in `data/media_manifest.json`, and tabulate provenance in `SOURCES_AND_LICENSES.md`.
2. **Maintain Quiz & Anti-Spoiler Balance**:
   - Keep `Q01`–`Q44` tier/key balance and update `data/tutor_hints.json` & `textbook/08` if adding diagnostic items; ensure Agent interfaces strip all answer keys by default.
3. **Add Interactive Kernel & Tests**:
   - Add independent SymPy/SciPy/NumPy verification cases in `tests/verify_math_physics.py`, graph/path checks in `tests/verify_atlas_graph.py`, and HTML/agent/media checks in `tests/verify_html_app.py`, `tests/verify_agent_interfaces.py`, and `tests/verify_release_hygiene.py`.
4. **Rebuild & Verify**:
   - Run `make build && make check-build && make test && make examples && make release` and confirm zero errors before committing.
