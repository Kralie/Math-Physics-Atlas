# Math-Physics Atlas — Agent Tool & Command Reference

Both `scripts/atlas_cli.py` and `scripts/atlas_mcp.py` wrap the exact same zero-dependency Python engine (`scripts/atlas_core.py`).

## CLI Subcommand Map (`python3 scripts/atlas_cli.py <cmd>`)

Global flags (accepted before or after `<cmd>`): `--format json|md` (default `json`), `--compact`, `--repo-root <dir>`.

| Subcommand | Equivalent MCP Tool | Purpose | Anti-Spoiler Behavior |
| :--- | :--- | :--- | :--- |
| `catalog` | `get_catalog` | Overview of 4 primers, 12 modules, 48 nodes, 108 edges, 5 paths, 14 chapters, 44 quiz counts | Zero answers included |
| `search "<q>" [--types ...] [--domain math\|physics\|measurement\|primer\|bridge] [--tier L0..L3] [--limit N]` | `search_atlas` | Bilingual Chinese/English search across curriculum entities | Quiz hits index stems/options only; Chapter 08 excludes solution appendix |
| `node <node_id>` | `get_concept_node` | Concept card, core formula, applicability, pitfall, direct prereqs, downstream nodes, linked quizzes | Quiz IDs & tiers only |
| `prereqs <target_id> [--mastered ID1,ID2] [--no-primers]` | `get_prerequisites` | Transitive prerequisite DAG closure & Kahn topological study order | N/A |
| `lesson <unit_id> [--section summary\|intuition\|derivations\|examples\|pitfalls\|connections\|all]` | `get_concept_lesson` | Layered retrieval for `M01`–`M12` or `PR01`–`PR04` | Quiz IDs only |
| `chapter <ref> [--section "<heading>"] [--max-chars N] [--offset K] [--include-solutions --learner-attempted]` | `get_textbook_chapter` | Textbook Markdown outline + token-budgeted slice | Redacts Chapter 08 solution appendix by default (requires both flags to unlock) |
| `path [P0..P4]` | `list_learning_paths` | Graded learning paths with milestones & quiz IDs | Quiz IDs only |
| `plan <target_id> [--mastered ...] [--max-minutes N]` | `build_study_plan` | Time-budgeted, prerequisite-respecting session plan + Socratic checkpoints | Quiz IDs only |
| `quizzes [--module ID] [--tier L0..L3] [--node ID]` | `list_quizzes` | Filtered quiz metadata list | Zero answers included |
| `quiz <Q01..Q44> [--reveal --learner-attempted]` | `get_quiz_item` | Retrieve stem & options A–D | Withholds answer unless **both** `--reveal` and `--learner-attempted` are passed |
| `hint <Q01..Q44> [--tier 1\|2\|3] [--choice A\|B\|C\|D]` | `get_socratic_hint` | Progressive Socratic hint + optional distractor misconception probe | Never reveals or confirms the correct answer (non-oracle hint mode) |
| `check <Q01..Q44> --choice A\|B\|C\|D [--attempt N] [--reveal-on-wrong]` | `evaluate_learner_attempt` | Grade learner choice, diagnose misconception, list remediation nodes | On wrong attempt, withholds answer unless `--reveal-on-wrong` AND `--attempt >= 3` |
| `refs [--module ID] [--ref R01..R20]` | `get_references` | Verified open-access textbook & metrology references | N/A |

## MCP Resources, Templates & Prompt Templates (`scripts/atlas_mcp.py`)

- **Static Resources (`resources/list`, 19 items)**:
  - `atlas://catalog` — Spoiler-free full JSON catalog (`dist/agent_catalog.json` schema)
  - `atlas://llms.txt` — Concise LLM entrypoint manifest
  - `atlas://paths` — All 5 learning paths (`P0`–`P4`)
  - `atlas://lessons/{unit_id}` — Summary lesson cards for all 16 units (`PR01`–`PR04`, `M01`–`M12`)
- **Dynamic Resource Templates (`resources/templates/list`, 3 templates)**:
  - `atlas://nodes/{node_id}` — Node neighborhood card for any of the 48 graph nodes
  - `atlas://lessons/{unit_id}` — Summary lesson card for `M01`–`M12` or `PR01`–`PR04`
  - `atlas://chapters/{chapter_id}` — Bounded textbook chapter payload (`00`, `PR01`–`PR04`, `01`–`09`; Chapter 08 solutions redacted by default)
- **Prompts (`prompts/list`, 3 templates)**:
  - `socratic_tutor_session(topic, learner_level)`
  - `diagnose_and_remediate(quiz_id, learner_choice)`
  - `study_plan_coach(target_id, max_minutes)`

## Structured Error Codes

On invalid IDs or arguments, CLI exits with code `2` and emits `{"error": {"code": "...", "message": "...", "details": {...}}}`; MCP `tools/call` enforces strict JSON Schema argument validation (returning JSON-RPC `-32602` on type/enum/extra-field violations) and returns `isError: true` with the identical structured error JSON on domain lookup errors (`NODE_NOT_FOUND`, `QUIZ_NOT_FOUND`, `SOLUTION_REDACTED`, etc.).
