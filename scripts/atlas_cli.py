#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Structured Agent & Learner CLI for Math-Physics Atlas (Python 3.9+ stdlib only).

Exposes deterministic JSON (default) or Markdown output for curriculum catalog,
bilingual search, prerequisite DAG tracing, layered lessons, bounded textbook
chapter slicing, study planning, anti-spoiler quizzes, 3-tier Socratic hints,
misconception-aware attempt grading, and verified open-access references.

Examples:
  python3 scripts/atlas_cli.py catalog
  python3 scripts/atlas_cli.py bridges
  python3 scripts/atlas_cli.py bridge B01
  python3 scripts/atlas_cli.py media --unit M10
  python3 scripts/atlas_cli.py search "量子隧穿" --limit 5
  python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,M01-01
  python3 scripts/atlas_cli.py lesson M10 --section summary
  python3 scripts/atlas_cli.py chapter 06 --section "势垒" --max-chars 2000
  python3 scripts/atlas_cli.py plan M10-04 --max-minutes 90
  python3 scripts/atlas_cli.py quiz Q30
  python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1
  python3 scripts/atlas_cli.py hint Q30 --tier 1 --choice B
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, Dict, List, Optional

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from atlas_core import AtlasEngine, AtlasError  # noqa: E402


def _split_csv_arg(raw: Optional[str]) -> Optional[List[str]]:
    if not raw:
        return None
    parts = [p.strip() for p in raw.split(",") if p.strip()]
    return parts or None


def _render_markdown(command: str, data: Dict[str, Any]) -> str:
    """Compact human/LLM-readable Markdown rendering for CLI subcommands."""
    if "error" in data:
        err = data["error"]
        return f"**Error (`{err['code']}`)**: {err['message']}\n"

    if command == "catalog":
        c = data["counts"]
        lines = [
            f"# {data['title']} (`v{data['version']}`)",
            "",
            f"- Bridges: {c.get('bridges', 0)} | Primers: {c['primers']} | Modules: {c['modules']} | Nodes: {c['nodes']} | Edges: {c['edges']}",
            f"- Lesson Guides (POE): {c.get('lesson_guides', 0)} | Media: {c.get('media', 0)} | Learning Paths: {c['learning_paths']} | Quizzes: {c['quizzes']} (anti-spoiler) | Chapters: {c['textbook_chapters']} | Refs: {c['verified_references']}",
            "",
        ]
        if data.get("bridges"):
            lines.append("## High-School Bridge Micro-Courses (B01–B06)")
            for b in data["bridges"]:
                unlocks = ", ".join(b.get("unlocksModules", []))
                lines.append(
                    f"- **{b['id']}** ({b['tier']}, {b['readMinutes']}m, unlocks {unlocks}): {b['title']}"
                )
            lines.append("")
        lines.append("## Primers & Modules")
        for p in data["primers"]:
            lines.append(f"- **{p['id']}** ({p['tier']}, {p['read_minutes']}m): {p['title']}")
        for m in data["modules"]:
            lines.append(f"- **{m['id']}** ({m['tier']}, {m['read_minutes']}m): {m['title']} — nodes: {', '.join(m['node_ids'])}")
        return "\n".join(lines) + "\n"

    if command == "bridges":
        lines = [f"## High-School Bridge Micro-Courses ({data['count']} total — anti-spoiler)"]
        for b in data["bridges"]:
            unlocks = ", ".join(b.get("unlocksModules", []))
            figs = ", ".join(b.get("figureIds", [])) or "None"
            lines.append(
                f"- **{b['id']}** ({b['tier']}, {b['readMinutes']} min): {b['title']} ({b['titleEn']})"
                f" — unlocks: {unlocks} | starting point: {b['hsStartingPoint']}"
                f" | figures: {figs} | self-checks: {b['selfCheckCount']} | doc: `{b['docPath']}`"
            )
        return "\n".join(lines) + "\n"

    if command == "bridge":
        lines = [
            f"## {data['id']} — {data['title']} ({data['tier']}, {data['readMinutes']} min)",
            f"- **English**: {data['titleEn']}",
            f"- **High-School Starting Point**: {data['hsStartingPoint']}",
            f"- **Unlocks Modules**: {', '.join(data.get('unlocksModules', [])) or 'None'}",
            f"- **Doc**: `{data['docPath']}`",
        ]
        if data.get("publicHook"):
            lines.extend(["", f"**Hook**: {data['publicHook']}"])
        if data.get("intuition"):
            lines.extend(["", f"**Intuition**: {data['intuition']}"])
        if data.get("symbolGlossary"):
            lines.append("\n### Symbol Glossary")
            for g in data["symbolGlossary"]:
                lines.append(
                    f"- `{g.get('symbol', '')}` (**{g.get('name', '')}**): {g.get('plainMeaning', '')}"
                    + (f" *(HS analogy: {g['hsAnalogy']})*" if g.get("hsAnalogy") else "")
                )
        if data.get("coreConcepts"):
            lines.append("\n### Core Concepts")
            for c in data["coreConcepts"]:
                lines.append(f"- **{c.get('title', '')}**: `{c.get('formula', '')}` — {c.get('plainExplanation', '')}")
        if data.get("zeroSkipDerivations"):
            lines.append("\n### Zero-Skip Derivations")
            for d in data["zeroSkipDerivations"]:
                lines.append(f"#### {d.get('title', '')}")
                for st in d.get("steps", []):
                    lines.append(f"{st.get('step', '')}. {st.get('action', '')}: `{st.get('math', '')}` ({st.get('why', '')})")
        if data.get("workedExamples"):
            lines.append("\n### Worked Examples")
            for ex in data["workedExamples"]:
                lines.append(f"- **{ex.get('title', '')}**: {ex.get('problem', '')} -> **Answer**: {ex.get('answer', '')}")
        if data.get("pitfalls"):
            lines.append("\n### Common Pitfalls")
            for pf in data["pitfalls"]:
                if isinstance(pf, dict):
                    lines.append(f"- **Myth**: {pf.get('myth', '')} -> **Truth**: {pf.get('truth', '')}")
                else:
                    lines.append(f"- {pf}")
        if data.get("figures"):
            lines.append("\n### Verified Figures")
            for fig in data["figures"]:
                lines.append(
                    f"- **{fig['id']}** (`{fig['local_path']}`, {fig['license']}, {fig['author']}): {fig['caption_zh']}"
                )
                for pt in fig.get("observation_points_zh", []):
                    lines.append(f"  - Observation: {pt}")
        if data.get("selfCheckQuiz"):
            lines.append("\n### Self-Check Quiz")
            for q in data["selfCheckQuiz"]:
                lines.append(f"- **{q['id']}**: {q['prompt']}")
                for idx, ch in enumerate(q.get("choices", [])):
                    letter = ("A", "B", "C", "D")[idx] if idx < 4 else str(idx)
                    lines.append(f"  - **{letter}**. {ch}")
                if q.get("answer_revealed"):
                    lines.append(f"  - **Answer**: {q.get('answer_letter', '')} — {q.get('explanation', '')}")
                else:
                    lines.append("  - _Answer withheld (anti-spoiler)._")
        return "\n".join(lines) + "\n"

    if command == "media":
        filt = f" (unit={data['unit_filter']})" if data.get("unit_filter") else ""
        lines = [f"## Verified Visual Assets{filt} ({data['count']} items)"]
        for item in data["items"]:
            units = ", ".join(item.get("units", []))
            lines.append(
                f"- **{item['id']}** [{item['source_type']}, `{item['mime']}`] (`{item['local_path']}`) — units: {units}"
            )
            lines.append(f"  - Caption: {item['caption_zh']}")
            lines.append(f"  - Attribution: {item['author']} | License: {item['license']} | Source: {item['source_url']}")
            for pt in item.get("observation_points_zh", []):
                lines.append(f"  - Observation: {pt}")
        return "\n".join(lines) + "\n"

    if command == "search":
        lines = [f"## Search: `{data['query']}` ({data['total_matches']} matches)"]
        for r in data["results"]:
            lines.append(f"- [{r['type']}] **{r['id']}** ({r.get('tier', '-')}, score={r['score']}): {r['title']}")
        return "\n".join(lines) + "\n"

    if command == "node":
        n = data["node"]
        lines = [
            f"## {n['node_id']} — {n['label_zh']} ({n['tier']})",
            f"- **English**: {n['label_en']}",
            f"- **One-liner**: {n['one_liner']}",
            f"- **Core formula**: `{n['core_formula']}`",
            f"- **Applicability**: {n['applicability']}",
            f"- **Pitfall**: {n['pitfall']}",
            f"- **Doc**: `{n['doc_path']}`",
            f"- **Direct prerequisites**: {', '.join(p['node_id'] for p in data['direct_prerequisites']) or 'None'}",
            f"- **Enables**: {', '.join(e['node_id'] for e in data['enables']) or 'None'}",
            f"- **Related quizzes**: {', '.join(q['quiz_id'] for q in data['related_quizzes']) or 'None'}",
        ]
        return "\n".join(lines) + "\n"

    if command == "prereqs":
        lines = [
            f"## Prerequisite DAG for `{data['target']}`",
            f"- Direct prerequisites: {', '.join(data['direct_prerequisite_ids']) or 'None'}",
            f"- Transitive prerequisite count: {data['transitive_prerequisite_count']}",
            "",
            "### Topological Study Order",
        ]
        for idx, item in enumerate(data["study_order"], start=1):
            lines.append(f"{idx}. **{item['node_id']}** ({item['tier']}, {item['role']}): {item['label_zh']} — `{item['doc_path']}`")
        return "\n".join(lines) + "\n"

    if command in ("lesson", "unit"):
        lines = [
            f"## {data['unit_id']} — {data['title']} ({data['tier']}, {data['read_minutes']} min)",
            f"- Section: `{data['section']}` | Doc: `{data['doc_path']}` | Quizzes: {', '.join(data['quiz_ids'])}",
        ]
        if data.get("public_hook"):
            lines.extend(["", f"**Hook**: {data['public_hook']}"])
        if data.get("intuition"):
            lines.extend(["", f"**Intuition**: {data['intuition']}"])
        if data.get("core_equations"):
            lines.append("\n### Core Equations")
            for eq in data["core_equations"]:
                if isinstance(eq, dict):
                    lines.append(f"- **{eq.get('label', '')}**: `{eq.get('expr', '')}` — {eq.get('meaning', '')}")
                else:
                    lines.append(f"- `{eq}`")
        if data.get("derivation_steps"):
            lines.append("\n### Derivation Steps")
            for i, st in enumerate(data["derivation_steps"], start=1):
                lines.append(f"{i}. {st}")
        if data.get("pitfalls"):
            lines.append("\n### Common Pitfalls")
            for pf in data["pitfalls"]:
                if isinstance(pf, dict):
                    lines.append(f"- **Myth**: {pf.get('myth', '')} -> **Truth**: {pf.get('truth', '')}")
                else:
                    lines.append(f"- {pf}")
        lg = data.get("lesson_guide")
        if isinstance(lg, dict):
            lines.append("\n### Zero-Skip Lesson Guide")
            if lg.get("hsEntryStory"):
                lines.append(f"- **Entry Story**: {lg['hsEntryStory']}")
            if lg.get("symbolGlossary"):
                lines.append(f"- **Symbol Glossary**: {len(lg['symbolGlossary'])} symbols")
            if lg.get("figures"):
                lines.append(f"- **Verified Figures**: {', '.join(f['id'] for f in lg['figures'])}")
            poe = lg.get("poeLab")
            if isinstance(poe, dict):
                lines.append(
                    f"- **POE Lab**: {poe.get('title', '')} "
                    f"(answers_revealed={poe.get('answers_revealed', False)})"
                )
        return "\n".join(lines) + "\n"

    if command == "chapter":
        sec_info = f" (section: {data['matched_section']['title']})" if data.get("matched_section") else ""
        lines = [
            f"## Chapter `{data['chapter_id']}`: {data['title']}{sec_info}",
            f"- Path: `{data['path']}` | Chars: {data['offset']}..{data['offset'] + data['returned_chars']} / {data['total_chars']} | Truncated: {data['truncated']}",
        ]
        if data.get("policy_notice"):
            lines.append(f"> Policy: {data['policy_notice']}")
        lines.extend(["", data["content"]])
        return "\n".join(lines) + "\n"

    if command == "quiz":
        lines = [
            f"## Quiz `{data['quiz_id']}` ({data['module_id']}, {data['tier']})",
            "",
            data["question"],
            "",
        ]
        for opt in data["options"]:
            lines.append(f"- **{opt['letter']}**. {opt['text']}")
        lines.append("")
        if data.get("policy_notice"):
            lines.append(f"> Policy: {data['policy_notice']}")
        if data.get("answer_revealed"):
            lines.append(f"**Answer**: {data['answer_letter']}")
            lines.append(f"**Explanation**: {data['explanation']}")
        else:
            lines.append(f"_Answer withheld (anti-spoiler). Available hint tiers: {data['available_hint_tiers']}_")
        return "\n".join(lines) + "\n"

    if command == "hint":
        lines = [
            f"## Socratic Hint — `{data['quiz_id']}` (Tier {data['tier']}/{data['max_tier']}: {data['hint_label']})",
            "",
            data["hint"],
        ]
        if data.get("distractor_feedback"):
            df = data["distractor_feedback"]
            lines.extend(
                [
                    "",
                    f"- **Misconception ({df['chosen_letter']})**: {df['misconception']}",
                    f"- **Socratic probe**: {df['socratic_probe']}",
                    f"- **Review node**: `{df['review_node']}`",
                ]
            )
        elif data.get("hint_choice_note"):
            lines.extend(["", f"> Note: {data['hint_choice_note']}"])
        return "\n".join(lines) + "\n"

    if command == "check":
        verdict = "CORRECT" if data["correct"] else "INCORRECT"
        lines = [f"## Attempt Check — `{data['quiz_id']}` (Choice {data['chosen_letter']} -> {verdict})"]
        if data["correct"]:
            lines.append(f"- **Explanation**: {data['explanation']}")
            if data.get("post_mastery_probe"):
                lines.append(f"- **Transfer probe**: {data['post_mastery_probe']}")
        else:
            lines.append(f"- **Misconception**: {data['misconception']}")
            lines.append(f"- **Socratic probe**: {data['socratic_probe']}")
            lines.append(f"- **Recommended hint tier**: Tier {data['recommended_hint_tier']}")
            lines.append(
                "- **Remediation nodes**: "
                + ", ".join(r["node_id"] for r in data.get("remediation_nodes", []))
            )
            if data.get("answer_revealed"):
                lines.append(f"- **Answer (revealed after >=3 attempts)**: {data['answer_letter']}")
                lines.append(f"- **Explanation**: {data['explanation']}")
        return "\n".join(lines) + "\n"

    if command == "backbone":
        s = data["summary"]
        lines = [
            f"## Curriculum Backbone ({s['total_pillars']} Pillars | {s['backbone_units']} Backbone | {s['branch_units']} Branches | {s['bridge_units']} JIT Bridges)",
            f"- Graph: {s['total_atoms']} atoms, {s['total_edges']} edges ({s['transitive_shortcut_edges']} transitive shortcuts collapsible)",
            "",
        ]
        for p in data["pillars"]:
            lines.append(f"### {p['pillar_id']} — {p['title_zh']} ({p['title_en']})")
            lines.append(f"- **Big Idea**: {p['big_idea']}")
            lines.append("- **Backbone**: " + ", ".join(f"{u['unit_id']} ({u['title']})" for u in p["backbone_units"]))
            if p.get("branch_units"):
                lines.append("- **Optional Branches**: " + ", ".join(f"{u['unit_id']} ({u['title']})" for u in p["branch_units"]))
            if p.get("primary_bridges"):
                lines.append("- **JIT Bridges**: " + ", ".join(f"{b['bridge_id']} ({b['title']})" for b in p["primary_bridges"]))
            lines.append("")
        return "\n".join(lines).rstrip() + "\n"

    if command == "route":
        clp = data["cognitive_load_profile"]
        lines = [
            f"## Personalized Route (`mode={data['mode']}`, `background={data['background']}`, budget={data['time_budget_minutes']}m)",
            f"- Goal: `{data['goal'] or 'Backbone'}` | Starting depth: `{data['starting_depth_layer']}` | Strict Predict-First: `{data['recommended_strict_predict_mode']}`",
            f"- Session estimate: {data['session_estimated_minutes']} min / total {data['total_estimated_minutes']} min | Upfront bridges: {clp['upfront_bridge_count']} | JIT bridges on demand: {clp['jit_bridge_count']}",
            "",
            "### Current Session",
        ]
        for idx, st in enumerate(data["current_session"], start=1):
            lines.append(f"{idx}. **{st['unit_id']}** [{st['step_role']}, {st['depth_layer']}, {st['estimated_minutes']}m]: {st['title']} — {st['why_now']}")
        if data.get("jit_bridges_on_demand"):
            lines.append("\n### Optional JIT Bridges On Demand")
            for jb in data["jit_bridges_on_demand"]:
                lines.append(f"- **{jb['bridge_id']}** ({jb['estimated_minutes']}m, before {jb['triggered_by_unit']}): {jb['title']} — {jb['self_check_prompt']}")
        return "\n".join(lines) + "\n"

    if command == "sparks":
        lines = [f"## Curiosity Sparks ({data['count']} items — strictly spoiler-free)"]
        for sp in data["sparks"]:
            lines.append(f"- **{sp['spark_id']}** (`{sp['unit_id']}`, {sp['pillar_id']}, {sp['spark_minutes']}m) [{sp['badge']}]: {sp['title']}")
            lines.append(f"  - Paradox: {sp['paradox']}")
            lines.append(f"  - Thinking Method: {sp['thinking_method']}")
        return "\n".join(lines) + "\n"

    if command == "scaffold":
        sc = data["scaffold"]
        ap = data["affective_policy"]
        lines = [
            f"## Adaptive Scaffold (`{sc['level'].upper()}`: {sc['level_name_zh']}) — Unit `{data['unit_id']}`"
            + (f" / Quiz `{data['quiz_id']}`" if data.get("quiz_id") else ""),
            f"- Learner state: `{data['learner_state']}` (tone: `{ap['tone']}`) | Answer revealed: `{data['answer_revealed']}`",
            f"- Encouragement: {ap['encouragement_zh']}",
            "",
            sc["prompt_zh"],
        ]
        if sc.get("worked_analog"):
            wa = sc["worked_analog"]
            lines.extend(["", f"### Parallel Worked Analog (Not Target Quiz Answer): {wa['title']}", wa["problem"]])
        if data.get("jit_bridge_escape_hatch"):
            lines.append("\n### Zero-Shame JIT Bridge Escape Hatch")
            for jb in data["jit_bridge_escape_hatch"]:
                lines.append(f"- **{jb['bridge_id']}** ({jb['estimated_minutes']}m): {jb['title']} — {jb['trigger_symptom']}")
        return "\n".join(lines) + "\n"

    return json.dumps(data, ensure_ascii=False, indent=2) + "\n"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="atlas_cli.py",
        description="Math-Physics Atlas Agent & Learner CLI (zero external dependencies, anti-spoiler by default).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=SCRIPT_DIR.parent,
        help="Repository root directory (default: parent of scripts/).",
    )
    parser.add_argument(
        "--format",
        choices=("json", "md"),
        default="json",
        help="Output format: json (default for agents) or md (Markdown).",
    )
    parser.add_argument(
        "--compact",
        action="store_true",
        help="Emit single-line compact JSON when --format json.",
    )

    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("catalog", help="Show full curriculum catalog (spoiler-free).")

    p_backbone = sub.add_parser("backbone", help="Show the 4-pillar knowledge backbone, branches, and JIT bridges.")
    p_backbone.add_argument("--pillar", dest="pillar_id", help="Optional pillar filter (PL1..PL4).")
    p_backbone.add_argument("--no-branches", action="store_true", help="Exclude elective branch units.")
    p_backbone.add_argument("--no-bridges", action="store_true", help="Exclude JIT bridge summaries.")
    p_backbone.add_argument("--include-atoms", action="store_true", help="Include fine-grained concept atoms per unit.")

    p_route = sub.add_parser("route", help="Generate a cognitive-load-aware personalized MSMS route with JIT bridges.")
    p_route.add_argument("--goal", dest="goal", help="Optional target unit or node ID (e.g. M04, M06, M10-04).")
    p_route.add_argument(
        "--background",
        default="high_school",
        choices=("high_school", "undergrad_stem", "grad_researcher", "curious_public"),
        help="Learner background profile (default: high_school).",
    )
    p_route.add_argument("--budget", type=int, default=90, help="Time budget in minutes (15..600, default 90).")
    p_route.add_argument("--mastered", help="Comma-separated mastered node/unit IDs to skip.")
    p_route.add_argument(
        "--mode",
        default="2h_sprint",
        choices=("15m_spark", "2h_sprint", "full_mastery"),
        help="Route mode: 15m_spark, 2h_sprint (default), or full_mastery.",
    )
    p_route.add_argument("--pillar", dest="pillar_id", help="Optional pillar focus (PL1..PL4).")
    p_route.add_argument("--include-branches", action="store_true", help="Include elective advanced branches.")

    p_sparks = sub.add_parser("sparks", help="List spoiler-free curiosity spark cards and scientific thinking methods.")
    p_sparks.add_argument("--unit", dest="unit_id", help="Optional unit filter (PR01..PR04, M01..M12).")
    p_sparks.add_argument("--pillar", dest="pillar_id", help="Optional pillar filter (PL1..PL4).")
    p_sparks.add_argument("--featured", action="store_true", help="Return only home-featured sparks.")
    p_sparks.add_argument("--limit", type=int, default=16, help="Max sparks returned (1..50, default 16).")

    p_scaffold = sub.add_parser("scaffold", help="Get UCO 5-level adaptive scaffolding (l0..l4) + affective support.")
    p_scaffold.add_argument("--unit", dest="unit_id", help="Target unit ID (PR01..PR04, M01..M12, B01..B06).")
    p_scaffold.add_argument("--quiz", dest="quiz_id", help="Optional quiz ID (Q01..Q44).")
    p_scaffold.add_argument(
        "--level",
        default="l1",
        choices=("l0", "l1", "l2", "l3", "l4"),
        help="UCO scaffolding level: l0 (metacognitive) .. l4 (worked analog, spoiler-free).",
    )
    p_scaffold.add_argument(
        "--state",
        dest="learner_state",
        default="neutral",
        choices=("curious", "neutral", "stuck", "frustrated", "confident"),
        help="Learner affective state (default: neutral).",
    )
    p_scaffold.add_argument("--choice", dest="learner_choice", help="Optional learner choice (A/B/C/D) for misconception probing.")
    p_scaffold.add_argument("--attempt", type=int, default=1, help="Attempt count (>=1, default 1).")

    sub.add_parser("bridges", help="List all 6 high-school bridge micro-courses (B01..B06, spoiler-free).")

    p_bridge = sub.add_parser("bridge", help="Inspect one high-school bridge micro-course (B01..B06).")
    p_bridge.add_argument("bridge_id", help="Bridge micro-course ID (B01..B06).")
    p_bridge.add_argument(
        "--include-answers",
        action="store_true",
        help="Reveal selfCheckQuiz answerIndex and explanation (withheld by default).",
    )

    p_media = sub.add_parser("media", help="List verified visual assets, optionally filtered by unit ID.")
    p_media.add_argument(
        "--unit",
        dest="unit_id",
        help="Optional unit ID filter (B01..B06, PR01..PR04, or M01..M12).",
    )

    p_search = sub.add_parser(
        "search",
        help="Bilingual search across nodes, modules, primers, bridges, quizzes, chapters, refs, and media.",
    )
    p_search.add_argument("query", help="Search query (Chinese or English).")
    p_search.add_argument(
        "--types",
        help="Comma-separated filter: node,module,primer,bridge,quiz,chapter,reference,media.",
    )
    p_search.add_argument("--domain", help="Domain filter: math, physics, measurement, primer, bridge.")
    p_search.add_argument("--tier", help="Difficulty tier filter: L0, L1, L2, L3.")
    p_search.add_argument("--limit", type=int, default=10, help="Max results (1..50, default 10).")

    p_node = sub.add_parser("node", help="Inspect one knowledge graph concept node and its neighbors.")
    p_node.add_argument("node_id", help="Node ID (e.g. M01-01, M10-04, PR01, B01-01).")

    p_prereqs = sub.add_parser("prereqs", help="Compute transitive prerequisite DAG and topological study order.")
    p_prereqs.add_argument("target_id", help="Target node ID (M10-04) or unit ID (M10, PR01, B01).")
    p_prereqs.add_argument("--mastered", help="Comma-separated mastered node/unit IDs to skip.")
    p_prereqs.add_argument("--no-primers", action="store_true", help="Exclude L0 primer_for and bridge_for edges.")

    p_lesson = sub.add_parser("lesson", aliases=["unit"], help="Retrieve layered concept lesson for a module, primer, or bridge.")
    p_lesson.add_argument("unit_id", help="Module (M01..M12), primer (PR01..PR04), or bridge (B01..B06) ID.")
    p_lesson.add_argument(
        "--section",
        default="summary",
        choices=("summary", "intuition", "derivations", "examples", "pitfalls", "connections", "all"),
        help="Lesson slice to retrieve (default: summary).",
    )
    p_lesson.add_argument(
        "--include-poe-answers",
        action="store_true",
        help="Reveal POE lab predict/check answers inside lesson_guide (withheld by default).",
    )
    p_lesson.add_argument(
        "--strict-predict-first",
        action="store_true",
        help="Strict Predict-First mode: withhold post-lab equations, derivations, counterexamples, pitfalls, and examples until Step 1 Predict (ignored if --include-poe-answers is set).",
    )

    p_chap = sub.add_parser("chapter", help="Retrieve textbook chapter outline and bounded Markdown slice.")
    p_chap.add_argument("chapter_ref", help="Chapter ID (00, PR01..PR04, B01..B06, 01..09), module ID (M10), or path.")
    p_chap.add_argument("--section", dest="section_query", help="Section heading keyword to extract.")
    p_chap.add_argument("--max-chars", type=int, default=4000, help="Max characters returned (200..30000).")
    p_chap.add_argument("--offset", type=int, default=0, help="Character offset for pagination.")
    p_chap.add_argument(
        "--include-solutions",
        action="store_true",
        help="Request Chapter 08 solution appendix (requires --learner-attempted).",
    )
    p_chap.add_argument(
        "--learner-attempted",
        action="store_true",
        help="Confirm the learner has genuinely attempted exercises before unlocking Chapter 08 solutions.",
    )

    p_path = sub.add_parser("path", help="List all 6 learning paths or inspect one path (P0..P5).")
    p_path.add_argument("path_id", nargs="?", help="Optional path ID: P0, P1, P2, P3, P4, or P5.")

    p_plan = sub.add_parser("plan", help="Build a prerequisite-respecting, time-budgeted study plan.")
    p_plan.add_argument("target_id", help="Target node ID or module ID.")
    p_plan.add_argument("--mastered", help="Comma-separated mastered node/unit IDs.")
    p_plan.add_argument("--max-minutes", type=int, default=90, help="Session budget in minutes (15..600).")
    p_plan.add_argument("--no-primers", action="store_true", help="Exclude L0 primer_for and bridge_for edges.")

    p_quizzes = sub.add_parser("quizzes", help="List quiz items (spoiler-free metadata only).")
    p_quizzes.add_argument("--module", dest="module_id", help="Filter by module/primer ID.")
    p_quizzes.add_argument("--tier", help="Filter by tier L0..L3.")
    p_quizzes.add_argument("--node", dest="node_id", help="Filter by linked concept node_id.")

    p_quiz = sub.add_parser("quiz", help="Fetch one quiz item (answer withheld by default).")
    p_quiz.add_argument("quiz_id", help="Quiz ID (Q01..Q44).")
    p_quiz.add_argument("--reveal", action="store_true", help="Request answer reveal (requires --learner-attempted).")
    p_quiz.add_argument(
        "--learner-attempted",
        action="store_true",
        help="Confirm the learner has genuinely attempted the problem before revealing the solution.",
    )

    p_hint = sub.add_parser("hint", help="Fetch progressive Socratic hint (Tier 1..3) without spoiling answer.")
    p_hint.add_argument("quiz_id", help="Quiz ID (Q01..Q44).")
    p_hint.add_argument("--tier", type=int, default=1, choices=(1, 2, 3), help="Hint tier: 1, 2, or 3.")
    p_hint.add_argument("--choice", dest="learner_choice", help="Optional learner choice (A/B/C/D) for misconception feedback.")

    p_check = sub.add_parser("check", help="Evaluate learner's quiz choice with misconception diagnosis & remediation.")
    p_check.add_argument("quiz_id", help="Quiz ID (Q01..Q44).")
    p_check.add_argument("--choice", required=True, help="Learner's selected option: A, B, C, or D (or 0..3).")
    p_check.add_argument("--attempt", type=int, default=1, help="Attempt count (>=1, default 1).")
    p_check.add_argument(
        "--reveal-on-wrong",
        action="store_true",
        help="Reveal solution if wrong AND attempt >= 3.",
    )

    p_refs = sub.add_parser("refs", help="Query verified open-access references R01..R20.")
    p_refs.add_argument("--module", dest="module_id", help="Filter references covering a module/primer ID.")
    p_refs.add_argument("--ref", dest="ref_id", help="Inspect one reference ID (R01..R20).")

    # Also accept global flags after subcommands (ergonomic for agents & humans)
    seen_parsers = set()
    for sp in sub.choices.values():
        if id(sp) in seen_parsers:
            continue
        seen_parsers.add(id(sp))
        sp.add_argument(
            "--repo-root",
            type=Path,
            default=argparse.SUPPRESS,
            help="Repository root directory (default: parent of scripts/).",
        )
        sp.add_argument(
            "--format",
            choices=("json", "md"),
            default=argparse.SUPPRESS,
            help="Output format: json (default) or md (Markdown).",
        )
        sp.add_argument(
            "--compact",
            action="store_true",
            default=argparse.SUPPRESS,
            help="Emit single-line compact JSON when --format json.",
        )

    return parser


def dispatch(engine: AtlasEngine, args: argparse.Namespace) -> Dict[str, Any]:
    cmd = args.command
    if cmd == "catalog":
        return engine.get_catalog()
    if cmd == "backbone":
        return engine.get_curriculum_backbone(
            pillar_id=args.pillar_id,
            include_branches=not args.no_branches,
            include_bridges=not args.no_bridges,
            include_atoms=args.include_atoms,
        )
    if cmd == "route":
        return engine.personalize_route(
            goal_unit_or_node=args.goal,
            background=args.background,
            time_budget_minutes=args.budget,
            mastered=_split_csv_arg(args.mastered),
            mode=args.mode,
            pillar_id=args.pillar_id,
            include_branches=args.include_branches,
        )
    if cmd == "sparks":
        return engine.get_curiosity_sparks(
            unit_id=args.unit_id,
            pillar_id=args.pillar_id,
            featured_only=args.featured,
            limit=args.limit,
        )
    if cmd == "scaffold":
        return engine.adaptive_scaffold(
            unit_id=args.unit_id,
            quiz_id=args.quiz_id,
            level=args.level,
            learner_state=args.learner_state,
            learner_choice=args.learner_choice,
            attempt_count=args.attempt,
        )
    if cmd == "bridges":
        return engine.list_bridges()
    if cmd == "bridge":
        return engine.get_bridge(
            bridge_id=args.bridge_id,
            include_answers=args.include_answers,
        )
    if cmd == "media":
        return engine.list_media(unit_id=args.unit_id)
    if cmd == "search":
        return engine.search(
            query=args.query,
            types=_split_csv_arg(args.types),
            domain=args.domain,
            tier=args.tier,
            limit=args.limit,
        )
    if cmd == "node":
        return engine.get_node(args.node_id)
    if cmd == "prereqs":
        return engine.get_prerequisites(
            target_id=args.target_id,
            mastered=_split_csv_arg(args.mastered),
            include_primers=not args.no_primers,
        )
    if cmd in ("lesson", "unit"):
        return engine.get_lesson(
            unit_id=args.unit_id,
            section=args.section,
            include_poe_answers=args.include_poe_answers,
            strict_predict_first=args.strict_predict_first,
        )
    if cmd == "chapter":
        return engine.get_chapter(
            chapter_ref=args.chapter_ref,
            section_query=args.section_query,
            max_chars=args.max_chars,
            offset=args.offset,
            include_solutions=args.include_solutions,
            learner_attempted=args.learner_attempted,
        )
    if cmd == "path":
        return engine.list_learning_paths(path_id=args.path_id)
    if cmd == "plan":
        return engine.build_study_plan(
            target_id=args.target_id,
            mastered=_split_csv_arg(args.mastered),
            max_minutes=args.max_minutes,
            include_primers=not args.no_primers,
        )
    if cmd == "quizzes":
        return engine.list_quizzes(module_id=args.module_id, tier=args.tier, node_id=args.node_id)
    if cmd == "quiz":
        return engine.get_quiz(
            quiz_id=args.quiz_id,
            reveal_answer=args.reveal,
            learner_attempted=args.learner_attempted,
        )
    if cmd == "hint":
        return engine.get_hint(
            quiz_id=args.quiz_id,
            tier=args.tier,
            learner_choice=args.learner_choice,
        )
    if cmd == "check":
        return engine.evaluate_attempt(
            quiz_id=args.quiz_id,
            choice=args.choice,
            attempt_count=args.attempt,
            reveal_on_wrong=args.reveal_on_wrong,
        )
    if cmd == "refs":
        return engine.get_references(module_id=args.module_id, ref_id=args.ref_id)
    raise AtlasError("UNKNOWN_COMMAND", f"Unsupported command: {cmd}")


def main(argv: Optional[List[str]] = None) -> int:
    # CLI JSON and Markdown are UTF-8 even when Windows redirects stdout.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        engine = AtlasEngine(repo_root=args.repo_root)
        result = dispatch(engine, args)
        exit_code = 0
    except AtlasError as exc:
        result = exc.to_dict()
        exit_code = 2
    except Exception as exc:  # pragma: no cover
        result = {"error": {"code": "INTERNAL_ERROR", "message": str(exc)}}
        exit_code = 1

    if args.format == "md":
        sys.stdout.write(_render_markdown(args.command, result))
    else:
        if args.compact:
            sys.stdout.write(json.dumps(result, ensure_ascii=False, separators=(",", ":")) + "\n")
        else:
            sys.stdout.write(json.dumps(result, ensure_ascii=False, indent=2) + "\n")
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
