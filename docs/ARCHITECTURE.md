# Architecture Guide (`Kralie/Math-Physics-Atlas` v1.0.0-rc.4)

This document explains the source layout, deterministic build pipeline, data schemas, four-layer Agent-Native tutoring architecture (CLI, MCP stdio server, Agent Skill, spoiler-free catalogs), offline Content Security Policy (CSP), embedded chapter reader and hash routing, accessibility architecture, and extension workflow of `math-physics-atlas`.

---

## 1. End-to-End Build & Data Flow

`math-physics-atlas` separates **structured scientific data** (`data/`), **long-form Markdown textbooks** (`textbook/`), **modular web frontend sources** (`src/`), and **shared zero-dependency Agent interfaces** (`scripts/atlas_core.py`, `scripts/atlas_cli.py`, `scripts/atlas_mcp.py`, `schemas/`, `skills/`). A single zero-dependency Python compiler (`scripts/build.py`, Python 3.9+ stdlib only) deterministically assembles all five offline and agent-ready distribution artifacts under `dist/`.

```mermaid
flowchart LR
    D["data/\n• atlas_content.json\n• tutor_hints.json\n• knowledge_graph_nodes.csv\n• knowledge_graph_edges.csv\n• learning_paths.csv\n• verified_references.csv"]
    S["src/\n• templates/\n• styles/\n• js/"]
    T["textbook/\n• 00..09 core chapters\n• primers/PR01..PR04"]
    C["scripts/atlas_core.py\n(Shared query, DAG, planner & anti-spoiler engine)"]
    B["scripts/build.py\n(Python 3.9+ stdlib)"]
    CLI["scripts/atlas_cli.py\n(13 subcommands)"]
    MCP["scripts/atlas_mcp.py\n(MCP stdio: 13 tools, resources, 3 prompts)"]
    O1["dist/index.html\n(Offline human SPA + reader)"]
    O2["dist/atlas_data_bundle.json\n& dist/textbook_compiled.md"]
    O3["dist/agent_catalog.json\n& dist/llms.txt (spoiler-free)"]
    R["scripts/export_release.py\n(.tar.gz, .zip, SHA256SUMS.txt)"]

    D --> C
    T --> C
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

*Figure 1: Deterministic build and Agent-Native serving pipeline transforming structured curriculum data, Socratic hint maps, frontend sources, and Markdown chapters into offline human and AI-agent artifacts.*

### Build, Preview & Agent Runtime Commands

| Command | Role | Runtime Dependencies |
| :--- | :--- | :--- |
| `python3 scripts/build.py` | Compiles `dist/index.html`, `dist/atlas_data_bundle.json`, `dist/textbook_compiled.md`, `dist/agent_catalog.json`, and `dist/llms.txt` | Python 3.9+ stdlib |
| `python3 scripts/build.py --check` | Rebuilds in memory and verifies byte-for-byte parity against all 5 committed `dist/` outputs | Python 3.9+ stdlib |
| `python3 scripts/serve.py --port 8000` | Serves allowlisted static assets (`dist/`, `textbook/`, `data/`, `docs/`, `examples/`, `schemas/`, `skills/`) over `127.0.0.1` with HTTP `403` guard | Python 3.9+ stdlib |
| `python3 scripts/atlas_cli.py <cmd>` | Structured read-only CLI (`13` subcommands, JSON/Markdown, strict anti-spoiler quiz/hint/check engine) | Python 3.9+ stdlib |
| `python3 scripts/atlas_mcp.py` | Local MCP JSON-RPC 2.0 stdio server (`13` tools, `resources/*`, `3` Socratic `prompts/*`; NDJSON & `Content-Length`) | Python 3.9+ stdlib |
| `python3 scripts/export_release.py` | Runs `scripts/build.py --check`, reads `VERSION`, and exports deterministic `.tar.gz`, `.zip`, and `SHA256SUMS.txt` into `./releases/` (or `--out-dir`) | Python 3.9+ stdlib |

---

## 2. Repository Layout & Data Schema Overview

```text
math-physics-atlas/
├── VERSION                      # Single Source of Truth semantic version (1.0.0-rc.4)
├── .gitattributes               # Cross-platform LF line-ending & binary rules for deterministic archives
├── data/                        # Single source of truth for modules, primers, graph, paths, references, hints
│   ├── atlas_content.json       # 4 primers (PR01-PR04) + 12 modules (M01-M12) + 44 quizzes (8 L0 + 36 L1-L3)
│   ├── tutor_hints.json         # 44 quizzes × (3 progressive Socratic hints + 3 distractor diagnostics + transfer probe)
│   ├── knowledge_graph_nodes.csv# 48 nodes (44 core concept nodes + 4 primer nodes)
│   ├── knowledge_graph_edges.csv# 108 directed relations (prerequisite DAG, tool_for, analogy, primer_for)
│   ├── learning_paths.csv       # 5 structured paths / 29 steps: P0 (8 steps) + P1-P4 (6/5/6/4 steps)
│   └── verified_references.csv  # 20 verified external open references (R01-R20, metadata links only)
├── schemas/                     # Draft 2020-12 JSON Schemas (tutor_hints, agent_catalog, tool_io)
├── skills/                      # Portable Agent Skill (skills/math-physics-tutor/SKILL.md + references/)
├── textbook/                    # Human-editable Markdown textbook
│   ├── 00_*.md .. 09_*.md       # 10 core textbook chapters (preface, modules, quiz bank, references)
│   └── primers/                 # 4 standalone original primer chapters (PR01-PR04)
├── src/                         # Modular frontend source (vanilla HTML5/CSS3/JS, zero bundler)
│   ├── templates/               # Base HTML shell & strict offline CSP meta tags
│   ├── styles/                  # Design tokens, light/dark themes, responsive & a11y styles
│   └── js/                      # Graph layout, interactive math/physics kernels, reader modal, hash router, quiz & storage engine
├── scripts/                     # build.py, serve.py, export_release.py, atlas_core.py, atlas_cli.py, atlas_mcp.py
├── dist/                        # 5 compiled outputs (index.html, bundle JSON, merged book, agent_catalog.json, llms.txt)
├── examples/                    # 5 standalone runnable classroom & agent-tutoring scripts (01-05) + README.md
├── tests/                       # 5 automated verification suites (math/physics, graph, HTML, agent E2E, hygiene)
├── docs/                        # ARCHITECTURE.md, VERIFICATION.md, AUDIT_REPORT.md, and AGENT_GUIDE.md
└── LICENSES/                    # Dual noncommercial license texts: PolyForm-Noncommercial-1.0.0.txt (software) and CC-BY-NC-SA-4.0.txt (educational content, verbatim official legal code)
```

### Core Data Contracts

1. **`data/atlas_content.json`**:
   - Holds metadata, structured 7-element pedagogical sections (public intuition hook, one-line intuition, core equations, toggleable worked examples, applicability/failure boundaries, common misconceptions/counterexamples, cross-module links), interactive simulation parameter presets, and the complete **44-question diagnostic bank** (`8` `L0` public items + `36` `L1`–`L3` graduate items; `L0/L1/L2/L3 = 8/12/12/12`, `A/B/C/D = 11/11/11/11`).
   - Serves as the canonical content payload embedded into `dist/index.html` and mirrored in `dist/atlas_data_bundle.json`.
2. **`data/tutor_hints.json` & `schemas/*.schema.json`**:
   - Pairs all `44` quizzes (`Q01`–`Q44`) with `132` progressive 3-tier Socratic hints, `132` distractor-specific misconception records (exact 3 wrong options per quiz linked to valid prerequisite remediation nodes), and `44` post-mastery transfer probes.
   - Governed by Draft 2020-12 JSON Schemas (`schemas/tutor_hints.schema.json`, `schemas/agent_catalog.schema.json`, `schemas/tool_io.schema.json`).
   - Compiled into spoiler-free `dist/agent_catalog.json` and `dist/llms.txt` containing zero answer keys or solution explanations.
3. **`data/knowledge_graph_nodes.csv` & `data/knowledge_graph_edges.csv`**:
   - **48 nodes**: `44` concept nodes spanning `M01`–`M12` plus `4` standalone primer nodes (`PR01`–`PR04`).
   - **108 directed edges**: Typed edges separating strict `prerequisite` and `primer_for` edges (forming an acyclic DAG verified by topological sorting with zero tier-monotonicity violations, mirrored by strictly acyclic `connections.prereqs`/`connections.next` in `atlas_content.json`) from lateral conceptual links (`analogy`, `tool_for`).
4. **`data/learning_paths.csv`**:
   - **5 paths (`29` steps total)**: `P0` (Public Curiosity On-Ramp, `8` steps: `PR01 → PR02 → PR03 → PR04 → M01 → M05 → M08 → M10`) for self-guided general readers, plus `P1`–`P4` (Graduate Mastery tracks: `P1` `6` steps, `P2` `5` steps, `P3` `6` steps `PR01 → M08 → M09 → M06 → M10 → M12`, and `P4` `4` steps).
   - Every target referenced by a path step must resolve to a valid primer or module ID.
5. **`data/verified_references.csv`**:
   - **20 external open references (`R01`–`R20`)** citing authoritative open textbooks, university lecture series, and metrology standards. Only bibliographic metadata and public URLs are stored; copyrighted third-party content is never redistributed.

---

## 3. Offline-First Design, Agent-Native Guardrails, Embedded Chapter Reader & CSP

The compiled `dist/index.html` and local Agent interfaces (`scripts/atlas_cli.py`, `scripts/atlas_mcp.py`) run identically with **zero internet access**:

- **Zero External Requests**: No CDN fonts, no remote MathJax/KaTeX scripts, no remote icons, no analytics beacons, and no remote API/SDK calls from the CLI or MCP server.
- **Anti-Spoiler Socratic State Machine (`scripts/atlas_core.py`)**: All agent entry points (`dist/agent_catalog.json`, `catalog`, `search`, `quizzes`, `quiz`, `hint`, and `check` on wrong attempts) withhold answer keys and solution explanations by default. Premature reveal without `--learner-attempted` is rejected with a policy notice; wrong attempts return distractor misconception diagnostics, Socratic follow-up probes, and prerequisite remediation nodes, unlocking explanations on wrong answers only when `attempt >= 3` and explicit `reveal_on_wrong=True` is passed (see [`docs/AGENT_GUIDE.md`](AGENT_GUIDE.md)).
- **Embedded Offline Chapter Reader Modal**: At build time, `scripts/build.py` embeds the primer and textbook Markdown chapters into the single-file bundle so clicking any chapter link inside `dist/index.html` opens an accessible, keyboard-navigable **in-app chapter reader modal** (Escape-to-close, focus trapping, and clean local rendering) instead of triggering broken relative `file://` file links.
- **URL Hash Routing & Deep Linking**: View state (active tab, selected module/primer, or active learning path) synchronizes with `window.location.hash` (sanitized against an explicit ID allowlist before DOM updates), enabling browser Back/Forward navigation and shareable offline deep links without server-side routing.
- **Strict CSP & Hardened Local Preview (`scripts/serve.py`)**:
  - `dist/index.html` embeds a restrictive `Content-Security-Policy` meta tag (`default-src 'none'` with minimal inline/data allowances required for single-file static HTML, and zero `connect-src` / remote `script-src`).
  - `scripts/serve.py` binds exclusively to `127.0.0.1` and enforces an explicit static-asset allowlist (`dist/`, `textbook/`, `data/`, `docs/`, `examples/`, `schemas/`, `skills/`, and root docs) with an **HTTP `403` guard** blocking dotfiles, parent traversal, and non-public repository scripts/tests.
- **Safe Local State Persistence & Bookmarks**: Learner progress (completed modules, quiz scores, active theme, active learning path, and local bookmarks) is saved solely in browser `localStorage` under a versioned namespace. Users can export their state as a plain JSON file and re-import it on another device; imported JSON is strictly schema-validated and rendered through safe DOM APIs (never raw HTML injection).

---

## 4. Accessibility Architecture

`math-physics-atlas` is designed to be usable across assistive technologies, keyboards, and diverse visual preferences:

- **Semantic HTML5 Landmarks**: `<header>`, `<nav>`, `<main>`, `<section>`, `<dialog>` / modal ARIA roles, and `<footer>` structure with a skip-to-content link and logical heading hierarchy (`<h1>` -> `<h2>` -> `<h3>`).
- **Full Keyboard Navigation**: Tab/arrow-key focus management for module tabs, knowledge-graph nodes, quiz radio options, collapsible proof disclosures, chapter reader modal controls, and simulation parameter sliders, with visible focus rings.
- **ARIA Live Readouts**: Interactive simulation metrics (eigenvalues, Gibbs overshoot percentage, orbital energy drift, tunneling probability, pendulum model bias) expose textual readouts alongside `<canvas>`/`<svg>` plots so numerical results remain accessible to screen readers.
- **Visual Ergonomics**: High-contrast light and dark color schemes (WCAG AA contrast targets), responsive single-column mobile layout, scalable typography, and `prefers-reduced-motion` support to pause animations when requested by the OS.

---

## 5. Extending the Atlas (Adding a New Primer or Module)

To add a new Primer (`PR05`) or Core Module (`M13`) cleanly:

1. **Author Content & Data**:
   - Add the structured entry (including the public intuition hook, 2 independent worked examples, and applicability boundaries) to `data/atlas_content.json`.
   - Write the matching Markdown chapter in `textbook/primers/` or `textbook/`.
   - Register concept node(s) in `data/knowledge_graph_nodes.csv`, typed edges in `data/knowledge_graph_edges.csv` (preserving prerequisite DAG acyclicity), and path placement in `data/learning_paths.csv`.
   - Add authoritative open references to `data/verified_references.csv` if new sources are introduced.
2. **Maintain Quiz Balance**:
   - Add balanced diagnostic questions (`L0` for primers; `L1`, `L2`, `L3` for core modules) to both `data/atlas_content.json` and `textbook/08`, keeping overall answer-key counts (`A`/`B`/`C`/`D`) balanced and avoiding length-bias cues.
3. **Add Interactive Kernel & Tests**:
   - Implement the simulation kernel under `src/js/` with bounded numerical parameters and accessible text readouts.
   - Add independent SymPy/SciPy/NumPy verification cases in `tests/verify_math_physics.py` and `tests/verify_html_app.py`.
4. **Rebuild & Verify**:
   - Run `make build && make check-build && make test && make examples && make release` and verify zero errors before committing.
