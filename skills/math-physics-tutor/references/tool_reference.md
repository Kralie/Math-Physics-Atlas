# Math-Physics Atlas — Agent Tool & Command Reference (`v3.0.0-rc.1`)

Both `scripts/atlas_cli.py` and `scripts/atlas_mcp.py` wrap the exact same zero-dependency Python engine (`scripts/atlas_core.py`, Python 3.9+ standard library only), configured declaratively by `template_manifest.json` (`templateSchemaVersion: 1.0.0`).

## Curriculum Scope (`v3.0.0-rc.1`)

- **4-Pillar Knowledge Backbone (`data/curriculum_architecture.json`)**: `4` macro pillars (`PL1`–`PL4`), `11` non-blocking backbone units, `5` elective advanced branches (`M03`, `PR02`, `PR04`, `M11`, `M09`), `6` Just-in-Time (JIT) high-school bridges (`B01`–`B06`), `16` spoiler-free Curiosity Sparks & dual-layer Textbook/LLM Blind-Spot lenses, `3` route templates (`15m_spark`, `2h_sprint`, `full_mastery`), and `51` collapsible transitive shortcut edges
- **Units**: `6` high-school zero-jump bridges (`B01`–`B06`), `4` L0 primers (`PR01`–`PR04`), `12` core modules (`M01`–`M12`) — `22` units total
- **Knowledge Graph**: `54` concept nodes (`44` core + `4` primers + `6` bridges `B01-01`..`B06-01`), `149` directed DAG edges (including `41` `bridge_for` edges; `51` marked as transitive shortcuts for clean 3-level semantic zoom)
- **Learning Paths**: `6` legacy graded paths (`P0`–`P5`, `39` ordered steps total) preserved alongside dynamic `personalize_route`
- **Textbook & Guides**: `20` textbook chapters (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`), `16` zero-skip lesson guides with POE interactive labs (`PR01`–`PR04`, `M01`–`M12`)
- **Visual Assets & Practice**: `51` verified visual assets (`38` Wikimedia Commons `Public domain`/`CC0`/`CC BY 2.5/3.0/4.0` figures + `13` original `CC-BY-NC-SA-4.0` SVGs), `44` anti-spoiler quizzes (`Q01`–`Q44`) + `12` bridge self-checks, `20` verified open references (`R01`–`R20`)

## CLI Subcommand Map (`python3 scripts/atlas_cli.py <cmd>`, 20 Subcommands <-> 20 MCP Tools)

Global flags (accepted before or after `<cmd>`): `--format json|md` (default `json`), `--compact`, `--repo-root <dir>`.

| Subcommand (20) | Equivalent MCP Tool (20) | Purpose | Anti-Spoiler Behavior |
| :--- | :--- | :--- | :--- |
| `catalog` | `get_catalog` | Overview of 4 pillars, 6 bridges, 4 primers, 12 modules, 54 nodes, 149 edges (51 shortcuts), 6 paths, 20 chapters, 16 lesson guides, 51 visual assets, 44 quiz counts, 20 refs, and template contract version | Zero quiz, bridge, POE, or post-lab blind-spot answers included |
| `backbone [--pillar PL1..PL4] [--no-branches] [--no-bridges] [--include-atoms]` | `get_curriculum_backbone` | 4-Pillar Knowledge Backbone (`PL1`–`PL4`), separating 11 backbone units, 5 elective branches, 6 JIT bridges, and 3-level semantic zoom metadata (`pillar` -> `module` -> `atom`) | Strictly spoiler-free |
| `route [--goal ID] [--background ...] [--budget N] [--mastered ...] [--mode 15m_spark\|2h_sprint\|full_mastery] [--pillar PL1..PL4] [--include-branches]` | `personalize_route` | Dynamic atomic Minimal Sufficient Mastery Set (MSMS) study route calibrated to background (`high_school`, `undergrad_stem`, `grad_researcher`, `curious_public`), time budget (`15..600` min), and mode, with Just-in-Time `B01`–`B06` bridge injection | Strictly spoiler-free (`answers_revealed: false`) |
| `sparks [--unit ID] [--pillar PL1..PL4] [--featured] [--limit N]` | `get_curiosity_sparks` | High-knowability 3-minute curiosity hooks (`hook_question`, `why_surprising`, `try_in_3min`, `real_world_lens` domain teaser, `spoiler_safe_blind_spot`) for anti-aversion entry | Strips post-lab `textbookBlindSpot`, gates `real_world_lens` full mechanism until post-lab unlock, and strips all POE/quiz answers (`answers_revealed: false`) |
| `scaffold [--unit ID] [--quiz Qxx] [--level l0..l4] [--state curious\|neutral\|stuck\|frustrated\|confident] [--choice A..D] [--attempt N]` | `adaptive_scaffold` | UCO 5-level cognitive-load scaffolding (`l0` metacognitive -> `l4` parallel worked analog) + deterministic affective de-escalation policy + inline JIT bridge escape hatch | Never reveals the target quiz's answer (`answer_revealed: false`); validates `unit_id` vs `quiz_id` (`UNIT_QUIZ_MISMATCH`); `l4` filters out target-overlapping examples and serves a strictly spoiler-free parallel analog |
| `bridges` | `atlas_list_bridges` | List all 6 high-school bridge micro-courses (`B01`–`B06`) with starting points, unlocked modules, reading times, figure IDs, and self-check counts | Strictly spoiler-free (`selfCheckQuiz` omitted) |
| `bridge <B01..B06> [--include-answers]` | `atlas_get_bridge` | Fetch full bridge micro-course (`symbolGlossary`, `coreConcepts`, `zeroSkipDerivations`, `workedExamples`, `pitfalls`, resolved figures, `selfCheckQuiz`) | Strips `selfCheckQuiz` `answerIndex`, `answer_letter`, and `explanation` by default unless `--include-answers` / `include_answers=true` |
| `media [--unit <ID>]` | `atlas_list_media` | List all 51 verified visual assets (`38` Wikimedia Commons + `13` original SVGs) with captions, `observation_points_zh`, authors, licenses, and source URLs; optional unit filter | Attribution & license metadata preserved verbatim |
| `search "<q>" [--types ...] [--domain math\|physics\|measurement\|primer\|bridge] [--tier L0..L3] [--limit N]` | `search_atlas` | Bilingual Chinese/English search across `node`, `module`, `primer`, `bridge`, `quiz`, `chapter`, `reference`, and `media` (normalizes `"桥接短课"` -> `"bridge"`) | Quiz hits index stems/options only; Chapter `08` excludes solution appendix and `B01`–`B06` exclude `<details>` solutions |
| `node <node_id>` | `get_concept_node` | Concept card (`M01-01`..`M12-04`, `PR01`..`PR04`, `B01-01`..`B06-01`), core formula, applicability, pitfall, direct prereqs, downstream nodes, linked quizzes | Quiz IDs & tiers only |
| `prereqs <target_id> [--mastered ID1,ID2] [--no-primers]` | `get_prerequisites` | Transitive prerequisite DAG closure (including `primer_for` and `bridge_for` edges by default) & Kahn topological study order | N/A |
| `lesson <unit_id> [--section summary\|intuition\|derivations\|examples\|pitfalls\|connections\|all] [--include-poe-answers] [--strict-predict-first]` (alias: `unit`) | `get_concept_lesson` | Layered retrieval for `M01`–`M12`, `PR01`–`PR04`, or `B01`–`B06`; attaches `architecture`, `curiosity_spark`, `lesson_guide`, and post-lab-gated `textbook_blind_spot` | Quiz IDs only; `poeLab` strips answers/`explainSynthesis`/`presets[].hint` by default; `strict_predict_first=true` also redacts pre-lab numeric spoilers (e.g., `M06`), gates `real_world_lens` full mechanisms, and withholds post-lab `textbook_blind_spot` until unlocked |
| `chapter <ref> [--section "<heading>"] [--max-chars N] [--offset K] [--include-solutions --learner-attempted]` | `get_textbook_chapter` | Textbook Markdown outline + token-budgeted slice for all 20 chapters (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`) | Redacts Chapter `08` solution appendix AND `B01`–`B06` `<details>` self-check solutions by default (`solutions_redacted: true`; requires **both** `--include-solutions` and `--learner-attempted` to unlock) |
| `path [P0..P5]` | `list_learning_paths` | All 6 legacy graded learning paths (`P0`–`P5`, 39 steps total) with milestones & quiz IDs | Quiz IDs only |
| `plan <target_id> [--mastered ...] [--max-minutes N] [--no-primers]` | `build_study_plan` | Time-budgeted, prerequisite-respecting session plan + Socratic checkpoints | Quiz IDs only |
| `quizzes [--module ID] [--tier L0..L3] [--node ID]` | `list_quizzes` | Filtered quiz metadata list across all 44 quizzes (`Q01`–`Q44`) | Zero answers included (`answer_revealed: false`) |
| `quiz <Q01..Q44> [--reveal --learner-attempted]` | `get_quiz_item` | Retrieve stem & options A–D | Withholds answer unless **both** `--reveal` and `--learner-attempted` are passed |
| `hint <Q01..Q44> [--tier 1\|2\|3] [--choice A\|B\|C\|D]` | `get_socratic_hint` | Progressive Socratic hint + optional distractor misconception probe | Never reveals or confirms the correct answer (non-oracle hint mode) |
| `check <Q01..Q44> --choice A\|B\|C\|D [--attempt N] [--reveal-on-wrong]` | `evaluate_learner_attempt` | Grade learner choice, diagnose misconception, list remediation nodes | On wrong attempt, withholds answer unless `--reveal-on-wrong` AND `--attempt >= 3` |
| `refs [--module ID] [--ref R01..R20]` | `get_references` | Verified open-access textbook & metrology references (`R01`–`R20`) | N/A |

## MCP Resources, Templates & Prompt Templates (`scripts/atlas_mcp.py`)

- **Static Resources (`resources/list`, 29 items)**:
  - `atlas://catalog` — Spoiler-free full JSON catalog (`dist/agent_catalog.json` schema)
  - `atlas://llms.txt` — Concise LLM entrypoint manifest
  - `atlas://backbone` — 4-Pillar Knowledge Backbone (`PL1`–`PL4`), branches, JIT bridges & semantic zoom map
  - `atlas://sparks` — All 16 spoiler-free Curiosity Sparks & real-world domain teasers
  - `atlas://paths` — All 6 legacy learning paths (`P0`–`P5`, 39 steps)
  - `atlas://bridges` — Spoiler-free summary of all 6 high-school bridge micro-courses (`B01`–`B06`)
  - `atlas://media` — Complete manifest of all 51 verified visual assets (`38` Wikimedia Commons + `13` original SVGs)
  - `atlas://lessons/B01`–`atlas://lessons/B06` — Summary cards for all 6 high-school bridges (6 resources)
  - `atlas://lessons/PR01`–`atlas://lessons/PR04` — Summary lesson cards with spoiler-free `lesson_guide` for all 4 L0 primers (4 resources)
  - `atlas://lessons/M01`–`atlas://lessons/M12` — Summary lesson cards with spoiler-free `lesson_guide` for all 12 core modules (12 resources)
- **Dynamic Resource Templates (`resources/templates/list`, 3 templates)**:
  - `atlas://lessons/{unit_id}` — Summary lesson card for any unit (`B01`–`B06`, `PR01`–`PR04`, `M01`–`M12`; POE answers, `explainSynthesis`, and `presets[].hint` stripped)
  - `atlas://nodes/{node_id}` — Node neighborhood card for any of the 54 graph nodes
  - `atlas://chapters/{chapter_id}` — Bounded textbook chapter payload (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`; Chapter `08` solution appendix and `B01`–`B06` `<details>` quiz solutions redacted by default)
- **Prompts (`prompts/list`, 5 templates)**:
  - `socratic_tutor_session(topic, learner_level)`
  - `diagnose_and_remediate(quiz_id, learner_choice)`
  - `study_plan_coach(target_id, max_minutes)`
  - `curiosity_spark_onboarding(background, time_budget_minutes)`
  - `adaptive_deescalation_coach(unit_id, learner_state, quiz_id)`

## Structured Error Codes

On invalid IDs or arguments, CLI exits with code `2` and emits `{"error": {"code": "...", "message": "...", "details": {...}}}`; MCP `tools/call` enforces strict JSON Schema argument validation (returning JSON-RPC `-32602` on type/enum/extra-field violations) and returns `isError: true` with the identical structured error JSON on domain lookup errors (`NODE_NOT_FOUND`, `UNIT_NOT_FOUND`, `BRIDGE_NOT_FOUND`, `PILLAR_NOT_FOUND`, `QUIZ_NOT_FOUND`, `UNIT_QUIZ_MISMATCH`, `CHAPTER_NOT_FOUND`, `SOLUTION_REDACTED`, etc.).
