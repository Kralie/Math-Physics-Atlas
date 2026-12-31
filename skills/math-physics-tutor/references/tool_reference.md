# Math-Physics Atlas — Agent Tool & Command Reference (`v2.0.0-rc.4`)

Both `scripts/atlas_cli.py` and `scripts/atlas_mcp.py` wrap the exact same zero-dependency Python engine (`scripts/atlas_core.py`, Python 3.9+ standard library only).

## Curriculum Scope (`v2.0.0-rc.4`)

- **Units**: `6` high-school zero-jump bridges (`B01`–`B06`), `4` L0 primers (`PR01`–`PR04`), `12` core modules (`M01`–`M12`) — `22` units total
- **Knowledge Graph**: `54` concept nodes (`44` core + `4` primers + `6` bridges `B01-01`..`B06-01`), `149` directed DAG edges (including `41` `bridge_for` edges)
- **Learning Paths**: `6` graded paths (`P0`–`P5`, `39` ordered steps total, including `P5` high-school zero-jump master track)
- **Textbook & Guides**: `20` textbook chapters (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`), `16` zero-skip lesson guides with POE interactive labs (`PR01`–`PR04`, `M01`–`M12`)
- **Visual Assets & Practice**: `51` verified visual assets (`38` Wikimedia Commons `Public domain`/`CC0`/`CC BY 2.5/3.0/4.0` figures + `13` original `CC-BY-NC-SA-4.0` SVGs), `44` anti-spoiler quizzes (`Q01`–`Q44`) + `12` bridge self-checks, `20` verified open references (`R01`–`R20`)

## CLI Subcommand Map (`python3 scripts/atlas_cli.py <cmd>`, 16 Subcommands <-> 16 MCP Tools)

Global flags (accepted before or after `<cmd>`): `--format json|md` (default `json`), `--compact`, `--repo-root <dir>`.

| Subcommand (16) | Equivalent MCP Tool (16) | Purpose | Anti-Spoiler Behavior |
| :--- | :--- | :--- | :--- |
| `catalog` | `get_catalog` | Overview of 6 bridges (`B01`–`B06`), 4 primers (`PR01`–`PR04`), 12 modules (`M01`–`M12`), 54 nodes, 149 edges, 6 paths (`P0`–`P5`, 39 steps), 20 chapters, 16 lesson guides, 51 visual assets, 44 quiz counts, 20 refs | Zero quiz, bridge, or POE answers included |
| `bridges` | `atlas_list_bridges` | List all 6 high-school bridge micro-courses (`B01`–`B06`) with starting points, unlocked modules, reading times, figure IDs, and self-check counts | Strictly spoiler-free (`selfCheckQuiz` omitted) |
| `bridge <B01..B06> [--include-answers]` | `atlas_get_bridge` | Fetch full bridge micro-course (`symbolGlossary`, `coreConcepts`, `zeroSkipDerivations`, `workedExamples`, `pitfalls`, resolved figures, `selfCheckQuiz`) | Strips `selfCheckQuiz` `answerIndex`, `answer_letter`, and `explanation` by default unless `--include-answers` / `include_answers=true` |
| `media [--unit <ID>]` | `atlas_list_media` | List all 51 verified visual assets (`38` Wikimedia Commons + `13` original SVGs) with captions, `observation_points_zh`, authors, licenses, and source URLs; optional unit filter (`B01`–`B06`, `PR01`–`PR04`, `M01`–`M12`) | N/A (attribution & license metadata preserved verbatim) |
| `search "<q>" [--types ...] [--domain math\|physics\|measurement\|primer\|bridge] [--tier L0..L3] [--limit N]` | `search_atlas` | Bilingual Chinese/English search across `node`, `module`, `primer`, `bridge`, `quiz`, `chapter`, `reference`, and `media` | Quiz hits index stems/options only; Chapter `08` excludes solution appendix and `B01`–`B06` exclude `<details>` solutions |
| `node <node_id>` | `get_concept_node` | Concept card (`M01-01`..`M12-04`, `PR01`..`PR04`, `B01-01`..`B06-01`), core formula, applicability, pitfall, direct prereqs, downstream nodes, linked quizzes | Quiz IDs & tiers only |
| `prereqs <target_id> [--mastered ID1,ID2] [--no-primers]` | `get_prerequisites` | Transitive prerequisite DAG closure (including `primer_for` and `bridge_for` edges by default) & Kahn topological study order | N/A |
| `lesson <unit_id> [--section summary\|intuition\|derivations\|examples\|pitfalls\|connections\|all] [--include-poe-answers]` (alias: `unit`) | `get_concept_lesson` | Layered retrieval for `M01`–`M12`, `PR01`–`PR04`, or `B01`–`B06`; `summary`/`all` attaches `lesson_guide` (`symbolGlossary`, `ladderSteps`, `zeroSkipDerivations`, `conditionsAndCounterexamples`, resolved figures, `poeLab`) | Quiz IDs only; `poeLab` strips `predictAnswerIndex`, `predictExplanation`, `checkAnswerIndex`, `checkExplanation`, `explainSynthesis`, and each `presets[].hint` by default (keeping `presets[].name`, `values`, and optional `chips`) until `--include-poe-answers` / `strict_predict_first`, `include_poe_answers=true` |
| `chapter <ref> [--section "<heading>"] [--max-chars N] [--offset K] [--include-solutions --learner-attempted]` | `get_textbook_chapter` | Textbook Markdown outline + token-budgeted slice for all 20 chapters (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`) | Redacts Chapter `08` solution appendix AND `B01`–`B06` `<details>` self-check solutions by default (`solutions_redacted: true`; requires **both** `--include-solutions` and `--learner-attempted` to unlock) |
| `path [P0..P5]` | `list_learning_paths` | All 6 graded learning paths (`P0`–`P5`, 39 steps total) with milestones & quiz IDs | Quiz IDs only |
| `plan <target_id> [--mastered ...] [--max-minutes N] [--no-primers]` | `build_study_plan` | Time-budgeted, prerequisite-respecting session plan + Socratic checkpoints | Quiz IDs only |
| `quizzes [--module ID] [--tier L0..L3] [--node ID]` | `list_quizzes` | Filtered quiz metadata list across all 44 quizzes (`Q01`–`Q44`) | Zero answers included (`answer_revealed: false`) |
| `quiz <Q01..Q44> [--reveal --learner-attempted]` | `get_quiz_item` | Retrieve stem & options A–D | Withholds answer unless **both** `--reveal` and `--learner-attempted` are passed |
| `hint <Q01..Q44> [--tier 1\|2\|3] [--choice A\|B\|C\|D]` | `get_socratic_hint` | Progressive Socratic hint + optional distractor misconception probe | Never reveals or confirms the correct answer (non-oracle hint mode) |
| `check <Q01..Q44> --choice A\|B\|C\|D [--attempt N] [--reveal-on-wrong]` | `evaluate_learner_attempt` | Grade learner choice, diagnose misconception, list remediation nodes | On wrong attempt, withholds answer unless `--reveal-on-wrong` AND `--attempt >= 3` |
| `refs [--module ID] [--ref R01..R20]` | `get_references` | Verified open-access textbook & metrology references (`R01`–`R20`) | N/A |

## MCP Resources, Templates & Prompt Templates (`scripts/atlas_mcp.py`)

- **Static Resources (`resources/list`, 27 items)**:
  - `atlas://catalog` — Spoiler-free full JSON catalog (`dist/agent_catalog.json` schema)
  - `atlas://llms.txt` — Concise LLM entrypoint manifest
  - `atlas://paths` — All 6 learning paths (`P0`–`P5`, 39 steps)
  - `atlas://bridges` — Spoiler-free summary of all 6 high-school bridge micro-courses (`B01`–`B06`)
  - `atlas://media` — Complete manifest of all 51 verified visual assets (`38` Wikimedia Commons + `13` original SVGs)
  - `atlas://lessons/B01`–`atlas://lessons/B06` — Summary cards for all 6 high-school bridges (6 resources)
  - `atlas://lessons/PR01`–`atlas://lessons/PR04` — Summary lesson cards with spoiler-free `lesson_guide` for all 4 L0 primers (4 resources)
  - `atlas://lessons/M01`–`atlas://lessons/M12` — Summary lesson cards with spoiler-free `lesson_guide` for all 12 core modules (12 resources)
- **Dynamic Resource Templates (`resources/templates/list`, 3 templates)**:
  - `atlas://lessons/{unit_id}` — Summary lesson card for any unit (`B01`–`B06`, `PR01`–`PR04`, `M01`–`M12`; POE answers, `explainSynthesis`, and `presets[].hint` stripped)
  - `atlas://nodes/{node_id}` — Node neighborhood card for any of the 54 graph nodes (`B01-01`..`B06-01`, `PR01`..`PR04`, `M01-01`..`M12-04`)
  - `atlas://chapters/{chapter_id}` — Bounded textbook chapter payload (`00`, `B01`–`B06`, `PR01`–`PR04`, `01`–`09`; Chapter `08` solution appendix and `B01`–`B06` `<details>` quiz solutions redacted by default)
- **Prompts (`prompts/list`, 3 templates)**:
  - `socratic_tutor_session(topic, learner_level)`
  - `diagnose_and_remediate(quiz_id, learner_choice)`
  - `study_plan_coach(target_id, max_minutes)`

## Structured Error Codes

On invalid IDs or arguments, CLI exits with code `2` and emits `{"error": {"code": "...", "message": "...", "details": {...}}}`; MCP `tools/call` enforces strict JSON Schema argument validation (returning JSON-RPC `-32602` on type/enum/extra-field violations) and returns `isError: true` with the identical structured error JSON on domain lookup errors (`NODE_NOT_FOUND`, `UNIT_NOT_FOUND`, `BRIDGE_NOT_FOUND`, `QUIZ_NOT_FOUND`, `CHAPTER_NOT_FOUND`, `SOLUTION_REDACTED`, etc.).
