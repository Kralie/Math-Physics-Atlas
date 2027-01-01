#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Zero-dependency Model Context Protocol (MCP) JSON-RPC 2.0 stdio server
for Math-Physics Atlas (Python 3.9+ standard library only).

Exposes read-only curriculum tools, resources, and Socratic tutoring prompts
backed directly by scripts/atlas_core.py. Supports both standard MCP
newline-delimited JSON-RPC stdio framing and Content-Length header framing.

Usage:
  python3 scripts/atlas_mcp.py
  python3 scripts/atlas_mcp.py --repo-root /path/to/math-physics-atlas
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any, BinaryIO, Dict, List, Optional, Tuple

sys.dont_write_bytecode = True

SCRIPT_DIR = Path(__file__).resolve().parent
if str(SCRIPT_DIR) not in sys.path:
    sys.path.insert(0, str(SCRIPT_DIR))

from atlas_core import AtlasEngine, AtlasError  # noqa: E402

SUPPORTED_PROTOCOL_VERSIONS = ("2025-03-26", "2024-11-05")
DEFAULT_PROTOCOL_VERSION = "2025-03-26"

READ_ONLY_ANNOTATIONS = {
    "readOnlyHint": True,
    "destructiveHint": False,
    "idempotentHint": True,
    "openWorldHint": False,
}


def build_tool_definitions(engine: Optional[AtlasEngine] = None) -> List[Dict[str, Any]]:
    domain_enum = list(engine.valid_domains) if (engine and engine.valid_domains) else ["math", "physics", "measurement", "primer", "bridge"]
    tier_enum = list(engine.tier_order.keys()) if (engine and engine.tier_order) else ["L0", "L1", "L2", "L3"]
    pillar_enum = [p["pillarId"] for p in engine.pillars] if (engine and engine.pillars) else ["PL1", "PL2", "PL3", "PL4"]
    path_enum = sorted(engine.paths_by_id.keys()) if (engine and engine.paths_by_id) else ["P0", "P1", "P2", "P3", "P4", "P5"]
    return [
        {
            "name": "get_catalog",
            "description": (
                "Return the complete spoiler-free Math-Physics Atlas v3 curriculum catalog: "
                "6 high-school bridge micro-courses (B01..B06), 4 L0 primers, 12 core modules, "
                "16 zero-skip lesson guides with POE interactive labs, 54 concept nodes, 149 DAG edges, "
                "6 learning paths (P0..P5), 20 textbook chapters, 51 verified visual assets, and 44 quiz counts "
                "(answers strictly omitted)."
            ),
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "atlas_list_bridges",
            "description": (
                "List all 6 high-school bridge micro-courses (B01..B06) with high-school starting points, "
                "unlocked modules, reading times, figure IDs, and self-check counts (strictly spoiler-free; "
                "quiz answers and explanations omitted)."
            ),
            "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "atlas_get_bridge",
            "description": (
                "Fetch a full high-school bridge micro-course (B01..B06) including symbolGlossary, "
                "coreConcepts, zeroSkipDerivations, workedExamples, pitfalls, resolved verified figures "
                "with captions & attribution, and selfCheckQuiz (anti-spoiler default: answerIndex and "
                "explanation are stripped unless include_answers=true)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "bridge_id": {
                        "type": "string",
                        "minLength": 1,
                        "description": "High-school bridge micro-course ID (B01..B06).",
                    },
                    "include_answers": {
                        "type": "boolean",
                        "default": False,
                        "description": "Reveal selfCheckQuiz answerIndex and explanation (default false, anti-spoiler).",
                    },
                },
                "required": ["bridge_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "atlas_list_media",
            "description": (
                "List verified visual assets (original SVGs and Wikimedia Commons figures) with captions, "
                "observation points, licenses, authors, and source URLs, optionally filtered by unit_id "
                "(B01..B06, PR01..PR04, or M01..M12)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "unit_id": {
                        "type": "string",
                        "minLength": 1,
                        "description": "Optional unit ID filter (B01..B06, PR01..PR04, or M01..M12).",
                    },
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "search_atlas",
            "description": (
                "Search the Math-Physics Atlas in Chinese or English across concept nodes, modules, "
                "primers, high-school bridge micro-courses (B01..B06), symbol glossaries, entry stories, "
                "spoiler-free quiz stems, textbook chapters, verified open references, and visual media captions."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "query": {"type": "string", "minLength": 1, "description": "Search keyword or concept phrase."},
                    "types": {
                        "type": "array",
                        "items": {
                            "type": "string",
                            "enum": ["node", "module", "primer", "bridge", "quiz", "chapter", "reference", "media"],
                        },
                        "description": "Optional subset of entity types to search.",
                    },
                    "domain": {
                        "type": "string",
                        "enum": domain_enum,
                        "description": "Optional domain filter.",
                    },
                    "tier": {
                        "type": "string",
                        "enum": tier_enum,
                        "description": "Optional difficulty tier filter.",
                    },
                    "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 10},
                },
                "required": ["query"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_concept_node",
            "description": (
                "Inspect a single concept node (e.g. M01-03, M10-04, PR01, B01-01) including its one-liner, "
                "core formula, applicability, pitfall, direct prerequisites, downstream dependents, and related quiz IDs."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "node_id": {"type": "string", "minLength": 1, "description": "Knowledge graph node ID (e.g. M10-04, PR01, B01-01)."},
                },
                "required": ["node_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_prerequisites",
            "description": (
                "Compute the transitive prerequisite DAG closure (including primer_for and bridge_for edges when "
                "include_primers=true) and deterministic topological study order for a target concept node or module, "
                "optionally skipping already-mastered nodes."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "target_id": {"type": "string", "minLength": 1, "description": "Target node ID (M10-04) or unit ID (M10)."},
                    "mastered": {
                        "type": "array",
                        "items": {"type": "string", "minLength": 1},
                        "description": "Optional list of already-mastered node or unit IDs to skip.",
                    },
                    "include_primers": {"type": "boolean", "default": True},
                },
                "required": ["target_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_concept_lesson",
            "description": (
                "Retrieve a layered module (M01..M12), primer (PR01..PR04), or bridge (B01..B06) lesson slice: "
                "summary, intuition, derivations, examples, pitfalls, connections, or all. For primers and modules, "
                "summary/all attaches the zero-skip lesson_guide (symbolGlossary, ladderSteps, zeroSkipDerivations, "
                "conditionsAndCounterexamples, resolved figures, and spoiler-free poeLab unless include_poe_answers=true)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "unit_id": {"type": "string", "minLength": 1, "description": "Module (M01..M12), primer (PR01..PR04), or bridge (B01..B06) ID."},
                    "section": {
                        "type": "string",
                        "enum": ["summary", "intuition", "derivations", "examples", "pitfalls", "connections", "all"],
                        "default": "summary",
                    },
                    "include_poe_answers": {
                        "type": "boolean",
                        "default": False,
                        "description": "Reveal POE lab predict/check answers inside lesson_guide (default false, anti-spoiler).",
                    },
                    "strict_predict_first": {
                        "type": "boolean",
                        "default": False,
                        "description": "Strict Predict-First mode: when true (and include_poe_answers is false), withhold post-lab core_equations, derivation_steps, zeroSkipDerivations, conditionsAndCounterexamples, workedExamples, pitfalls, applicability, and observePrompts so strict learners see zero pre-prediction answers while preserving pre-lab intuition, hand-calc bridge, glossary, figures, and Step 1 Predict.",
                    },
                },
                "required": ["unit_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_textbook_chapter",
            "description": (
                "Retrieve a textbook chapter's heading outline and a token-budget-bounded Markdown slice "
                "(by chapter ID 00/PR01..PR04/B01..B06/01..09, module ID M01..M12, or relative path). "
                "Anti-spoiler default: Chapter 08 full-solution appendix is redacted unless BOTH "
                "include_solutions=true AND learner_attempted=true."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "chapter_ref": {"type": "string", "minLength": 1, "description": "Chapter ID, module ID, bridge ID, or textbook path."},
                    "section_query": {"type": "string", "minLength": 1, "description": "Optional heading keyword to isolate one section."},
                    "max_chars": {"type": "integer", "minimum": 200, "maximum": 30000, "default": 4000},
                    "offset": {"type": "integer", "minimum": 0, "default": 0},
                    "include_solutions": {"type": "boolean", "default": False},
                    "learner_attempted": {"type": "boolean", "default": False},
                },
                "required": ["chapter_ref"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "list_learning_paths",
            "description": "List all 6 graded learning paths (P0..P5) or fetch step-by-step milestones for one path.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "path_id": {"type": "string", "enum": path_enum},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "build_study_plan",
            "description": (
                "Generate a prerequisite-respecting, time-budgeted self-study plan for a target concept or module "
                "with Socratic checkpoints and spoiler-free diagnostic quiz IDs."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "target_id": {"type": "string", "minLength": 1, "description": "Target node or unit ID."},
                    "mastered": {"type": "array", "items": {"type": "string", "minLength": 1}},
                    "max_minutes": {"type": "integer", "minimum": 15, "maximum": 600, "default": 90},
                    "include_primers": {"type": "boolean", "default": True},
                },
                "required": ["target_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "list_quizzes",
            "description": "List available diagnostic quiz metadata filtered by module, tier, or node (answers omitted).",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "module_id": {"type": "string", "minLength": 1},
                    "tier": {"type": "string", "enum": tier_enum},
                    "node_id": {"type": "string", "minLength": 1},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_quiz_item",
            "description": (
                "Fetch a diagnostic quiz stem and options A–D. Anti-spoiler default: withholds answer key and "
                "explanation unless BOTH reveal_answer=true AND learner_attempted=true."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "quiz_id": {"type": "string", "minLength": 1, "description": "Quiz ID (Q01..Q44)."},
                    "reveal_answer": {"type": "boolean", "default": False},
                    "learner_attempted": {"type": "boolean", "default": False},
                },
                "required": ["quiz_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_socratic_hint",
            "description": (
                "Fetch a progressive Socratic hint (Tier 1 conceptual -> Tier 2 governing equation -> "
                "Tier 3 algebraic setup self-check) for a quiz without revealing the answer. Optionally include "
                "learner_choice (A/B/C/D) for distractor-specific misconception probing."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "quiz_id": {"type": "string", "minLength": 1, "description": "Quiz ID (Q01..Q44)."},
                    "tier": {"type": "integer", "enum": [1, 2, 3], "default": 1},
                    "learner_choice": {"type": "string", "enum": ["A", "B", "C", "D"]},
                },
                "required": ["quiz_id"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "evaluate_learner_attempt",
            "description": (
                "Grade a learner's submitted choice (A/B/C/D) on a quiz. If correct, unlocks explanation, "
                "post-mastery transfer probe, and downstream DAG recommendations. If incorrect, returns "
                "misconception diagnosis, Socratic probe, prerequisite remediation nodes, and next hint tier "
                "while withholding the answer (unless reveal_on_wrong=true AND attempt_count>=3)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "quiz_id": {"type": "string", "minLength": 1, "description": "Quiz ID (Q01..Q44)."},
                    "choice": {"type": "string", "enum": ["A", "B", "C", "D"]},
                    "attempt_count": {"type": "integer", "minimum": 1, "default": 1},
                    "reveal_on_wrong": {"type": "boolean", "default": False},
                },
                "required": ["quiz_id", "choice"],
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_references",
            "description": "Retrieve verified open-access academic references (R01..R20), optionally filtered by module or ref_id.",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "module_id": {"type": "string", "minLength": 1},
                    "ref_id": {"type": "string", "minLength": 1},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_curriculum_backbone",
            "description": (
                "Return the 4-pillar knowledge backbone (PL1..PL4), elective advanced branches, "
                "just-in-time bridge rules, transitive shortcut edge count, and 3-level semantic zoom hierarchy."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "pillar_id": {"type": "string", "enum": pillar_enum},
                    "include_branches": {"type": "boolean", "default": True},
                    "include_bridges": {"type": "boolean", "default": True},
                    "include_atoms": {"type": "boolean", "default": False},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "personalize_route",
            "description": (
                "Build a cognitive-load-aware personalized route using atomic MSMS prerequisite closure "
                "and just-in-time bridge injection (15m_spark, 2h_sprint, or full_mastery) tailored to "
                "learner background and time budget without front-loading a wall of bridges."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "goal_unit_or_node": {"type": "string", "minLength": 1},
                    "background": {
                        "type": "string",
                        "enum": ["high_school", "undergrad_stem", "grad_researcher", "curious_public"],
                        "default": "high_school",
                    },
                    "time_budget_minutes": {"type": "integer", "minimum": 15, "maximum": 600, "default": 90},
                    "mastered": {"type": "array", "items": {"type": "string", "minLength": 1}},
                    "mode": {
                        "type": "string",
                        "enum": ["15m_spark", "2h_sprint", "full_mastery"],
                        "default": "2h_sprint",
                    },
                    "pillar_id": {"type": "string", "enum": pillar_enum},
                    "include_branches": {"type": "boolean", "default": False},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "get_curiosity_sparks",
            "description": (
                "Return strictly spoiler-free curiosity spark cards (paradox, stakes, everyday anchor, "
                "scientific thinking method, spoiler-safe blind-spot preview, and real-world engineering lenses)."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "unit_id": {"type": "string", "minLength": 1},
                    "pillar_id": {"type": "string", "enum": pillar_enum},
                    "featured_only": {"type": "boolean", "default": False},
                    "limit": {"type": "integer", "minimum": 1, "maximum": 50, "default": 16},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
        {
            "name": "adaptive_scaffold",
            "description": (
                "Provide UCO 5-level adaptive scaffolding (l0 metacognitive -> l4 parallel worked analog) "
                "paired with affective de-escalation and zero-shame JIT bridge escape hatches. Strictly "
                "anti-spoiler: never reveals target quiz answers even at l4."
            ),
            "inputSchema": {
                "type": "object",
                "properties": {
                    "unit_id": {"type": "string", "minLength": 1},
                    "quiz_id": {"type": "string", "minLength": 1},
                    "level": {"type": "string", "enum": ["l0", "l1", "l2", "l3", "l4"], "default": "l1"},
                    "learner_state": {
                        "type": "string",
                        "enum": ["curious", "neutral", "stuck", "frustrated", "confident"],
                        "default": "neutral",
                    },
                    "learner_choice": {"type": "string", "enum": ["A", "B", "C", "D"]},
                    "attempt_count": {"type": "integer", "minimum": 1, "default": 1},
                },
                "additionalProperties": False,
            },
            "annotations": READ_ONLY_ANNOTATIONS,
        },
    ]


def build_prompt_definitions() -> List[Dict[str, Any]]:
    return [
        {
            "name": "socratic_tutor_session",
            "description": "Run a structured Socratic tutoring session on a math/physics topic without spoiling answers.",
            "arguments": [
                {"name": "topic", "description": "Target topic, node ID (e.g. M10-04), or module ID (e.g. M10).", "required": True},
                {"name": "learner_level", "description": "Learner level (L0, L1, L2, or L3).", "required": False},
            ],
        },
        {
            "name": "diagnose_and_remediate",
            "description": "Diagnose a learner's wrong quiz attempt using misconception feedback and prerequisite backtracking.",
            "arguments": [
                {"name": "quiz_id", "description": "Quiz ID (Q01..Q44).", "required": True},
                {"name": "learner_choice", "description": "Learner's chosen option letter (A/B/C/D).", "required": True},
            ],
        },
        {
            "name": "study_plan_coach",
            "description": "Coach a learner through a prerequisite-respecting, time-budgeted self-study plan.",
            "arguments": [
                {"name": "target_id", "description": "Target concept node or module ID.", "required": True},
                {"name": "max_minutes", "description": "Session duration budget in minutes (e.g. 90).", "required": False},
            ],
        },
        {
            "name": "curiosity_spark_onboarding",
            "description": "Onboard a high-school or curious public learner via 3-minute curiosity sparks and a personalized low-load route.",
            "arguments": [
                {"name": "background", "description": "Learner background (high_school, undergrad_stem, grad_researcher, curious_public).", "required": False},
                {"name": "time_budget_minutes", "description": "Available minutes (15..600).", "required": False},
            ],
        },
        {
            "name": "adaptive_deescalation_coach",
            "description": "De-escalate frustration or math anxiety using UCO adaptive scaffolding and zero-shame JIT bridge drawers.",
            "arguments": [
                {"name": "unit_id", "description": "Unit ID where the learner feels stuck (e.g. M06).", "required": True},
                {"name": "learner_state", "description": "Learner state (stuck, frustrated, neutral, curious, confident).", "required": False},
            ],
        },
    ]


def build_resource_templates() -> List[Dict[str, Any]]:
    return [
        {
            "uriTemplate": "atlas://lessons/{unit_id}",
            "name": "Module, Primer, or Bridge Summary Lesson",
            "description": "Summary lesson card (with spoiler-free lesson_guide for M01..M12 / PR01..PR04, or bridge summary for B01..B06).",
            "mimeType": "application/json",
        },
        {
            "uriTemplate": "atlas://nodes/{node_id}",
            "name": "Concept Knowledge-Graph Node Card",
            "description": "Concept definition, core formula, applicability, pitfall, prerequisites, and linked quiz IDs (e.g. M10-04, PR01, B01-01).",
            "mimeType": "application/json",
        },
        {
            "uriTemplate": "atlas://chapters/{chapter_id}",
            "name": "Bounded Textbook Chapter Slice (Anti-Spoiler)",
            "description": "Heading outline and bounded Markdown slice for any textbook chapter (00, PR01..PR04, B01..B06, 01..09); Chapter 08 solution appendix redacted by default.",
            "mimeType": "application/json",
        },
    ]


MAX_FRAME_BYTES = 10 * 1024 * 1024  # 10 MiB safety cap


class _FramingParseError(ValueError):
    """Raised on malformed MCP transport headers, UTF-8 decoding errors, or invalid JSON."""

    def __init__(self, framing: str, message: str) -> None:
        super().__init__(message)
        self.framing = framing


def _validate_value(prop_name: str, val: Any, prop_schema: Dict[str, Any]) -> Optional[str]:
    expected_type = prop_schema.get("type")
    if expected_type == "boolean":
        if not isinstance(val, bool):
            return f"Parameter '{prop_name}' must be a boolean (got {type(val).__name__})."
    elif expected_type == "integer":
        if isinstance(val, bool) or not isinstance(val, int):
            return f"Parameter '{prop_name}' must be an integer (got {type(val).__name__})."
        if "minimum" in prop_schema and val < prop_schema["minimum"]:
            return f"Parameter '{prop_name}' must be >= {prop_schema['minimum']} (got {val})."
        if "maximum" in prop_schema and val > prop_schema["maximum"]:
            return f"Parameter '{prop_name}' must be <= {prop_schema['maximum']} (got {val})."
    elif expected_type == "string":
        if not isinstance(val, str):
            return f"Parameter '{prop_name}' must be a string (got {type(val).__name__})."
        if "minLength" in prop_schema and len(val) < prop_schema["minLength"]:
            return f"Parameter '{prop_name}' must have length >= {prop_schema['minLength']}."
    elif expected_type == "array":
        if not isinstance(val, list):
            return f"Parameter '{prop_name}' must be an array (got {type(val).__name__})."
        item_schema = prop_schema.get("items")
        if isinstance(item_schema, dict):
            for idx, item in enumerate(val):
                err = _validate_value(f"{prop_name}[{idx}]", item, item_schema)
                if err:
                    return err
    if "enum" in prop_schema and val not in prop_schema["enum"]:
        return f"Parameter '{prop_name}' must be one of {prop_schema['enum']} (got {val!r})."
    return None


def _validate_tool_args(schema: Dict[str, Any], args: Dict[str, Any]) -> Optional[str]:
    props = schema.get("properties", {})
    required = schema.get("required", [])
    for req in required:
        if req not in args or args[req] is None:
            return f"Missing required parameter: '{req}'."
    if schema.get("additionalProperties") is False:
        unknown = sorted(set(args.keys()) - set(props.keys()))
        if unknown:
            return f"Unexpected parameter(s): {unknown}."
    for key, val in args.items():
        if key not in props:
            continue
        if val is None:
            return f"Parameter '{key}' must not be null."
        err = _validate_value(key, val, props[key])
        if err:
            return err
    return None


class AtlasMCPServer:
    """Stateless JSON-RPC 2.0 MCP server backed by AtlasEngine."""

    def __init__(self, engine: AtlasEngine) -> None:
        self.engine = engine
        self.tools = build_tool_definitions(self.engine)
        self.prompts = build_prompt_definitions()
        self.resource_templates = build_resource_templates()
        self.tool_by_name = {t["name"]: t for t in self.tools}
        self.tool_names = set(self.tool_by_name.keys())

    def _list_resources(self) -> List[Dict[str, Any]]:
        n_bridges = len(self.engine.bridge_by_id)
        n_guides = len(self.engine.lesson_guides_by_id)
        n_nodes = len(self.engine.nodes)
        n_edges = len(self.engine.edges)
        n_paths = len(self.engine.paths_by_id)
        n_media = len(self.engine.media_items)
        n_quizzes = len(self.engine.quiz_by_id)
        n_pillars = len(self.engine.pillars)
        n_sparks = len(self.engine.curiosity_sparks)
        resources: List[Dict[str, Any]] = [
            {
                "uri": "atlas://catalog",
                "name": "Math-Physics Atlas Catalog (Spoiler-Free)",
                "description": (
                    f"Complete v{self.engine.version} curriculum metadata: {n_pillars} pillars, {n_bridges} bridges, "
                    f"{n_guides} lesson guides, {n_nodes} nodes, {n_edges} edges, {n_paths} learning paths, "
                    f"{n_media} verified visual assets, and {n_quizzes} spoiler-free quiz IDs."
                ),
                "mimeType": "application/json",
            },
            {
                "uri": "atlas://backbone",
                "name": f"Curriculum Backbone ({n_pillars} Pillars & Semantic Zoom)",
                "description": "4-pillar knowledge backbone, elective branches, JIT bridge triggers, and collapsible transitive shortcut metadata.",
                "mimeType": "application/json",
            },
            {
                "uri": "atlas://sparks",
                "name": f"Curiosity Sparks ({n_sparks} Spoiler-Free Hooks)",
                "description": "High-knowability curiosity paradoxes, everyday anchors, scientific thinking methods, and real-world lenses (strictly spoiler-free).",
                "mimeType": "application/json",
            },
            {
                "uri": "atlas://llms.txt",
                "name": "Math-Physics Atlas llms.txt Manifest",
                "description": "Concise agent entrypoint manifest and pedagogical integrity rules.",
                "mimeType": "text/plain",
            },
            {
                "uri": "atlas://paths",
                "name": "Graded Learning Paths (P0..P5)",
                "description": f"All {n_paths} prerequisite-consistent legacy learning paths with milestones.",
                "mimeType": "application/json",
            },
            {
                "uri": "atlas://bridges",
                "name": "High-School Bridge Micro-Courses (B01..B06)",
                "description": f"Spoiler-free summary of all {n_bridges} high-school JIT bridge micro-courses.",
                "mimeType": "application/json",
            },
            {
                "uri": "atlas://media",
                "name": f"Verified Visual Asset Manifest ({n_media} Figures)",
                "description": f"All {n_media} verified SVG and Wikimedia Commons visual assets with captions, observation points, and attribution.",
                "mimeType": "application/json",
            },
        ]
        for uid, u in sorted(self.engine.unit_by_id.items()):
            resources.append(
                {
                    "uri": f"atlas://lessons/{uid}",
                    "name": f"{uid}: {u['title']}",
                    "description": f"Summary lesson card ({u['tier']}, {u['readMinutes']} min).",
                    "mimeType": "application/json",
                }
            )
        return resources

    def _read_resource(self, uri: str) -> Dict[str, Any]:
        if uri == "atlas://catalog":
            payload = self.engine.build_agent_catalog_payload()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri == "atlas://backbone":
            payload = self.engine.get_curriculum_backbone()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri == "atlas://sparks":
            payload = self.engine.get_curiosity_sparks()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri == "atlas://llms.txt":
            return {"uri": uri, "mimeType": "text/plain", "text": self.engine.build_llms_txt()}
        if uri == "atlas://paths":
            payload = self.engine.list_learning_paths()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri == "atlas://bridges":
            payload = self.engine.list_bridges()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri.startswith("atlas://bridges/"):
            bid = uri[len("atlas://bridges/") :]
            payload = self.engine.get_bridge(bid, include_answers=False)
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri == "atlas://media":
            payload = self.engine.list_media()
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri.startswith("atlas://lessons/"):
            uid = uri[len("atlas://lessons/") :]
            payload = self.engine.get_lesson(uid, section="summary", include_poe_answers=False)
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri.startswith("atlas://nodes/"):
            nid = uri[len("atlas://nodes/") :]
            payload = self.engine.get_node(nid)
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        if uri.startswith("atlas://chapters/"):
            cid = uri[len("atlas://chapters/") :]
            # Always enforce anti-spoiler default when reading chapter resources
            payload = self.engine.get_chapter(cid, max_chars=8000, include_solutions=False, learner_attempted=False)
            return {"uri": uri, "mimeType": "application/json", "text": json.dumps(payload, ensure_ascii=False, indent=2)}
        raise AtlasError("RESOURCE_NOT_FOUND", f"Unknown MCP resource URI: {uri!r}.")

    def _get_prompt(self, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
        if name == "socratic_tutor_session":
            topic_raw = arguments.get("topic")
            if not isinstance(topic_raw, str) or not topic_raw.strip():
                raise AtlasError("INVALID_ARGUMENT", "Prompt 'socratic_tutor_session' requires non-empty string 'topic'.")
            topic = topic_raw.strip()
            level_raw = arguments.get("learner_level", "L1")
            if not isinstance(level_raw, str):
                raise AtlasError("INVALID_ARGUMENT", "'learner_level' must be a string (L0, L1, L2, or L3).")
            level = level_raw.strip().upper()
            if level not in ("L0", "L1", "L2", "L3"):
                raise AtlasError("INVALID_ARGUMENT", f"Invalid 'learner_level': {level!r} (expected L0..L3).")
            text = (
                f"You are a Socratic math & physics tutor grounded in Math-Physics Atlas (v{self.engine.version}).\n"
                f"Target topic: {topic} (learner level: {level}).\n"
                "Follow these strict rules:\n"
                "1. Call get_curiosity_sparks / get_curriculum_backbone / search_atlas first so you frame the topic inside one of the 4 pillars rather than dumping fine-grained lists. Route high-school gaps just-in-time via atlas_get_bridge (B01..B06).\n"
                "2. Explain intuition (get_concept_lesson section='summary', strict_predict_first=true for hsEntryStory & symbolGlossary) before zero-skip derivations; match learner tier.\n"
                "3. Coach the POE interactive lab (Predict -> Operate -> Observe -> Explain) without revealing predict/check answers early, and reference verified figures via atlas_list_media using their observation_points_zh.\n"
                "4. Administer a diagnostic quiz via get_quiz_item (anti-spoiler mode) and ask the learner for their choice & reasoning.\n"
                "5. NEVER reveal answers before the learner tries; on mistakes or frustration, call evaluate_learner_attempt and adaptive_scaffold (l0..l4) or get_socratic_hint (Tier 1 -> 2 -> 3).\n"
                "6. Do NOT complete graded assignments for the learner."
            )
            return {
                "description": f"Socratic tutoring session prompt for {topic}",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }
        if name == "diagnose_and_remediate":
            qid_raw = arguments.get("quiz_id")
            choice_raw = arguments.get("learner_choice")
            if not isinstance(qid_raw, str) or not isinstance(choice_raw, str):
                raise AtlasError("INVALID_ARGUMENT", "Prompt 'diagnose_and_remediate' requires string 'quiz_id' and 'learner_choice'.")
            qid = qid_raw.strip().upper()
            choice = choice_raw.strip().upper()
            if qid not in self.engine.quiz_by_id:
                raise AtlasError("QUIZ_NOT_FOUND", f"Unknown quiz_id: {qid_raw!r} (expected Q01..Q44).")
            if choice not in ("A", "B", "C", "D"):
                raise AtlasError("INVALID_CHOICE", f"Invalid learner_choice: {choice_raw!r} (expected A, B, C, or D).")
            text = (
                f"The learner selected option {choice} on quiz {qid}.\n"
                f"1. Call evaluate_learner_attempt(quiz_id='{qid}', choice='{choice}', attempt_count=1).\n"
                "2. If incorrect, DO NOT reveal the answer. Paraphrase the misconception empathetically, ask the returned "
                "socratic_probe question, and offer adaptive_scaffold (or JIT bridge B01..B06) or Tier 1 hint via get_socratic_hint.\n"
                "3. If correct, congratulate the learner, summarize the explanation, and ask the post_mastery_probe."
            )
            return {
                "description": f"Misconception diagnosis prompt for {qid} ({choice})",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }
        if name == "study_plan_coach":
            target_raw = arguments.get("target_id")
            if not isinstance(target_raw, str) or not target_raw.strip():
                raise AtlasError("INVALID_ARGUMENT", "Prompt 'study_plan_coach' requires non-empty string 'target_id'.")
            target = target_raw.strip()
            budget_raw = arguments.get("max_minutes", 90)
            if isinstance(budget_raw, bool) or not isinstance(budget_raw, (int, str)):
                raise AtlasError("INVALID_ARGUMENT", "'max_minutes' must be an integer between 15 and 600.")
            try:
                budget = int(budget_raw)
            except ValueError as exc:
                raise AtlasError("INVALID_ARGUMENT", "'max_minutes' must be an integer between 15 and 600.") from exc
            if budget < 15 or budget > 600:
                raise AtlasError("INVALID_ARGUMENT", "'max_minutes' must be between 15 and 600.")
            text = (
                f"Help the learner plan a low-cognitive-load, prerequisite-safe self-study session toward {target} (budget: {budget} min).\n"
                f"1. Ask their background and which concepts feel familiar, then call personalize_route(goal_unit_or_node='{target}', time_budget_minutes={budget}) (or build_study_plan for strict atom-level view).\n"
                "2. Present current_session steps concisely with time estimates and keep JIT bridges optional on demand; ask the learner to start at Step 1 and make their first prediction."
            )
            return {
                "description": f"Study plan coaching prompt for {target}",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }
        if name == "curiosity_spark_onboarding":
            bg = str(arguments.get("background", "high_school")).strip().lower()
            if bg not in ("high_school", "undergrad_stem", "grad_researcher", "curious_public"):
                raise AtlasError("INVALID_ARGUMENT", f"Invalid background: {bg!r}.")
            budget_raw = arguments.get("time_budget_minutes", 30)
            try:
                budget = int(budget_raw)
            except (TypeError, ValueError) as exc:
                raise AtlasError("INVALID_ARGUMENT", "'time_budget_minutes' must be an integer 15..600.") from exc
            if budget < 15 or budget > 600:
                raise AtlasError("INVALID_ARGUMENT", "'time_budget_minutes' must be between 15 and 600.")
            text = (
                f"Onboard a {bg} learner with {budget} minutes available using Curiosity-First low-load pedagogy.\n"
                "1. Call get_curiosity_sparks(featured_only=true) and present 3 counter-intuitive everyday paradoxes (without any dense equations or spoilers).\n"
                f"2. Ask which paradox sparks their curiosity most, then call personalize_route(goal_unit_or_node=<chosen>, background='{bg}', time_budget_minutes={budget}, mode='15m_spark' or '2h_sprint').\n"
                "3. Keep high-school bridges as zero-shame just-in-time options rather than mandatory homework upfront."
            )
            return {
                "description": f"Curiosity-spark onboarding prompt ({bg}, {budget}m)",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }
        if name == "adaptive_deescalation_coach":
            uid_raw = arguments.get("unit_id")
            if not isinstance(uid_raw, str) or not uid_raw.strip():
                raise AtlasError("INVALID_ARGUMENT", "Prompt 'adaptive_deescalation_coach' requires non-empty string 'unit_id'.")
            uid = uid_raw.strip().upper()
            if uid not in self.engine.unit_by_id:
                raise AtlasError("UNIT_NOT_FOUND", f"Unknown unit_id: {uid_raw!r}.")
            state = str(arguments.get("learner_state", "frustrated")).strip().lower()
            if state not in ("curious", "neutral", "stuck", "frustrated", "confident"):
                raise AtlasError("INVALID_ARGUMENT", f"Invalid learner_state: {state!r}.")
            text = (
                f"The learner feels '{state}' while studying unit {uid}.\n"
                f"1. Call adaptive_scaffold(unit_id='{uid}', level='l2', learner_state='{state}') immediately.\n"
                "2. Validate that feeling stuck is normal during conceptual restructuring—never lecture or dump a wall of derivations.\n"
                "3. Offer ONE concrete choice: either inspect the unit's 10-minute zero-shame JIT bridge (from jit_bridge_escape_hatch) or try a single low-stakes intuitive check."
            )
            return {
                "description": f"Adaptive anti-aversion coaching prompt for {uid} ({state})",
                "messages": [{"role": "user", "content": {"type": "text", "text": text}}],
            }
        raise AtlasError("PROMPT_NOT_FOUND", f"Unknown MCP prompt: {name!r}.")

    def _call_tool(self, name: str, args: Dict[str, Any]) -> Dict[str, Any]:
        if name == "get_catalog":
            return self.engine.get_catalog()
        if name == "get_curriculum_backbone":
            return self.engine.get_curriculum_backbone(
                pillar_id=args.get("pillar_id"),
                include_branches=args.get("include_branches", True),
                include_bridges=args.get("include_bridges", True),
                include_atoms=args.get("include_atoms", False),
            )
        if name == "personalize_route":
            return self.engine.personalize_route(
                goal_unit_or_node=args.get("goal_unit_or_node"),
                background=args.get("background", "high_school"),
                time_budget_minutes=args.get("time_budget_minutes", 90),
                mastered=args.get("mastered"),
                mode=args.get("mode", "2h_sprint"),
                pillar_id=args.get("pillar_id"),
                include_branches=args.get("include_branches", False),
            )
        if name == "get_curiosity_sparks":
            return self.engine.get_curiosity_sparks(
                unit_id=args.get("unit_id"),
                pillar_id=args.get("pillar_id"),
                featured_only=args.get("featured_only", False),
                limit=args.get("limit", 16),
            )
        if name == "adaptive_scaffold":
            return self.engine.adaptive_scaffold(
                unit_id=args.get("unit_id"),
                quiz_id=args.get("quiz_id"),
                level=args.get("level", "l1"),
                learner_state=args.get("learner_state", "neutral"),
                learner_choice=args.get("learner_choice"),
                attempt_count=args.get("attempt_count", 1),
            )
        if name == "atlas_list_bridges":
            return self.engine.list_bridges()
        if name == "atlas_get_bridge":
            return self.engine.get_bridge(
                bridge_id=args["bridge_id"],
                include_answers=args.get("include_answers", False),
            )
        if name == "atlas_list_media":
            return self.engine.list_media(unit_id=args.get("unit_id"))
        if name == "search_atlas":
            return self.engine.search(
                query=args["query"],
                types=args.get("types"),
                domain=args.get("domain"),
                tier=args.get("tier"),
                limit=args.get("limit", 10),
            )
        if name == "get_concept_node":
            return self.engine.get_node(args["node_id"])
        if name == "get_prerequisites":
            return self.engine.get_prerequisites(
                target_id=args["target_id"],
                mastered=args.get("mastered"),
                include_primers=args.get("include_primers", True),
            )
        if name == "get_concept_lesson":
            return self.engine.get_lesson(
                unit_id=args["unit_id"],
                section=args.get("section", "summary"),
                include_poe_answers=args.get("include_poe_answers", False),
                strict_predict_first=args.get("strict_predict_first", False),
            )
        if name == "get_textbook_chapter":
            return self.engine.get_chapter(
                chapter_ref=args["chapter_ref"],
                section_query=args.get("section_query"),
                max_chars=args.get("max_chars", 4000),
                offset=args.get("offset", 0),
                include_solutions=args.get("include_solutions", False),
                learner_attempted=args.get("learner_attempted", False),
            )
        if name == "list_learning_paths":
            return self.engine.list_learning_paths(path_id=args.get("path_id"))
        if name == "build_study_plan":
            return self.engine.build_study_plan(
                target_id=args["target_id"],
                mastered=args.get("mastered"),
                max_minutes=args.get("max_minutes", 90),
                include_primers=args.get("include_primers", True),
            )
        if name == "list_quizzes":
            return self.engine.list_quizzes(
                module_id=args.get("module_id"),
                tier=args.get("tier"),
                node_id=args.get("node_id"),
            )
        if name == "get_quiz_item":
            return self.engine.get_quiz(
                quiz_id=args["quiz_id"],
                reveal_answer=args.get("reveal_answer", False),
                learner_attempted=args.get("learner_attempted", False),
            )
        if name == "get_socratic_hint":
            return self.engine.get_hint(
                quiz_id=args["quiz_id"],
                tier=args.get("tier", 1),
                learner_choice=args.get("learner_choice"),
            )
        if name == "evaluate_learner_attempt":
            return self.engine.evaluate_attempt(
                quiz_id=args["quiz_id"],
                choice=args["choice"],
                attempt_count=args.get("attempt_count", 1),
                reveal_on_wrong=args.get("reveal_on_wrong", False),
            )
        if name == "get_references":
            return self.engine.get_references(
                module_id=args.get("module_id"),
                ref_id=args.get("ref_id"),
            )
        raise AtlasError("TOOL_NOT_FOUND", f"Unknown tool: {name!r}.")

    def handle_request(self, msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
        """Process one JSON-RPC 2.0 request/notification; return response dict or None for notifications."""
        if not isinstance(msg, dict) or msg.get("jsonrpc") != "2.0" or not isinstance(msg.get("method"), str):
            return {
                "jsonrpc": "2.0",
                "id": msg.get("id") if isinstance(msg, dict) else None,
                "error": {"code": -32600, "message": "Invalid JSON-RPC 2.0 request"},
            }

        has_id = "id" in msg
        req_id = msg.get("id")
        method = msg["method"]
        raw_params = msg.get("params")
        if raw_params is None:
            params: Dict[str, Any] = {}
        elif isinstance(raw_params, dict):
            params = raw_params
        else:
            if not has_id:
                return None
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32602, "message": "JSON-RPC params must be an object"},
            }

        # Notifications strictly lack an 'id' member per JSON-RPC 2.0
        if not has_id:
            return None

        try:
            if method == "initialize":
                client_ver = str(params.get("protocolVersion", DEFAULT_PROTOCOL_VERSION))
                negotiated = client_ver if client_ver in SUPPORTED_PROTOCOL_VERSIONS else DEFAULT_PROTOCOL_VERSION
                srv_name = self.engine.manifest.get("agentRuntime", {}).get("serverName", "math-physics-atlas")
                result = {
                    "protocolVersion": negotiated,
                    "capabilities": {
                        "tools": {"listChanged": False},
                        "resources": {"subscribe": False, "listChanged": False},
                        "prompts": {"listChanged": False},
                    },
                    "serverInfo": {
                        "name": srv_name,
                        "version": self.engine.version,
                    },
                    "instructions": (
                        "Math-Physics Atlas Socratic tutoring server. Always start from curiosity sparks & "
                        "the 4-pillar backbone, use personalize_route + adaptive_scaffold to avoid cognitive overload, "
                        "keep JIT bridges zero-shame, teach intuition before derivations, withhold quiz & POE answers "
                        "until the learner attempts, and escalate hints progressively."
                    ),
                }
                return {"jsonrpc": "2.0", "id": req_id, "result": result}

            if method == "ping":
                return {"jsonrpc": "2.0", "id": req_id, "result": {}}

            if method == "tools/list":
                return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": self.tools}}

            if method == "tools/call":
                tool_name = params.get("name")
                if not isinstance(tool_name, str) or tool_name not in self.tool_names:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": f"Unknown tool: {tool_name!r}"},
                    }
                raw_tool_args = params.get("arguments")
                if raw_tool_args is None:
                    tool_args: Dict[str, Any] = {}
                elif isinstance(raw_tool_args, dict):
                    tool_args = raw_tool_args
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": "Tool arguments must be an object"},
                    }
                schema_err = _validate_tool_args(self.tool_by_name[tool_name]["inputSchema"], tool_args)
                if schema_err is not None:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": schema_err},
                    }
                try:
                    payload = self._call_tool(tool_name, tool_args)
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(payload, ensure_ascii=False)}],
                            "structuredContent": payload,
                            "isError": False,
                        },
                    }
                except AtlasError as exc:
                    err_payload = exc.to_dict()
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "content": [{"type": "text", "text": json.dumps(err_payload, ensure_ascii=False)}],
                            "structuredContent": err_payload,
                            "isError": True,
                        },
                    }

            if method == "resources/list":
                return {"jsonrpc": "2.0", "id": req_id, "result": {"resources": self._list_resources()}}

            if method == "resources/templates/list":
                return {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "result": {"resourceTemplates": self.resource_templates},
                }

            if method == "resources/read":
                uri = params.get("uri")
                if not isinstance(uri, str) or not uri:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": "resources/read requires a non-empty string 'uri'"},
                    }
                try:
                    content = self._read_resource(uri)
                    return {"jsonrpc": "2.0", "id": req_id, "result": {"contents": [content]}}
                except AtlasError as exc:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32002, "message": exc.message, "data": exc.to_dict()},
                    }

            if method == "prompts/list":
                return {"jsonrpc": "2.0", "id": req_id, "result": {"prompts": self.prompts}}

            if method == "prompts/get":
                pname = params.get("name")
                if not isinstance(pname, str) or not pname:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": "prompts/get requires a non-empty string 'name'"},
                    }
                raw_pargs = params.get("arguments")
                if raw_pargs is None:
                    pargs: Dict[str, Any] = {}
                elif isinstance(raw_pargs, dict):
                    pargs = raw_pargs
                else:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": "Prompt arguments must be an object"},
                    }
                try:
                    prompt_obj = self._get_prompt(pname, pargs)
                    return {"jsonrpc": "2.0", "id": req_id, "result": prompt_obj}
                except AtlasError as exc:
                    return {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "error": {"code": -32602, "message": exc.message},
                    }

            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32601, "message": f"Method not found: {method}"},
            }
        except Exception as exc:  # pragma: no cover
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "error": {"code": -32603, "message": f"Internal server error: {exc}"},
            }


def _looks_like_header_line(raw: bytes) -> bool:
    """Return True if raw line looks like an HTTP/LSP header (e.g. Content-Length or Content-Type)."""
    lower = raw.lower()
    return lower.startswith(b"content-length:") or lower.startswith(b"content-type:")


def _read_message(stream: BinaryIO) -> Optional[Tuple[str, Dict[str, Any]]]:
    """Read one MCP JSON-RPC message supporting both NDJSON and Content-Length framing."""
    while True:
        first_line = stream.readline()
        if not first_line:
            return None
        stripped = first_line.strip()
        if not stripped:
            continue

        # Detect Content-Length / Content-Type header framing (LSP-style)
        if _looks_like_header_line(stripped):
            headers: Dict[str, str] = {}
            k, _, v = stripped.decode("ascii", errors="replace").partition(":")
            headers[k.strip().lower()] = v.strip()
            while True:
                hdr_line = stream.readline()
                if not hdr_line or hdr_line in (b"\r\n", b"\n"):
                    break
                hk, sep, hv = hdr_line.decode("ascii", errors="replace").partition(":")
                if sep:
                    headers[hk.strip().lower()] = hv.strip()
            raw_len = headers.get("content-length")
            if raw_len is None:
                raise _FramingParseError("content-length", "Missing Content-Length header.")
            try:
                length = int(raw_len)
            except ValueError as exc:
                raise _FramingParseError("content-length", f"Invalid Content-Length header: {raw_len!r}") from exc
            if length < 0 or length > MAX_FRAME_BYTES:
                raise _FramingParseError(
                    "content-length", f"Content-Length out of bounds: {length} (allowed 0..{MAX_FRAME_BYTES})."
                )
            body = stream.read(length)
            if len(body) < length:
                return None
            try:
                text = body.decode("utf-8")
            except UnicodeDecodeError as exc:
                raise _FramingParseError("content-length", f"Invalid UTF-8 body: {exc}") from exc
            try:
                return "content-length", json.loads(text)
            except json.JSONDecodeError as exc:
                raise _FramingParseError("content-length", f"Invalid JSON body: {exc}") from exc

        # Standard MCP stdio transport: newline-delimited JSON
        try:
            text = stripped.decode("utf-8")
        except UnicodeDecodeError as exc:
            raise _FramingParseError("ndjson", f"Invalid UTF-8 line: {exc}") from exc
        try:
            return "ndjson", json.loads(text)
        except json.JSONDecodeError as exc:
            raise _FramingParseError("ndjson", f"Invalid JSON line: {exc}") from exc


def _write_message(stream: BinaryIO, framing: str, payload: Dict[str, Any]) -> None:
    raw = json.dumps(payload, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if framing == "content-length":
        header = f"Content-Length: {len(raw)}\r\n\r\n".encode("ascii")
        stream.write(header + raw)
    else:
        stream.write(raw + b"\n")
    stream.flush()


def serve_stdio(engine: AtlasEngine, stdin: BinaryIO, stdout: BinaryIO) -> int:
    server = AtlasMCPServer(engine)
    while True:
        try:
            incoming = _read_message(stdin)
        except _FramingParseError as exc:
            _write_message(
                stdout,
                exc.framing,
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32700, "message": f"Parse error: {exc}"},
                },
            )
            continue
        if incoming is None:
            return 0
        framing, msg = incoming
        resp = server.handle_request(msg)
        if resp is not None:
            _write_message(stdout, framing, resp)


def main(argv: Optional[List[str]] = None) -> int:
    parser = argparse.ArgumentParser(
        description="Math-Physics Atlas zero-dependency MCP JSON-RPC 2.0 stdio server."
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=SCRIPT_DIR.parent,
        help="Repository root directory (default: parent of scripts/).",
    )
    args = parser.parse_args(argv)
    engine = AtlasEngine(repo_root=args.repo_root)
    return serve_stdio(engine, sys.stdin.buffer, sys.stdout.buffer)


if __name__ == "__main__":
    raise SystemExit(main())
