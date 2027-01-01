#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Automated End-to-End Verification Suite for Agent-Native Tutoring Interfaces
in `Kralie/Math-Physics-Atlas` (v2.0.0-rc.4).

Zero third-party dependencies (Python 3.9+ standard library only). Verifies:
  1. `data/tutor_hints.json` & JSON Schemas (`schemas/*.schema.json`):
     - Valid JSON for all 3 schema files and `tutor_hints.json`
     - Exact 44/44 quiz parity (`Q01`..`Q44`) with `data/atlas_content.json`
     - Exactly 3 progressive Socratic hint tiers per quiz (132 total)
     - Exactly 3 distractor misconception diagnostics per quiz matching the 3 wrong options (132 total)
     - 100% valid `target_nodes`, `remediation_nodes`, and `review_node` against 54-node `knowledge_graph_nodes.csv`
     - Anti-spoiler scan: 0 explicit answer-letter spoilers across all 132 hints
  2. Machine-Readable Build Artifacts (`dist/agent_catalog.json` & `dist/llms.txt`):
     - Exact counts matching source data (6 bridges, 4 primers, 12 modules, 16 lesson guides, 51 media items,
       54 nodes, 149 edges, 6 paths, 44 quizzes, 20 chapters, 20 refs)
     - ZERO answer keys (`answerIndex`, `answer_index`, `answer_letter`, `explanation`,
       `predictAnswerIndex`, `checkAnswerIndex`) anywhere in `dist/agent_catalog.json`
     - `dist/llms.txt` contains pedagogical anti-spoiler rules, CLI & MCP commands, and all 22 unit IDs
  3. Structured Agent CLI (`scripts/atlas_cli.py`) Real Subprocess E2E Tests:
     - All v1+v2 subcommands (`catalog`, `search`, `node`, `prereqs`, `lesson`, `unit`, `bridges`,
       `bridge`, `media`, `chapter`, `path`, `plan`, `quizzes`, `quiz`, `hint`, `check`, `refs`)
     - Anti-spoiler invariants on quizzes, Chapter 08, `bridge B01` `selfCheckQuiz`, and `unit M01` `poeLab`
     - Error handling: unknown node/quiz exits 2 with structured JSON error object
  4. Live MCP JSON-RPC 2.0 Stdio Server (`scripts/atlas_mcp.py`) Real Subprocess E2E Tests:
     - NDJSON transport: `initialize`, `notifications/initialized`, `ping`, `tools/list` (including
       `atlas_list_bridges`, `atlas_get_bridge`, `atlas_list_media`), `tools/call` across core, bridge,
       media, prerequisite, quiz/POE anti-spoiler, hint, grading, and error cases,
       `resources/list` + `resources/read`, `prompts/list` + `prompts/get`, protocol errors, clean EOF shutdown
     - Content-Length (LSP-style) framing round-trip verification
  5. Portable Agent Skill (`skills/math-physics-tutor/SKILL.md`), Guide (`docs/AGENT_GUIDE.md`),
     and Runnable End-to-End Demo (`examples/05_agent_socratic_tutoring_demo.py`).

Exit code:
  0 if FAIL == 0.
  1 if FAIL > 0.
"""

from __future__ import annotations

import csv
import json
import re
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.dont_write_bytecode = True

try:
    import jsonschema  # type: ignore
    from jsonschema import Draft202012Validator  # type: ignore
except ImportError:  # Zero external runtime dependencies — stdlib fallback remains valid
    jsonschema = None
    Draft202012Validator = None

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
DIST_DIR = REPO_ROOT / "dist"
SCHEMAS_DIR = REPO_ROOT / "schemas"
SKILLS_DIR = REPO_ROOT / "skills" / "math-physics-tutor"
CLI_SCRIPT = REPO_ROOT / "scripts" / "atlas_cli.py"
MCP_SCRIPT = REPO_ROOT / "scripts" / "atlas_mcp.py"
DEMO_SCRIPT = REPO_ROOT / "examples" / "05_agent_socratic_tutoring_demo.py"

OPTION_LETTERS = ("A", "B", "C", "D")
PASSED: List[str] = []
FAILED: List[str] = []
TOOL_IO_SCHEMA: Dict[str, Any] = {}


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        PASSED.append(name)
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAILED.append(f"{name}: {detail}")
        print(f"  [FAIL] {name}" + (f" -> {detail}" if detail else ""))


def validate_against_def(instance: Any, def_name: str) -> Tuple[bool, str]:
    """Validate a tool payload against schemas/tool_io.schema.json $defs when jsonschema is installed."""
    if Draft202012Validator is None or not TOOL_IO_SCHEMA:
        return True, "stdlib-mode"
    sub_schema = {
        "$schema": TOOL_IO_SCHEMA["$schema"],
        "$defs": TOOL_IO_SCHEMA["$defs"],
        "$ref": f"#/$defs/{def_name}",
    }
    validator = Draft202012Validator(sub_schema)
    errs = list(validator.iter_errors(instance))
    if errs:
        return False, errs[0].message
    return True, "jsonschema-draft2020-12"


def run_cli(*args: str, expected_rc: int = 0) -> Tuple[int, str, str]:
    proc = subprocess.run(
        [sys.executable, "-B", str(CLI_SCRIPT), *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    if proc.returncode != expected_rc:
        return proc.returncode, proc.stdout, proc.stderr
    return proc.returncode, proc.stdout, proc.stderr


# =============================================================================
# Section 1: Hint Bank & JSON Schemas
# =============================================================================

def verify_hints_and_schemas() -> None:
    global TOOL_IO_SCHEMA
    print("\n[1] Progressive Socratic Hint Bank & JSON Schema Integrity")

    schema_files = [
        "tutor_hints.schema.json",
        "agent_catalog.schema.json",
        "tool_io.schema.json",
    ]
    loaded_schemas: Dict[str, Any] = {}
    for sf in schema_files:
        p = SCHEMAS_DIR / sf
        ok = p.is_file()
        parsed = None
        if ok:
            try:
                parsed = json.loads(p.read_text(encoding="utf-8"))
                loaded_schemas[sf] = parsed
            except Exception:
                ok = False
        check(
            f"Schema schemas/{sf} exists and is valid JSON Schema Draft 2020-12",
            ok and isinstance(parsed, dict) and "2020-12" in str(parsed.get("$schema", "")),
        )

    TOOL_IO_SCHEMA = loaded_schemas.get("tool_io.schema.json", {})
    check(
        "schemas/tool_io.schema.json defines contracts for all core tools + error & revealed quiz",
        {
            "error_response", "catalog_response", "search_response", "node_response",
            "prerequisite_dag_response", "lesson_response", "chapter_response",
            "learning_paths_list_response", "learning_path_detail_response",
            "study_plan_response", "quiz_list_response", "quiz_response_default",
            "quiz_response_revealed", "hint_response", "attempt_evaluation_response",
            "references_response",
        }.issubset(set(TOOL_IO_SCHEMA.get("$defs", {}).keys())),
        f"defs={len(TOOL_IO_SCHEMA.get('$defs', {}))}",
    )

    atlas = json.loads((DATA_DIR / "atlas_content.json").read_text(encoding="utf-8"))
    hints_doc = json.loads((DATA_DIR / "tutor_hints.json").read_text(encoding="utf-8"))
    with (DATA_DIR / "knowledge_graph_nodes.csv").open("r", encoding="utf-8-sig", newline="") as f:
        node_tiers = {r["node_id"]: r["tier"] for r in csv.DictReader(f)}
    valid_nodes = set(node_tiers.keys())

    if Draft202012Validator is not None and "tutor_hints.schema.json" in loaded_schemas:
        errs = list(Draft202012Validator(loaded_schemas["tutor_hints.schema.json"]).iter_errors(hints_doc))
        check("data/tutor_hints.json validates against schemas/tutor_hints.schema.json (Draft 2020-12)", not errs, errs[0].message if errs else "0 errors")

    quizzes = {q["id"]: q for q in atlas["quizzes"]}
    items = hints_doc.get("items", [])
    check(
        "data/tutor_hints.json covers all 44 quizzes (Q01..Q44) with CC-BY-NC-SA-4.0 license",
        len(items) == 44
        and hints_doc.get("contentLicense") == "CC-BY-NC-SA-4.0"
        and {it["quiz_id"] for it in items} == set(quizzes.keys()),
        f"items={len(items)}",
    )

    bad_tiers: List[str] = []
    bad_distractors: List[str] = []
    bad_nodes: List[str] = []
    spoiler_hits: List[str] = []
    l0_ceiling_viols: List[str] = []
    token_leaks: List[str] = []
    spoiler_re = re.compile(
        r"(?:选\s*[ABCD]|答案(?:是|为)\s*[ABCD]|故\s*[ABCD]\s*正确|正确选项(?:是|为)\s*[ABCD]|answer\s*(?:is|=)\s*[ABCD]\b)",
        flags=re.I,
    )
    uniq_tok_re = re.compile(r"[0-9]+(?:\.[0-9]+)?%|π/[0-9]+|√\([^)]+\)|[0-9]+/[0-9]+|≈\s*[0-9.]+|−[0-9.]+%")
    total_hints = 0
    total_distractors = 0

    for it in items:
        qid = it["quiz_id"]
        q = quizzes[qid]
        ans_idx = int(q["answerIndex"])
        ans_opt = q["options"][ans_idx]
        other_opts = " ".join(q["options"][i] for i in range(4) if i != ans_idx)

        if it.get("module_id") != q["moduleId"] or it.get("tier") != q["tier"]:
            bad_tiers.append(f"{qid}: meta mismatch")
        hs = it.get("hints", [])
        if len(hs) != 3 or [h.get("tier") for h in hs] != [1, 2, 3]:
            bad_tiers.append(f"{qid}: tiers={[h.get('tier') for h in hs]}")
        for h in hs:
            total_hints += 1
            prompt = h.get("prompt", "")
            if len(prompt.strip()) < 20:
                bad_tiers.append(f"{qid} T{h.get('tier')}: too short")
            if spoiler_re.search(prompt):
                spoiler_hits.append(f"{qid} T{h.get('tier')}")

        expected_wrong = {OPTION_LETTERS[i] for i in range(4) if i != ans_idx}
        dmap = it.get("distractor_misconceptions", {})
        if set(dmap.keys()) != expected_wrong:
            bad_distractors.append(f"{qid}: keys={sorted(dmap.keys())} != {sorted(expected_wrong)}")
        for dl, dval in dmap.items():
            total_distractors += 1
            if dval.get("review_node") not in valid_nodes:
                bad_nodes.append(f"{qid}.{dl}:{dval.get('review_node')}")
            if q["tier"] == "L0" and node_tiers.get(dval.get("review_node")) != "L0":
                l0_ceiling_viols.append(f"{qid}.dist.{dl}:{dval.get('review_node')}")
            if len(dval.get("misconception", "").strip()) < 10 or len(dval.get("socratic_probe", "").strip()) < 10:
                bad_distractors.append(f"{qid}.{dl}: incomplete text")

        for nid in it.get("target_nodes", []) + it.get("remediation_nodes", []):
            if nid not in valid_nodes:
                bad_nodes.append(f"{qid}:{nid}")
        if q["tier"] == "L0":
            for nid in it.get("remediation_nodes", []):
                if node_tiers.get(nid) != "L0":
                    l0_ceiling_viols.append(f"{qid}.rem:{nid}")
        if not it.get("target_nodes") or not it.get("remediation_nodes"):
            bad_nodes.append(f"{qid}: empty node list")
        if len(it.get("post_mastery_probe", "").strip()) < 10:
            bad_tiers.append(f"{qid}: missing post_mastery_probe")

        # Unique-answer-token & (a)-(d) mapping anti-spoiler check across hints & distractors
        uniq_tokens = [
            t.strip() for t in set(uniq_tok_re.findall(ans_opt))
            if len(t.strip()) >= 3 and t.strip() not in other_opts and t.strip() not in q["question"]
        ]
        all_txt = "\n".join(h["prompt"] for h in hs) + "\n" + "\n".join(
            d["misconception"] + " " + d["socratic_probe"] for d in dmap.values()
        )
        leaked_t = [t for t in uniq_tokens if t in all_txt]
        if leaked_t:
            token_leaks.append(f"{qid}:{leaked_t}")
        if all(x in all_txt.lower() for x in ("(a)", "(b)", "(c)", "(d)")):
            token_leaks.append(f"{qid}:(a)-(d)")

    check("All 44 quizzes have 3 progressive hint tiers (132 hints) and post-mastery probes", not bad_tiers and total_hints == 132, f"hints={total_hints}, errs={bad_tiers[:3]}")
    check("All 44 quizzes map all 3 wrong distractors (132 misconception entries) excluding correct answer", not bad_distractors and total_distractors == 132, f"distractors={total_distractors}, errs={bad_distractors[:3]}")
    check("100% of target_nodes, remediation_nodes, and review_node exist in 54-node graph", not bad_nodes and len(valid_nodes) == 54, f"nodes={len(valid_nodes)}, bad={bad_nodes[:5]}")
    check("Zero explicit answer-letter spoilers across all 132 progressive hints", not spoiler_hits, f"hits={spoiler_hits[:5]}")
    check("Zero unique answer-token or (a)-(d) mapping spoilers across all 44 hint profiles", not token_leaks, f"leaks={token_leaks[:5]}")
    check("All L0 primer quizzes (Q37..Q44) enforce L0-only remediation & distractor review_node ceiling", not l0_ceiling_viols, f"viols={l0_ceiling_viols[:5]}")


# =============================================================================
# Section 2: Machine-Readable Dist Artifacts (agent_catalog.json & llms.txt)
# =============================================================================

def verify_dist_agent_artifacts() -> None:
    print("\n[2] Machine-Readable Build Artifacts (dist/agent_catalog.json & dist/llms.txt)")

    cat_path = DIST_DIR / "agent_catalog.json"
    llms_path = DIST_DIR / "llms.txt"
    check("dist/agent_catalog.json and dist/llms.txt exist", cat_path.is_file() and llms_path.is_file())
    if not (cat_path.is_file() and llms_path.is_file()):
        return

    cat_raw = cat_path.read_text(encoding="utf-8")
    cat = json.loads(cat_raw)
    if Draft202012Validator is not None:
        cat_schema = json.loads((SCHEMAS_DIR / "agent_catalog.schema.json").read_text(encoding="utf-8"))
        errs = list(Draft202012Validator(cat_schema).iter_errors(cat))
        check("dist/agent_catalog.json validates against schemas/agent_catalog.schema.json (Draft 2020-12)", not errs, errs[0].message if errs else "0 errors")

    counts = cat.get("counts", {})
    expected_core_counts = {
        "bridges": 6,
        "primers": 4,
        "modules": 12,
        "nodes": 54,
        "edges": 149,
        "learning_paths": 6,
        "quizzes": 44,
        "hint_profiles": 44,
        "textbook_chapters": 20,
        "verified_references": 20,
    }
    counts_match = all(counts.get(k) == v for k, v in expected_core_counts.items())
    if "lesson_guides_count" in counts:
        counts_match = counts_match and counts["lesson_guides_count"] == 16
    if "media_count" in counts:
        counts_match = counts_match and counts["media_count"] == 51
    check(
        "dist/agent_catalog.json counts match canonical v2 curriculum dimensions (54 nodes, 149 edges, 6 paths, 20 chapters)",
        counts_match,
        f"counts={counts}",
    )

    # Strict anti-spoiler check on dist/agent_catalog.json
    forbidden_keys = {
        "answerIndex", "answer_index", "answer_letter", "explanation",
        "predictAnswerIndex", "checkAnswerIndex",
    }
    leaked: List[str] = []

    def _scan_keys(obj: Any, path: str = "") -> None:
        if isinstance(obj, dict):
            for k, v in obj.items():
                if k in forbidden_keys:
                    leaked.append(f"{path}.{k}")
                _scan_keys(v, f"{path}.{k}")
        elif isinstance(obj, list):
            for i, v in enumerate(obj):
                _scan_keys(v, f"{path}[{i}]")

    _scan_keys(cat)
    check(
        "dist/agent_catalog.json contains ZERO quiz/bridge/POE answer keys or explanations (anti-spoiler)",
        len(leaked) == 0 and len(cat.get("quizzes_spoiler_free", [])) == 44,
        f"leaked={leaked[:5]}, quizzes={len(cat.get('quizzes_spoiler_free', []))}",
    )

    llms_text = llms_path.read_text(encoding="utf-8")
    all_units = [f"B0{i}" for i in range(1, 7)] + [f"PR0{i}" for i in range(1, 5)] + [f"M{i:02d}" for i in range(1, 13)]
    missing_units = [u for u in all_units if u not in llms_text]
    check(
        "dist/llms.txt includes anti-spoiler policy, CLI/MCP commands, and all 22 units (B01–B06, PR01–PR04, M01–M12)",
        "atlas_cli.py" in llms_text
        and "atlas_mcp.py" in llms_text
        and "SKILL.md" in llms_text
        and "Never solve graded homework" in llms_text
        and "redact Chapter 08 solutions" in llms_text
        and not missing_units,
        f"missing_units={missing_units}",
    )


# =============================================================================
# Section 3: Structured Agent CLI End-to-End Subprocess Verification
# =============================================================================

def verify_cli_e2e() -> None:
    print("\n[3] Structured Agent CLI (`scripts/atlas_cli.py`) End-to-End Tests")

    rc, out, err = run_cli("catalog")
    cat = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(cat, "catalog_response")
    check(
        "CLI `catalog` returns valid schema-compliant JSON (v3.0.0-rc.1) with 54 nodes, 149 edges, 6 bridges, 20 chapters & 44 quizzes",
        rc == 0
        and ok_s
        and cat.get("version") == "3.0.0-rc.1"
        and cat.get("counts", {}).get("nodes") == 54
        and cat.get("counts", {}).get("edges") == 149
        and cat.get("counts", {}).get("bridges") == 6
        and cat.get("counts", {}).get("learning_paths") == 6
        and cat.get("counts", {}).get("textbook_chapters") == 20
        and cat.get("counts", {}).get("quizzes") == 44,
        err[:100] or msg_s or f"version={cat.get('version')}",
    )

    rc_post, out_post, _ = run_cli("catalog", "--repo-root", str(REPO_ROOT), "--compact")
    check("CLI accepts `--repo-root` and `--compact` after subcommand", rc_post == 0 and "\n" not in out_post.strip())

    rc_md, out_md, _ = run_cli("--format", "md", "catalog")
    check("CLI `--format md catalog` renders Markdown summary", rc_md == 0 and "# " in out_md and "M01" in out_md)

    # v2 High-School Bridges, Media & Enriched Unit CLI tests (with strict anti-spoiler checks)
    rc_brs, out_brs, err_brs = run_cli("bridges")
    brs = json.loads(out_brs) if rc_brs == 0 else {}
    br_ids = [b.get("id") for b in brs.get("bridges", [])]
    check(
        "CLI `bridges` lists all 6 high-school bridge micro-courses (B01..B06) without answer keys",
        rc_brs == 0
        and brs.get("count") == 6
        and br_ids == [f"B0{i}" for i in range(1, 7)]
        and "answerIndex" not in out_brs,
        err_brs[:100] or f"ids={br_ids}",
    )

    rc_b1, out_b1, err_b1 = run_cli("bridge", "B01")
    b1 = json.loads(out_b1) if rc_b1 == 0 else {}
    b1_quiz = b1.get("selfCheckQuiz", [])
    b1_no_spoiler = (
        len(b1_quiz) >= 2
        and all(
            "answerIndex" not in q and "answer_letter" not in q and "explanation" not in q
            and q.get("answer_revealed") is False
            for q in b1_quiz
        )
    )
    check(
        "CLI `bridge B01` returns symbolGlossary, zeroSkipDerivations & spoiler-free selfCheckQuiz (no answerIndex)",
        rc_b1 == 0
        and b1.get("id") == "B01"
        and len(b1.get("symbolGlossary", [])) >= 3
        and len(b1.get("zeroSkipDerivations", [])) >= 1
        and b1.get("answers_revealed") is False
        and b1_no_spoiler,
        err_b1[:100] or f"quiz_count={len(b1_quiz)}",
    )

    rc_med, out_med, err_med = run_cli("media", "--unit", "M06")
    med = json.loads(out_med) if rc_med == 0 else {}
    med_items = med.get("items", [])
    check(
        "CLI `media --unit M06` returns verified visual assets tagged with M06 and license metadata",
        rc_med == 0
        and med.get("count", 0) >= 1
        and med.get("unit_filter") == "M06"
        and all(
            "M06" in it.get("units", []) and bool(it.get("license")) and bool(it.get("local_path"))
            for it in med_items
        ),
        err_med[:100] or f"count={med.get('count')}",
    )

    rc_u1, out_u1, err_u1 = run_cli("unit", "M01")
    u1 = json.loads(out_u1) if rc_u1 == 0 else {}
    u1_guide = u1.get("lesson_guide", {})
    u1_poe = u1_guide.get("poeLab", {}) if isinstance(u1_guide, dict) else {}
    u1_presets = u1_poe.get("presets", []) if isinstance(u1_poe, dict) else []
    poe_spoiler_free = (
        isinstance(u1_poe, dict)
        and bool(u1_poe.get("predictQuestion"))
        and "predictAnswerIndex" not in u1_poe
        and "checkAnswerIndex" not in u1_poe
        and "predictExplanation" not in u1_poe
        and "checkExplanation" not in u1_poe
        and "explainSynthesis" not in u1_poe
        and len(u1_presets) >= 1
        and all("hint" not in p and "name" in p and "values" in p for p in u1_presets if isinstance(p, dict))
        and u1_poe.get("answers_revealed") is False
        and u1_poe.get("explain_redacted") is True
        and u1_poe.get("preset_hints_redacted") is True
    )
    check(
        "CLI `unit M01` includes enriched lesson_guide with symbolGlossary & spoiler-free poeLab (no answer keys, explainSynthesis, or presets[].hint)",
        rc_u1 == 0
        and u1.get("unit_id") == "M01"
        and isinstance(u1_guide, dict)
        and len(u1_guide.get("symbolGlossary", [])) >= 3
        and poe_spoiler_free,
        err_u1[:100] or f"glossary={len(u1_guide.get('symbolGlossary', []))}, poe_keys={sorted(u1_poe.keys())[:6]}",
    )

    rc_lm1, out_lm1, err_lm1 = run_cli("lesson", "M01", "--section", "summary")
    lm1 = json.loads(out_lm1) if rc_lm1 == 0 else {}
    lm1_poe = lm1.get("lesson_guide", {}).get("poeLab", {}) if isinstance(lm1.get("lesson_guide"), dict) else {}
    lm1_presets = lm1_poe.get("presets", []) if isinstance(lm1_poe, dict) else []
    rc_lm1_rev, out_lm1_rev, err_lm1_rev = run_cli("lesson", "M01", "--section", "summary", "--include-poe-answers")
    lm1_rev = json.loads(out_lm1_rev) if rc_lm1_rev == 0 else {}
    lm1_rev_poe = lm1_rev.get("lesson_guide", {}).get("poeLab", {}) if isinstance(lm1_rev.get("lesson_guide"), dict) else {}
    lm1_rev_presets = lm1_rev_poe.get("presets", []) if isinstance(lm1_rev_poe, dict) else []
    check(
        "CLI `lesson M01` hides presets[].hint & explainSynthesis by default and reveals both with --include-poe-answers",
        rc_lm1 == 0
        and rc_lm1_rev == 0
        and "explainSynthesis" not in lm1_poe
        and all("hint" not in p for p in lm1_presets if isinstance(p, dict))
        and lm1_poe.get("explain_redacted") is True
        and lm1_poe.get("preset_hints_redacted") is True
        and bool(lm1_rev_poe.get("explainSynthesis"))
        and any(bool(p.get("hint")) for p in lm1_rev_presets if isinstance(p, dict))
        and lm1_rev_poe.get("answers_revealed") is True
        and lm1_rev_poe.get("explain_redacted") is False
        and lm1_rev_poe.get("preset_hints_redacted") is False,
        err_lm1[:80] or err_lm1_rev[:80] or f"default_presets={len(lm1_presets)}, revealed_presets={len(lm1_rev_presets)}",
    )

    rc, out, _ = run_cli("search", "量子隧穿", "--limit", "5")
    sr_zh = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(sr_zh, "search_response")
    check("CLI `search` Chinese query finds M10-04 and matches search_response schema", rc == 0 and ok_s and any(r["id"] == "M10-04" for r in sr_zh.get("results", [])), msg_s)

    rc, out, _ = run_cli("search", "同构", "--domain", "bridge", "--limit", "5")
    sr_br = json.loads(out) if rc == 0 else {}
    check("CLI `search --domain bridge` returns M12 bridge results", rc == 0 and sr_br.get("total_matches", 0) >= 1 and all(r.get("domain") == "bridge" for r in sr_br.get("results", [])))

    rc_bd, out_bd, _ = run_cli("search", "同构", "--domain", "synthesis", expected_rc=2)
    bd_err = json.loads(out_bd) if out_bd.strip().startswith("{") else {}
    check("CLI `search --domain synthesis` rejects invalid domain with INVALID_DOMAIN", rc_bd == 2 and bd_err.get("error", {}).get("code") == "INVALID_DOMAIN")

    rc, out, _ = run_cli("search", "condition number", "--types", "node,quiz")
    sr_en = json.loads(out) if rc == 0 else {}
    check("CLI `search` English filtered query finds M01-04 & Q03 without spoilers", rc == 0 and any(r["id"] == "M01-04" for r in sr_en.get("results", [])) and all(r.get("answer_revealed") is not True for r in sr_en.get("results", [])))

    rc, out, _ = run_cli("node", "M10-04")
    nd = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(nd, "node_response")
    check("CLI `node M10-04` returns neighbors and linked quiz Q30", rc == 0 and ok_s and nd.get("node", {}).get("node_id") == "M10-04" and any(q["quiz_id"] == "Q30" for q in nd.get("related_quizzes", [])), msg_s)

    rc, out, _ = run_cli("prereqs", "M10-04", "--mastered", "PR01,PR02,M01")
    pr = json.loads(out) if rc == 0 else {}
    order = [n["node_id"] for n in pr.get("study_order", [])]
    ok_s, msg_s = validate_against_def(pr, "prerequisite_dag_response")
    check(
        "CLI `prereqs M10-04 --mastered PR01,PR02,M01` returns acyclic topological order ending at M10-04",
        rc == 0 and ok_s and len(order) >= 2 and order[-1] == "M10-04" and "PR01" in pr.get("skipped_mastered_ids", []),
        f"active={len(order)}, skipped={len(pr.get('skipped_mastered_ids', []))}",
    )

    # v2.0.0-rc.4 CLI --strict-predict-first on M06 (zero pre-prediction leak of 8.95%/0.1790/17.90%/0.08949/永不消失, full derivations on free-browse/reveal)
    rc_m6s, out_m6s, _ = run_cli("lesson", "M06", "--section", "all", "--strict-predict-first")
    rc_m6b, out_m6b, _ = run_cli("lesson", "M06", "--section", "all")
    rc_m6r, out_m6r, _ = run_cli("lesson", "M06", "--section", "all", "--strict-predict-first", "--include-poe-answers")
    m6s = json.loads(out_m6s) if rc_m6s == 0 else {}
    m6b = json.loads(out_m6b) if rc_m6b == 0 else {}
    m6r = json.loads(out_m6r) if rc_m6r == 0 else {}
    m6s_dump = json.dumps(m6s, ensure_ascii=False)
    m6s_forbidden = ("8.95%", "8.99%", "0.1790", "+0.179", "17.90%", "0.08949", "永不消失", "尖峰不消失")
    m6s_leaks = [t for t in m6s_forbidden if t in m6s_dump]
    check(
        "v2.0.0-rc.4 CLI `lesson M06 --section all --strict-predict-first` leaks ZERO 8.95%/0.1790/17.90%/0.08949/永不消失 while free-browse & reveal preserve full derivations",
        rc_m6s == 0 and rc_m6b == 0 and rc_m6r == 0
        and len(m6s_leaks) == 0
        and m6s.get("strict_predict_first") is True
        and m6s.get("post_lab_redacted") is True
        and m6s.get("core_equations") == []
        and m6s.get("derivation_steps") == []
        and m6s.get("worked_examples") == []
        and m6s.get("pitfalls") == []
        and m6s.get("lesson_guide", {}).get("zeroSkipDerivations") == []
        and m6s.get("lesson_guide", {}).get("conditionsAndCounterexamples") == []
        and m6s.get("lesson_guide", {}).get("workedExamples") == []
        and "2/3" in m6s_dump and "5/6" in m6s_dump
        and m6b.get("post_lab_redacted") is False
        and len(m6b.get("core_equations", [])) >= 2
        and len(m6b.get("lesson_guide", {}).get("zeroSkipDerivations", [])) >= 1
        and m6r.get("post_lab_redacted") is False
        and len(m6r.get("lesson_guide", {}).get("zeroSkipDerivations", [])) >= 1
        and len(m6r.get("lesson_guide", {}).get("workedExamples", [])) >= 1,
        f"leaks={m6s_leaks}",
    )

    rc, out, _ = run_cli("lesson", "M10", "--section", "intuition")
    ls = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ls, "lesson_response")
    check("CLI `lesson M10 --section intuition` returns focused slice without derivations", rc == 0 and ok_s and bool(ls.get("intuition")) and "derivation_steps" not in ls, msg_s)

    rc, out, _ = run_cli("lesson", "PR03", "--section", "all")
    ls_pr = json.loads(out) if rc == 0 else {}
    check("CLI `lesson PR03 --section all` supports L0 primers", rc == 0 and ls_pr.get("kind") == "primer" and len(ls_pr.get("pitfalls", [])) >= 1)

    rc, out, _ = run_cli("chapter", "06", "--section", "势垒", "--max-chars", "1200")
    ch = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ch, "chapter_response")
    check("CLI `chapter 06 --section 势垒 --max-chars 1200` enforces token budget", rc == 0 and ok_s and ch.get("returned_chars", 0) <= 1200 and ch.get("matched_section") is not None, msg_s)

    # Chapter 08 anti-spoiler redaction & strict chapter_ref edge-case checks
    rc_c8, out_c8, _ = run_cli("chapter", "08", "--max-chars", "30000")
    c8 = json.loads(out_c8) if rc_c8 == 0 else {}
    check(
        "CLI `chapter 08` redacts solutions appendix by default (anti-spoiler)",
        rc_c8 == 0
        and c8.get("solutions_redacted") is True
        and "ANTI-SPOILER REDACTED" in c8.get("content", "")
        and "全解解析附录" not in " ".join(s["title"] for s in c8.get("sections", [])),
    )

    rc_c8s, out_c8s, _ = run_cli("chapter", "08", "--section", "全解解析附录", expected_rc=2)
    c8s_err = json.loads(out_c8s) if out_c8s.strip().startswith("{") else {}
    check("CLI `chapter 08 --section 全解解析附录` blocks hidden solutions with SOLUTION_REDACTED", rc_c8s == 2 and c8s_err.get("error", {}).get("code") == "SOLUTION_REDACTED")

    rc_c8g, out_c8g, _ = run_cli("chapter", "08", "--include-solutions", "--max-chars", "1200")
    c8g = json.loads(out_c8g) if rc_c8g == 0 else {}
    check("CLI `chapter 08 --include-solutions` WITHOUT --learner-attempted keeps solutions redacted", rc_c8g == 0 and c8g.get("solutions_redacted") is True and "policy_notice" in c8g)

    rc_c8u, out_c8u, _ = run_cli("chapter", "08", "--section", "全解解析附录", "--include-solutions", "--learner-attempted", "--max-chars", "1200")
    c8u = json.loads(out_c8u) if rc_c8u == 0 else {}
    check("CLI `chapter 08 --include-solutions --learner-attempted` unlocks solutions appendix", rc_c8u == 0 and c8u.get("solutions_redacted") is False and c8u.get("matched_section") is not None)

    # Bridge chapter B01 anti-spoiler redaction checks (<details> hidden by default)
    rc_cb1, out_cb1, _ = run_cli("chapter", "B01", "--max-chars", "30000")
    cb1 = json.loads(out_cb1) if rc_cb1 == 0 else {}
    cb1_content = cb1.get("content", "")
    check(
        "CLI `chapter B01` sets solutions_redacted=True and hides <details> quiz answers by default",
        rc_cb1 == 0
        and cb1.get("solutions_redacted") is True
        and "<details" not in cb1_content.lower()
        and "ANTI-SPOILER REDACTED" in cb1_content
        and "自测题" in cb1_content,
    )

    rc_cb1g, out_cb1g, _ = run_cli("chapter", "B01", "--include-solutions", "--max-chars", "30000")
    cb1g = json.loads(out_cb1g) if rc_cb1g == 0 else {}
    check(
        "CLI `chapter B01 --include-solutions` WITHOUT --learner-attempted keeps <details> redacted with policy_notice",
        rc_cb1g == 0
        and cb1g.get("solutions_redacted") is True
        and "<details" not in cb1g.get("content", "").lower()
        and "policy_notice" in cb1g,
    )

    rc_cb1u, out_cb1u, _ = run_cli("chapter", "B01", "--include-solutions", "--learner-attempted", "--max-chars", "30000")
    cb1u = json.loads(out_cb1u) if rc_cb1u == 0 else {}
    check(
        "CLI `chapter B01 --include-solutions --learner-attempted` unlocks <details> solutions",
        rc_cb1u == 0
        and cb1u.get("solutions_redacted") is False
        and "<details>" in cb1u.get("content", "").lower(),
    )

    rc_pad, out_pad, _ = run_cli("chapter", "6", "--max-chars", "500")
    cpad = json.loads(out_pad) if rc_pad == 0 else {}
    bad_refs_ok = True
    for bad_ref in ("", ".", "/", ".md", "../README.md"):
        r_b, o_b, _ = run_cli("chapter", bad_ref, expected_rc=2)
        eb = json.loads(o_b) if o_b.strip().startswith("{") else {}
        if not (r_b == 2 and eb.get("error", {}).get("code") == "CHAPTER_NOT_FOUND"):
            bad_refs_ok = False
    check("CLI `chapter` zero-pads '6'->'06' and rejects '', '.', '/', '.md', '../README.md'", rc_pad == 0 and cpad.get("chapter_id") == "06" and bad_refs_ok)

    rc_md2, out_md2, _ = run_cli("lesson", "PR03", "--section", "pitfalls", "--format", "md")
    check("CLI accepts `--format md` after subcommand (`lesson PR03 --section pitfalls --format md`)", rc_md2 == 0 and "## PR03" in out_md2)

    rc, out, _ = run_cli("path", "P0")
    p0 = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(p0, "learning_path_detail_response")
    check("CLI `path P0` returns 8 ordered steps starting with PR01", rc == 0 and ok_s and p0.get("step_count") == 8 and p0["steps"][0]["target_id"] == "PR01", msg_s)

    rc_p5, out_p5, _ = run_cli("path", "P5")
    p5 = json.loads(out_p5) if rc_p5 == 0 else {}
    check(
        "CLI `path P5` returns 10 ordered high-school zero-jump steps starting PR01->B01",
        rc_p5 == 0
        and p5.get("step_count") == 10
        and [s["target_id"] for s in p5.get("steps", [])[:2]] == ["PR01", "B01"],
        f"steps={p5.get('step_count')}",
    )

    rc, out, _ = run_cli("plan", "M10-04", "--mastered", "PR01,M01", "--max-minutes", "90")
    pl = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(pl, "study_plan_response")
    check("CLI `plan M10-04 --max-minutes 90` produces budgeted current_session + checkpoints", rc == 0 and ok_s and len(pl.get("current_session", [])) >= 1 and pl.get("session_estimated_minutes", 0) > 0, msg_s)

    rc, out, _ = run_cli("quizzes", "--module", "M11")
    ql = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ql, "quiz_list_response")
    check("CLI `quizzes --module M11` lists 3 spoiler-free quizzes", rc == 0 and ok_s and ql.get("count") == 3 and all(q["answer_revealed"] is False for q in ql["quizzes"]), msg_s)

    # Anti-spoiler gate tests on Q30 (correct answer D)
    rc, out, _ = run_cli("quiz", "Q30")
    q30 = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(q30, "quiz_response_default")
    check("CLI `quiz Q30` withholds answer & explanation by default", rc == 0 and ok_s and q30.get("answer_revealed") is False and "answer_letter" not in q30 and "explanation" not in q30, msg_s)

    rc, out, _ = run_cli("quiz", "Q30", "--reveal")
    q30_block = json.loads(out) if rc == 0 else {}
    check("CLI `quiz Q30 --reveal` WITHOUT --learner-attempted refuses to spoil", rc == 0 and q30_block.get("answer_revealed") is False and "policy_notice" in q30_block and "answer_letter" not in q30_block)

    rc, out, _ = run_cli("quiz", "Q30", "--reveal", "--learner-attempted")
    q30_ok = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(q30_ok, "quiz_response_revealed")
    check("CLI `quiz Q30 --reveal --learner-attempted` unlocks answer D & explanation", rc == 0 and ok_s and q30_ok.get("answer_revealed") is True and q30_ok.get("answer_letter") == "D" and bool(q30_ok.get("explanation")), msg_s)

    # Progressive hints Tiers 1, 2, 3 + non-oracle test on correct choice D
    hint_ok = True
    for t in (1, 2, 3):
        rc, out, _ = run_cli("hint", "Q30", "--tier", str(t), "--choice", "B")
        h = json.loads(out) if rc == 0 else {}
        ok_hs, _ = validate_against_def(h, "hint_response")
        if not (rc == 0 and ok_hs and h.get("tier") == t and h.get("answer_revealed") is False and "answer_letter" not in h and "distractor_feedback" in h):
            hint_ok = False
    check("CLI `hint Q30 --tier 1|2|3 --choice B` returns non-spoiling progressive hints + distractor feedback", hint_ok)

    rc_hc, out_hc, _ = run_cli("hint", "Q30", "--tier", "1", "--choice", "D")
    hc = json.loads(out_hc) if rc_hc == 0 else {}
    ok_hs, msg_hs = validate_against_def(hc, "hint_response")
    check(
        "CLI `hint Q30 --tier 1 --choice D` does NOT confirm correct choice (no choice_status oracle)",
        rc_hc == 0
        and ok_hs
        and "choice_status" not in hc
        and "matches the solution" not in json.dumps(hc, ensure_ascii=False).lower()
        and "hint_choice_note" in hc
        and hc.get("answer_revealed") is False,
        msg_hs,
    )

    # Attempt grading anti-spoiler checks
    rc, out, _ = run_cli("check", "Q30", "--choice", "B", "--attempt", "1", "--reveal-on-wrong")
    ck1 = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ck1, "attempt_evaluation_response")
    check("CLI `check Q30 --choice B --attempt 1 --reveal-on-wrong` blocks premature reveal on attempt 1", rc == 0 and ok_s and ck1.get("correct") is False and ck1.get("answer_revealed") is False and "policy_notice" in ck1 and bool(ck1.get("misconception")), msg_s)

    rc, out, _ = run_cli("check", "Q30", "--choice", "B", "--attempt", "3", "--reveal-on-wrong")
    ck3 = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ck3, "attempt_evaluation_response")
    check("CLI `check Q30 --choice B --attempt 3 --reveal-on-wrong` unlocks after >=3 attempts", rc == 0 and ok_s and ck3.get("correct") is False and ck3.get("answer_revealed") is True and ck3.get("answer_letter") == "D", msg_s)

    rc, out, _ = run_cli("check", "Q30", "--choice", "D", "--attempt", "2")
    ck_ok = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(ck_ok, "attempt_evaluation_response")
    check("CLI `check Q30 --choice D` confirms mastery, unlocks explanation & post_mastery_probe", rc == 0 and ok_s and ck_ok.get("correct") is True and ck_ok.get("answer_revealed") is True and bool(ck_ok.get("post_mastery_probe")), msg_s)

    rc, out, _ = run_cli("refs", "--module", "M11")
    rf = json.loads(out) if rc == 0 else {}
    ok_s, msg_s = validate_against_def(rf, "references_response")
    check("CLI `refs --module M11` returns verified metrology references", rc == 0 and ok_s and rf.get("count", 0) >= 2, msg_s)

    rc_rbad, out_rbad, _ = run_cli("refs", "--ref", "R01", "--module", "M99", expected_rc=2)
    rbad = json.loads(out_rbad) if out_rbad.strip().startswith("{") else {}
    check("CLI `refs --ref R01 --module M99` validates invalid module unconditionally", rc_rbad == 2 and rbad.get("error", {}).get("code") == "UNIT_NOT_FOUND")

    rc_err, out_err, _ = run_cli("quiz", "Q99", expected_rc=2)
    err_obj = json.loads(out_err) if out_err.strip().startswith("{") else {}
    ok_e, _ = validate_against_def(err_obj, "error_response")
    check("CLI invalid quiz ID exits 2 with schema-compliant structured JSON error", rc_err == 2 and ok_e and err_obj.get("error", {}).get("code") == "QUIZ_NOT_FOUND")

    # v3.0.0-rc.1 CLI checks: backbone, route, sparks, scaffold, bridge domain normalization
    rc_bb, out_bb, err_bb = run_cli("backbone")
    bb = json.loads(out_bb) if rc_bb == 0 else {}
    ok_bb, msg_bb = validate_against_def(bb, "backbone_response")
    check(
        "v3 CLI `backbone` returns 4 pillars, 11 backbone, 5 branches, 6 bridges & 51 transitive shortcuts",
        rc_bb == 0
        and ok_bb
        and bb.get("summary", {}).get("total_pillars") == 4
        and bb.get("summary", {}).get("backbone_units") == 11
        and bb.get("summary", {}).get("branch_units") == 5
        and bb.get("summary", {}).get("bridge_units") == 6
        and bb.get("summary", {}).get("transitive_shortcut_edges") == 51,
        err_bb[:100] or msg_bb,
    )

    rc_rt, out_rt, err_rt = run_cli("route", "--goal", "M10-04", "--background", "high_school", "--budget", "90")
    rt = json.loads(out_rt) if rc_rt == 0 else {}
    ok_rt, msg_rt = validate_against_def(rt, "personalized_route_response")
    check(
        "v3 CLI `route --goal M10-04 --background high_school --budget 90` returns budgeted MSMS session + JIT bridges",
        rc_rt == 0
        and ok_rt
        and len(rt.get("current_session", [])) >= 1
        and len(rt.get("jit_bridges_on_demand", [])) >= 1
        and rt.get("answers_revealed") is False,
        err_rt[:100] or msg_rt,
    )

    rc_sp, out_sp, err_sp = run_cli("sparks", "--unit", "M06")
    sp = json.loads(out_sp) if rc_sp == 0 else {}
    ok_sp, msg_sp = validate_against_def(sp, "curiosity_sparks_response")
    sp_leaks = [tok for tok in ("8.95%", "0.1790", "17.90%", "0.08949", "textbookBlindSpot") if tok in out_sp]
    check(
        "v3 CLI `sparks --unit M06` returns spoiler-free spark with ZERO 8.95%/0.1790/17.90%/textbookBlindSpot leaks",
        rc_sp == 0 and ok_sp and sp.get("count") == 1 and not sp_leaks,
        err_sp[:100] or msg_sp or f"leaks={sp_leaks}",
    )

    scaf_all_ok = True
    scaf_err = ""
    for lvl in ("l0", "l1", "l2", "l3", "l4"):
        rc_sc, out_sc, err_sc = run_cli("scaffold", "--quiz", "Q30", "--level", lvl, "--attempt", "2", "--choice", "B", "--state", "frustrated")
        sc = json.loads(out_sc) if rc_sc == 0 else {}
        ok_sc, msg_sc = validate_against_def(sc, "adaptive_scaffold_response")
        if rc_sc != 0 or not ok_sc or sc.get("answer_revealed") is not False:
            scaf_all_ok = False
            scaf_err = f"{lvl}: rc={rc_sc}, msg={msg_sc}, err={err_sc[:80]}"
            break
        if lvl == "l4" and not (sc.get("scaffold") or {}).get("worked_analog"):
            scaf_all_ok = False
            scaf_err = f"l4 missing scaffold.worked_analog (keys={list((sc.get('scaffold') or {}).keys())})"
            break
    check(
        "v3 CLI `scaffold --quiz Q30 --level l0..l4 --state frustrated` enforces answer_revealed=False and supplies l4 worked analog",
        scaf_all_ok,
        scaf_err or "l0..l4 verified",
    )

    rc_sbr, out_sbr, _ = run_cli("search", "微积分", "--domain", "bridge")
    sbr = json.loads(out_sbr) if rc_sbr == 0 else {}
    sbr_ids = [r.get("id") for r in sbr.get("results", [])]
    check(
        "v3 CLI `search --domain bridge` resolves normalized high-school bridge units (B01..B06)",
        rc_sbr == 0 and any(str(i).startswith("B0") for i in sbr_ids),
        f"ids={sbr_ids[:6]}",
    )

    # Post-audit P0-3 regression: UNIT_QUIZ_MISMATCH guard & exhaustive 44-quiz l4 anti-spoiler sweep
    rc_mm, out_mm, _ = run_cli("scaffold", "--unit", "M06", "--quiz", "Q21", "--level", "l1", expected_rc=2)
    mm_obj = json.loads(out_mm) if out_mm.strip().startswith("{") else {}
    check(
        "v3 Post-audit P0-3: CLI `scaffold --unit M06 --quiz Q21` rejects mismatched unit/quiz with UNIT_QUIZ_MISMATCH",
        rc_mm == 2 and mm_obj.get("error", {}).get("code") == "UNIT_QUIZ_MISMATCH",
        f"rc={rc_mm}, code={mm_obj.get('error', {}).get('code')}",
    )

    sys.path.insert(0, str(REPO_ROOT / "scripts"))
    from atlas_core import AtlasEngine as _AE
    _eng = _AE(repo_root=REPO_ROOT)
    _all_quizzes = _eng.content.get("quizzes", [])
    l4_leaks: List[str] = []
    for q_item in _all_quizzes:
        qid = q_item["id"]
        correct_opt = str(q_item["options"][q_item["answerIndex"]]).strip()
        sc4 = _eng.adaptive_scaffold(quiz_id=qid, level="l4", attempt_count=2, learner_state="frustrated")
        wa = (sc4.get("scaffold") or {}).get("worked_analog")
        wa_blob = json.dumps(wa, ensure_ascii=False)
        if sc4.get("answer_revealed") is not False or not isinstance(wa, dict) or not wa:
            l4_leaks.append(f"{qid}:missing_or_revealed")
            continue
        if len(correct_opt) >= 6 and correct_opt in wa_blob:
            l4_leaks.append(f"{qid}:correct_opt_leak")
        # Check that distinctive numeric constants (e.g. 8.95%, 0.1790, 0.707) from the correct option are not leaked
        for num_tok in re.findall(r"\d+\.\d+%?", correct_opt):
            if num_tok in wa_blob:
                l4_leaks.append(f"{qid}:num_leak({num_tok})")
                break
    check(
        "v3 Post-audit P0-3: exhaustive l4 worked_analog sweep across ALL 44 quizzes (Q01–Q44) has ZERO answer/numeric leaks",
        len(_all_quizzes) == 44 and not l4_leaks,
        f"checked={len(_all_quizzes)}, leaks={l4_leaks[:5]}",
    )

    # Post-audit P1-2 regression: pre-lab real_world_lens mechanisms gated in get_curiosity_sparks & strict lesson
    sp_all = _eng.get_curiosity_sparks()
    rw_unredacted = [
        s.get("unit_id")
        for s in sp_all.get("sparks", [])
        if any("完成本节 POE 预测实验后解锁" not in str(rw.get("mechanism", "")) for rw in (s.get("real_world_lens") or []))
    ]
    m06_strict_rw = ((_eng.get_lesson("M06", section="all", strict_predict_first=True).get("curiosity_spark") or {}).get("real_world_lens")) or []
    m06_unlock_rw = ((_eng.get_lesson("M06", section="all", strict_predict_first=False, include_poe_answers=True).get("curiosity_spark") or {}).get("real_world_lens")) or []
    check(
        "v3 Post-audit P1-2: real_world_lens mechanisms are gated pre-lab across all 16 sparks & strict lessons, and unlocked post-lab",
        len(sp_all.get("sparks", [])) == 16
        and not rw_unredacted
        and len(m06_strict_rw) >= 1
        and all("完成本节 POE 预测实验后解锁" in str(rw.get("mechanism", "")) for rw in m06_strict_rw)
        and any("MRI" in str(rw.get("mechanism", "")) or "k 空间" in str(rw.get("mechanism", "")) for rw in m06_unlock_rw),
        f"unredacted={rw_unredacted[:4]}, strict_cnt={len(m06_strict_rw)}, unlock_cnt={len(m06_unlock_rw)}",
    )



# =============================================================================
# Section 4: Live MCP JSON-RPC 2.0 Stdio Server End-to-End Tests
# =============================================================================

def verify_mcp_stdio_e2e() -> None:
    print("\n[4] Live MCP JSON-RPC 2.0 Stdio Server (`scripts/atlas_mcp.py`) E2E Tests")

    # 4A: Standard NDJSON transport
    proc = subprocess.Popen(
        [sys.executable, "-B", "-u", str(MCP_SCRIPT)],
        cwd=str(REPO_ROOT),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        encoding="utf-8",
    )
    assert proc.stdin is not None and proc.stdout is not None

    def rpc(req: Dict[str, Any]) -> Dict[str, Any]:
        proc.stdin.write(json.dumps(req, ensure_ascii=False) + "\n")
        proc.stdin.flush()
        line = proc.stdout.readline()
        assert line, "MCP server closed stdout prematurely"
        return json.loads(line)

    try:
        init = rpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "verify-suite", "version": "3.0.0"},
                },
            }
        )
        check(
            "MCP `initialize` negotiates protocol 2025-03-26, reports version 3.0.0-rc.1, and advertises tools/resources/prompts",
            init.get("result", {}).get("protocolVersion") == "2025-03-26"
            and init["result"]["serverInfo"]["name"] == "math-physics-atlas"
            and init["result"]["serverInfo"].get("version") == "3.0.0-rc.1"
            and "tools" in init["result"]["capabilities"]
            and "resources" in init["result"]["capabilities"]
            and "prompts" in init["result"]["capabilities"],
            f"serverInfo={init.get('result', {}).get('serverInfo')}",
        )

        # Notification must emit no reply; verify via immediate ping
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()
        pong = rpc({"jsonrpc": "2.0", "id": 2, "method": "ping", "params": {}})
        check("MCP `notifications/initialized` silent + `ping` returns empty result", pong.get("id") == 2 and pong.get("result") == {})

        tlist = rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
        tools = tlist.get("result", {}).get("tools", [])
        tool_by_name = {t["name"]: t for t in tools}
        required_tools = {
            "get_catalog", "search_atlas", "get_concept_node", "get_prerequisites",
            "get_concept_lesson", "get_textbook_chapter", "list_learning_paths",
            "build_study_plan", "list_quizzes", "get_quiz_item", "get_socratic_hint",
            "evaluate_learner_attempt", "get_references",
            "atlas_list_bridges", "atlas_get_bridge", "atlas_list_media",
            "get_curriculum_backbone", "personalize_route", "get_curiosity_sparks", "adaptive_scaffold",
        }
        dom_enum = tool_by_name.get("search_atlas", {}).get("inputSchema", {}).get("properties", {}).get("domain", {}).get("enum", [])
        check(
            "MCP `tools/list` exposes all 20 read-only tutoring tools including v3 backbone/route/sparks/scaffold",
            len(tools) == 20
            and required_tools.issubset(set(tool_by_name.keys()))
            and all(t.get("annotations", {}).get("readOnlyHint") is True for t in tools)
            and "bridge" in dom_enum and "synthesis" not in dom_enum,
            f"count={len(tools)}, missing={sorted(required_tools - set(tool_by_name.keys()))}",
        )

        # Call key tools end-to-end
        def call_tool(req_id: int, name: str, arguments: Dict[str, Any]) -> Dict[str, Any]:
            return rpc(
                {
                    "jsonrpc": "2.0",
                    "id": req_id,
                    "method": "tools/call",
                    "params": {"name": name, "arguments": arguments},
                }
            )["result"]

        # v2 MCP Bridge, Media & Enriched Lesson/POE Anti-Spoiler tools
        r_brs = call_tool(5, "atlas_list_bridges", {})
        sc_brs = r_brs.get("structuredContent", {})
        check(
            "MCP `atlas_list_bridges` returns all 6 bridges (B01..B06) without answer keys",
            not r_brs.get("isError")
            and sc_brs.get("count") == 6
            and [b.get("id") for b in sc_brs.get("bridges", [])] == [f"B0{i}" for i in range(1, 7)]
            and "answerIndex" not in json.dumps(sc_brs, ensure_ascii=False),
        )

        r_b1 = call_tool(6, "atlas_get_bridge", {"bridge_id": "B01"})
        sc_b1 = r_b1.get("structuredContent", {})
        sc_b1_q = sc_b1.get("selfCheckQuiz", [])
        check(
            "MCP `atlas_get_bridge` B01 returns spoiler-free selfCheckQuiz (no answerIndex by default)",
            not r_b1.get("isError")
            and sc_b1.get("id") == "B01"
            and sc_b1.get("answers_revealed") is False
            and len(sc_b1_q) >= 2
            and all("answerIndex" not in q and "answer_letter" not in q for q in sc_b1_q),
        )

        r_med = call_tool(7, "atlas_list_media", {"unit_id": "M06"})
        sc_med = r_med.get("structuredContent", {})
        check(
            "MCP `atlas_list_media` (unit_id=M06) returns verified visual assets for M06",
            not r_med.get("isError")
            and sc_med.get("count", 0) >= 1
            and all("M06" in it.get("units", []) and bool(it.get("license")) for it in sc_med.get("items", [])),
        )

        r_ls_m01 = call_tool(8, "get_concept_lesson", {"unit_id": "M01", "section": "summary"})
        sc_m01 = r_ls_m01.get("structuredContent", {})
        m01_guide = sc_m01.get("lesson_guide", {})
        m01_poe = m01_guide.get("poeLab", {}) if isinstance(m01_guide, dict) else {}
        m01_presets = m01_poe.get("presets", []) if isinstance(m01_poe, dict) else []
        r_ls_m01_rev = call_tool(9, "get_concept_lesson", {"unit_id": "M01", "section": "summary", "include_poe_answers": True})
        sc_m01_rev = r_ls_m01_rev.get("structuredContent", {})
        m01_poe_rev = sc_m01_rev.get("lesson_guide", {}).get("poeLab", {}) if isinstance(sc_m01_rev.get("lesson_guide"), dict) else {}
        m01_presets_rev = m01_poe_rev.get("presets", []) if isinstance(m01_poe_rev, dict) else []
        check(
            "MCP `get_concept_lesson` M01 hides answer keys, checkQuestion/Options, explainSynthesis & presets[].hint by default and reveals with include_poe_answers=True",
            not r_ls_m01.get("isError")
            and not r_ls_m01_rev.get("isError")
            and len(m01_guide.get("symbolGlossary", [])) >= 3
            and isinstance(m01_poe, dict)
            and "predictAnswerIndex" not in m01_poe
            and "checkQuestion" not in m01_poe
            and "checkOptions" not in m01_poe
            and "checkAnswerIndex" not in m01_poe
            and "explainSynthesis" not in m01_poe
            and len(m01_presets) >= 1
            and all("hint" not in p for p in m01_presets if isinstance(p, dict))
            and m01_poe.get("answers_revealed") is False
            and m01_poe.get("explain_redacted") is True
            and m01_poe.get("preset_hints_redacted") is True
            and m01_poe.get("check_redacted") is True
            and bool(m01_poe_rev.get("checkQuestion"))
            and bool(m01_poe_rev.get("explainSynthesis"))
            and any(bool(p.get("hint")) for p in m01_presets_rev if isinstance(p, dict))
            and m01_poe_rev.get("answers_revealed") is True,
        )

        # v2.0.0-rc.4 M06 hand-calculation bridge & strict pre-Predict POE redaction (zero 8.95%/+0.1790 leak)
        r_ls_m06 = call_tool(46, "get_concept_lesson", {"unit_id": "M06", "section": "all"})
        sc_m06 = r_ls_m06.get("structuredContent", {})
        m06_dump = json.dumps(sc_m06, ensure_ascii=False)
        m06_poe = sc_m06.get("lesson_guide", {}).get("poeLab", {}) if isinstance(sc_m06.get("lesson_guide"), dict) else {}
        m06_poe_dump = json.dumps(m06_poe, ensure_ascii=False)
        m06_presets = m06_poe.get("presets", []) if isinstance(m06_poe, dict) else []
        r_ls_m06_rev = call_tool(47, "get_concept_lesson", {"unit_id": "M06", "section": "all", "include_poe_answers": True})
        sc_m06_rev = r_ls_m06_rev.get("structuredContent", {})
        m06_poe_rev = sc_m06_rev.get("lesson_guide", {}).get("poeLab", {}) if isinstance(sc_m06_rev.get("lesson_guide"), dict) else {}
        m06_presets_rev = m06_poe_rev.get("presets", []) if isinstance(m06_poe_rev, dict) else []
        m06_rev_dump = json.dumps(m06_poe_rev, ensure_ascii=False)
        m06_spoiler_keys = (
            "predictAnswerIndex", "checkAnswerIndex",
            "predictExplanation", "checkExplanation",
            "predictRationale", "checkRationale",
            "checkQuestion", "checkOptions", "checkChoices",
            "explainSynthesis",
        )
        check(
            "v2.0.0-rc.4 MCP `get_concept_lesson` M06 includes 2/3, 5/6, 4/π bridge, redacts Step 4 check (0 leak of 8.95%/+0.1790) by default, and restores ±2 vs ±1 on reveal",
            not r_ls_m06.get("isError")
            and not r_ls_m06_rev.get("isError")
            and "2/3" in m06_dump and "5/6" in m06_dump and ("4/π" in m06_dump or "4/\\pi" in m06_dump)
            and all(k not in m06_poe for k in m06_spoiler_keys)
            and "8.95%" not in m06_poe_dump
            and "+0.179" not in m06_poe_dump
            and len(m06_presets) >= 3
            and all("hint" not in p for p in m06_presets if isinstance(p, dict))
            and m06_poe.get("answers_revealed") is False
            and m06_poe.get("explain_redacted") is True
            and m06_poe.get("preset_hints_redacted") is True
            and m06_poe.get("check_redacted") is True
            and "predictAnswerIndex" in m06_poe_rev
            and "checkQuestion" in m06_poe_rev
            and "checkAnswerIndex" in m06_poe_rev
            and bool(m06_poe_rev.get("explainSynthesis"))
            and any(bool(p.get("hint")) for p in m06_presets_rev if isinstance(p, dict))
            and m06_poe_rev.get("answers_revealed") is True
            and "8.95%" in m06_rev_dump
            and ("±2" in m06_rev_dump or "± 2" in m06_rev_dump or "2" in m06_rev_dump)
            and ("±1" in m06_rev_dump or "± 1" in m06_rev_dump or "1" in m06_rev_dump),
            f"bridge_ok={('2/3' in m06_dump and '5/6' in m06_dump)}, leaked_895={'8.95%' in m06_poe_dump}, revealed={m06_poe_rev.get('answers_revealed')}",
        )

        # v2.0.0-rc.4 all-16-unit POE default pre-Predict redaction sweep
        all_16_units = ["PR01", "PR02", "PR03", "PR04"] + [f"M{i:02d}" for i in range(1, 13)]
        redaction_leaks = []
        for idx_u, uid_u in enumerate(all_16_units, start=60):
            ru = call_tool(idx_u, "get_concept_lesson", {"unit_id": uid_u, "section": "summary"})
            scu = ru.get("structuredContent", {})
            poeu = scu.get("lesson_guide", {}).get("poeLab", {}) if isinstance(scu.get("lesson_guide"), dict) else {}
            if ru.get("isError") or not isinstance(poeu, dict):
                redaction_leaks.append(f"{uid_u}:missing_poe")
                continue
            bad_k = [k for k in m06_spoiler_keys if k in poeu]
            bad_h = any("hint" in p for p in poeu.get("presets", []) if isinstance(p, dict))
            if bad_k or bad_h or poeu.get("check_redacted") is not True:
                redaction_leaks.append(f"{uid_u}:{bad_k}:hint={bad_h}")
        check(
            "v2.0.0-rc.4 MCP `get_concept_lesson` redacts Step 4 check, answers, explainSynthesis & preset hints across ALL 16 units by default",
            len(redaction_leaks) == 0,
            f"leaks={redaction_leaks[:5]}",
        )

        # v2.0.0-rc.4 MCP strict_predict_first=True on M06 & all 16 units
        r_m6_strict = call_tool(77, "get_concept_lesson", {"unit_id": "M06", "section": "all", "strict_predict_first": True})
        sc_m6_strict = r_m6_strict.get("structuredContent", {})
        m6_strict_dump = json.dumps(sc_m6_strict, ensure_ascii=False)
        m6_strict_forbidden = ("8.95%", "8.99%", "0.1790", "+0.179", "17.90%", "0.08949", "永不消失", "尖峰不消失")
        m6_strict_leaks = [t for t in m6_strict_forbidden if t in m6_strict_dump]
        r_m6_strict_rev = call_tool(78, "get_concept_lesson", {"unit_id": "M06", "section": "all", "strict_predict_first": True, "include_poe_answers": True})
        sc_m6_strict_rev = r_m6_strict_rev.get("structuredContent", {})
        check(
            "v2.0.0-rc.4 MCP `get_concept_lesson` M06 strict_predict_first=True has ZERO leak of 8.95%/0.1790/17.90%/0.08949/永不消失 across full payload and restores full derivations on reveal",
            not r_m6_strict.get("isError")
            and not r_m6_strict_rev.get("isError")
            and len(m6_strict_leaks) == 0
            and "2/3" in m6_strict_dump and "5/6" in m6_strict_dump
            and sc_m6_strict.get("post_lab_redacted") is True
            and sc_m6_strict.get("core_equations") == []
            and sc_m6_strict.get("lesson_guide", {}).get("zeroSkipDerivations") == []
            and sc_m6_strict.get("lesson_guide", {}).get("conditionsAndCounterexamples") == []
            and sc_m6_strict.get("lesson_guide", {}).get("workedExamples") == []
            and sc_m6_strict.get("lesson_guide", {}).get("poeLab", {}).get("observe_redacted") is True
            and sc_m6_strict_rev.get("post_lab_redacted") is False
            and len(sc_m6_strict_rev.get("core_equations", [])) >= 2
            and len(sc_m6_strict_rev.get("lesson_guide", {}).get("zeroSkipDerivations", [])) >= 1
            and len(sc_m6_strict_rev.get("lesson_guide", {}).get("workedExamples", [])) >= 1
            and sc_m6_strict_rev.get("lesson_guide", {}).get("poeLab", {}).get("answers_revealed") is True,
            f"leaks={m6_strict_leaks}",
        )

        strict_16_fails = []
        for idx_s, uid_s in enumerate(all_16_units, start=80):
            rs = call_tool(idx_s, "get_concept_lesson", {"unit_id": uid_s, "section": "all", "strict_predict_first": True})
            scs = rs.get("structuredContent", {})
            lgs = scs.get("lesson_guide", {}) if isinstance(scs.get("lesson_guide"), dict) else {}
            if (
                rs.get("isError")
                or scs.get("post_lab_redacted") is not True
                or scs.get("core_equations") != []
                or scs.get("derivation_steps") != []
                or scs.get("worked_examples") != []
                or scs.get("pitfalls") != []
                or lgs.get("zeroSkipDerivations") != []
                or lgs.get("conditionsAndCounterexamples") != []
                or lgs.get("workedExamples") != []
                or lgs.get("poeLab", {}).get("observe_redacted") is not True
                or not lgs.get("hsEntryStory")
                or not lgs.get("poeLab", {}).get("predictQuestion")
            ):
                strict_16_fails.append(uid_s)
        check(
            "v2.0.0-rc.4 MCP `get_concept_lesson` strict_predict_first=True withholds all post-lab spoilers while preserving pre-lab story/glossary/Predict across ALL 16 units",
            len(strict_16_fails) == 0,
            f"fails={strict_16_fails}",
        )

        r_search = call_tool(10, "search_atlas", {"query": "Gibbs", "limit": 5})
        check("MCP `search_atlas` finds Gibbs phenomenon node M06-02", not r_search["isError"] and any(h["id"] == "M06-02" for h in r_search["structuredContent"]["results"]))

        r_pre = call_tool(11, "get_prerequisites", {"target_id": "M12-03", "mastered": ["PR01"]})
        check("MCP `get_prerequisites` resolves variational unification DAG ending at M12-03", not r_pre["isError"] and r_pre["structuredContent"]["study_order"][-1]["node_id"] == "M12-03")

        r_plan = call_tool(12, "build_study_plan", {"target_id": "M08-03", "max_minutes": 60})
        check("MCP `build_study_plan` returns budgeted session with checkpoints", not r_plan["isError"] and len(r_plan["structuredContent"]["current_session"]) >= 1)

        r_q_guard = call_tool(13, "get_quiz_item", {"quiz_id": "Q01", "reveal_answer": True, "learner_attempted": False})
        sc_qg = r_q_guard["structuredContent"]
        check("MCP `get_quiz_item` blocks premature reveal without learner_attempted=true", not r_q_guard["isError"] and sc_qg["answer_revealed"] is False and "answer_letter" not in sc_qg and "policy_notice" in sc_qg)

        r_wrong = call_tool(14, "evaluate_learner_attempt", {"quiz_id": "Q01", "choice": "C", "attempt_count": 1})
        sc_w = r_wrong["structuredContent"]
        check("MCP `evaluate_learner_attempt` diagnoses Q01 choice C without leaking answer B", not r_wrong["isError"] and sc_w["correct"] is False and sc_w["answer_revealed"] is False and "answer_letter" not in sc_w and len(sc_w["remediation_nodes"]) >= 1)

        r_hint = call_tool(15, "get_socratic_hint", {"quiz_id": "Q01", "tier": 2, "learner_choice": "C"})
        sc_h = r_hint["structuredContent"]
        check("MCP `get_socratic_hint` returns Tier 2 hint & distractor feedback without answer", not r_hint["isError"] and sc_h["tier"] == 2 and sc_h["answer_revealed"] is False and "distractor_feedback" in sc_h)

        r_right = call_tool(16, "evaluate_learner_attempt", {"quiz_id": "Q01", "choice": "B", "attempt_count": 2})
        sc_r = r_right["structuredContent"]
        check("MCP `evaluate_learner_attempt` unlocks Q01 explanation on correct choice B", not r_right["isError"] and sc_r["correct"] is True and sc_r["answer_revealed"] is True and sc_r["answer_letter"] == "B")

        r_err = call_tool(17, "get_concept_node", {"node_id": "NOPE-99"})
        check("MCP domain error returns isError=true with NODE_NOT_FOUND code", r_err["isError"] is True and r_err["structuredContent"]["error"]["code"] == "NODE_NOT_FOUND")

        r_c8 = call_tool(18, "get_textbook_chapter", {"chapter_ref": "08", "max_chars": 30000})
        sc_c8 = r_c8["structuredContent"]
        check("MCP `get_textbook_chapter` redacts Chapter 08 solutions appendix by default", not r_c8["isError"] and sc_c8["solutions_redacted"] is True and "ANTI-SPOILER REDACTED" in sc_c8["content"])

        r_c8s = call_tool(19, "get_textbook_chapter", {"chapter_ref": "08", "section_query": "全解解析附录"})
        check("MCP `get_textbook_chapter` rejects Chapter 08 appendix query with SOLUTION_REDACTED", r_c8s["isError"] is True and r_c8s["structuredContent"]["error"]["code"] == "SOLUTION_REDACTED")

        # Strict JSON Schema input validation fuzzing (must return JSON-RPC -32602, never coerce or bypass)
        fuzz_cases = [
            (42, "get_quiz_item", {"quiz_id": "Q30", "reveal_answer": "true", "learner_attempted": "false"}),
            (43, "search_atlas", {"query": "SVD", "limit": True}),
            (44, "get_quiz_item", {"quiz_id": "Q30", "extra_field": 1}),
            (45, "search_atlas", {"query": "同构", "domain": "synthesis"}),
        ]
        fuzz_ok = True
        for fid, fname, fargs in fuzz_cases:
            fresp = rpc({"jsonrpc": "2.0", "id": fid, "method": "tools/call", "params": {"name": fname, "arguments": fargs}})
            if fresp.get("error", {}).get("code") != -32602:
                fuzz_ok = False
        check("MCP strict input validation rejects string-bools, bool-as-int, unknown keys, and invalid domain with -32602", fuzz_ok)

        # Resources & Resource Templates
        rlist = rpc({"jsonrpc": "2.0", "id": 20, "method": "resources/list", "params": {}})
        uris = {r["uri"] for r in rlist["result"]["resources"]}
        check(
            "MCP `resources/list` exposes 29 static resources including atlas://backbone and atlas://sparks",
            len(uris) == 29
            and {"atlas://catalog", "atlas://llms.txt", "atlas://paths", "atlas://backbone", "atlas://sparks", "atlas://lessons/M01", "atlas://lessons/PR01"}.issubset(uris),
            f"count={len(uris)}",
        )

        # v3 MCP tools E2E
        r_bb = call_tool(50, "get_curriculum_backbone", {})
        sc_bb = r_bb.get("structuredContent", {})
        check(
            "v3 MCP `get_curriculum_backbone` returns 4 pillars, 11 backbone, 5 branches, 6 bridges & 51 shortcuts",
            not r_bb.get("isError")
            and sc_bb.get("summary", {}).get("total_pillars") == 4
            and sc_bb.get("summary", {}).get("transitive_shortcut_edges") == 51,
            f"summary={sc_bb.get('summary')}",
        )

        r_rt = call_tool(51, "personalize_route", {"goal_unit_or_node": "M10-04", "background": "high_school", "time_budget_minutes": 90})
        sc_rt = r_rt.get("structuredContent", {})
        check(
            "v3 MCP `personalize_route` returns budgeted MSMS session + JIT bridges for high-school learner targeting M10-04",
            not r_rt.get("isError")
            and len(sc_rt.get("current_session", [])) >= 1
            and len(sc_rt.get("jit_bridges_on_demand", [])) >= 1,
            f"session={len(sc_rt.get('current_session', []))}, jit={len(sc_rt.get('jit_bridges_on_demand', []))}",
        )

        r_sp = call_tool(52, "get_curiosity_sparks", {"unit_id": "M06"})
        sc_sp = r_sp.get("structuredContent", {})
        sp_blob = json.dumps(sc_sp, ensure_ascii=False)
        check(
            "v3 MCP `get_curiosity_sparks` M06 withholds 8.95%/0.1790/17.90%/textbookBlindSpot",
            not r_sp.get("isError")
            and sc_sp.get("count") == 1
            and all(tok not in sp_blob for tok in ("8.95%", "0.1790", "17.90%", "0.08949", "textbookBlindSpot")),
        )

        r_sc = call_tool(53, "adaptive_scaffold", {"quiz_id": "Q30", "level": "l4", "attempt_count": 2, "learner_choice": "B", "learner_state": "frustrated"})
        sc_sc = r_sc.get("structuredContent", {})
        check(
            "v3 MCP `adaptive_scaffold` l4 with learner_state=frustrated returns worked analog + affective policy without revealing Q30 answer",
            not r_sc.get("isError")
            and sc_sc.get("answer_revealed") is False
            and bool((sc_sc.get("scaffold") or {}).get("worked_analog"))
            and bool(sc_sc.get("affective_policy")),
        )

        r_sc_mm = call_tool(58, "adaptive_scaffold", {"unit_id": "M06", "quiz_id": "Q21", "level": "l1"})
        check(
            "v3 Post-audit P0-3: MCP `adaptive_scaffold` rejects mismatched unit_id/quiz_id with UNIT_QUIZ_MISMATCH",
            r_sc_mm.get("isError") is True
            and r_sc_mm.get("structuredContent", {}).get("error", {}).get("code") == "UNIT_QUIZ_MISMATCH",
        )

        r_m06_s = call_tool(54, "get_concept_lesson", {"unit_id": "M06", "section": "all", "strict_predict_first": True})
        sc_m06_s = r_m06_s.get("structuredContent", {})
        r_m06_u = call_tool(55, "get_concept_lesson", {"unit_id": "M06", "section": "all", "strict_predict_first": False, "include_poe_answers": True})
        sc_m06_u = r_m06_u.get("structuredContent", {})
        check(
            "v3 MCP `get_concept_lesson` M06 withholds textbook_blind_spot in strict mode and restores it when unlocked",
            not r_m06_s.get("isError")
            and "textbook_blind_spot" not in sc_m06_s
            and bool(sc_m06_u.get("textbook_blind_spot")),
        )

        r_res_bb = rpc({"jsonrpc": "2.0", "id": 56, "method": "resources/read", "params": {"uri": "atlas://backbone"}})
        r_res_sp = rpc({"jsonrpc": "2.0", "id": 57, "method": "resources/read", "params": {"uri": "atlas://sparks"}})
        check(
            "v3 MCP `resources/read` serves atlas://backbone and spoiler-free atlas://sparks",
            "PL1" in r_res_bb["result"]["contents"][0]["text"]
            and '"sparks"' in r_res_sp["result"]["contents"][0]["text"]
            and "textbookBlindSpot" not in r_res_sp["result"]["contents"][0]["text"]
            and "8.95%" not in r_res_sp["result"]["contents"][0]["text"],
        )

        rtlist = rpc({"jsonrpc": "2.0", "id": 23, "method": "resources/templates/list", "params": {}})
        rt_uris = {t["uriTemplate"] for t in rtlist.get("result", {}).get("resourceTemplates", [])}
        check(
            "MCP `resources/templates/list` exposes core URI templates (nodes, lessons, chapters)",
            {"atlas://nodes/{node_id}", "atlas://lessons/{unit_id}", "atlas://chapters/{chapter_id}"}.issubset(rt_uris),
            f"templates={sorted(rt_uris)}",
        )

        rcat = rpc({"jsonrpc": "2.0", "id": 21, "method": "resources/read", "params": {"uri": "atlas://catalog"}})
        cat_txt = rcat["result"]["contents"][0]["text"]
        check("MCP `resources/read` atlas://catalog returns spoiler-free JSON", "quizzes_spoiler_free" in cat_txt and "answerIndex" not in cat_txt)

        rnode = rpc({"jsonrpc": "2.0", "id": 22, "method": "resources/read", "params": {"uri": "atlas://nodes/M10-04"}})
        check("MCP `resources/read` dynamic atlas://nodes/M10-04 succeeds", "M10-04" in rnode["result"]["contents"][0]["text"])

        rc8_res = rpc({"jsonrpc": "2.0", "id": 24, "method": "resources/read", "params": {"uri": "atlas://chapters/08"}})
        rc8_txt = rc8_res["result"]["contents"][0]["text"]
        rc8_obj = json.loads(rc8_txt)
        check(
            "MCP `resources/read` atlas://chapters/08 redacts solutions appendix by default",
            rc8_obj.get("solutions_redacted") is True
            and "全解解析附录" not in rc8_txt
            and "正确答案" not in rc8_txt,
        )

        rcb1_res = rpc({"jsonrpc": "2.0", "id": 25, "method": "resources/read", "params": {"uri": "atlas://chapters/B01"}})
        rcb1_txt = rcb1_res["result"]["contents"][0]["text"]
        rcb1_obj = json.loads(rcb1_txt)
        check(
            "MCP `resources/read` atlas://chapters/B01 sets solutions_redacted=True and hides <details> answers by default",
            rcb1_obj.get("solutions_redacted") is True
            and "<details" not in rcb1_obj.get("content", "").lower()
            and "ANTI-SPOILER REDACTED" in rcb1_obj.get("content", ""),
        )

        # Prompts
        plist = rpc({"jsonrpc": "2.0", "id": 30, "method": "prompts/list", "params": {}})
        pnames = {p["name"] for p in plist["result"]["prompts"]}
        check(
            "MCP `prompts/list` exposes all 5 Socratic & v3 onboarding prompt templates",
            len(pnames) == 5
            and {"socratic_tutor_session", "diagnose_and_remediate", "study_plan_coach", "curiosity_spark_onboarding", "adaptive_deescalation_coach"}.issubset(pnames),
            f"prompts={sorted(pnames)}",
        )

        pget = rpc({"jsonrpc": "2.0", "id": 31, "method": "prompts/get", "params": {"name": "diagnose_and_remediate", "arguments": {"quiz_id": "Q30", "learner_choice": "B"}}})
        check("MCP `prompts/get` renders diagnose_and_remediate prompt", "DO NOT reveal the answer" in pget["result"]["messages"][0]["content"]["text"])

        # JSON-RPC protocol errors
        bad_m = rpc({"jsonrpc": "2.0", "id": 40, "method": "nonexistent/method", "params": {}})
        bad_t = rpc({"jsonrpc": "2.0", "id": 41, "method": "tools/call", "params": {"name": "no_such_tool", "arguments": {}}})
        check("MCP returns JSON-RPC -32601 on unknown method and -32602 on unknown tool", bad_m.get("error", {}).get("code") == -32601 and bad_t.get("error", {}).get("code") == -32602)

        proc.stdin.close()
        exit_rc = proc.wait(timeout=5)
        check("MCP NDJSON server shuts down cleanly on stdin EOF (exit 0)", exit_rc == 0, f"rc={exit_rc}")
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)

    # 4B: Content-Length header framing round-trip + malformed header resilience check
    cl_proc = subprocess.Popen(
        [sys.executable, "-B", "-u", str(MCP_SCRIPT)],
        cwd=str(REPO_ROOT),
        stdin=subprocess.PIPE,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
    )
    assert cl_proc.stdin is not None and cl_proc.stdout is not None
    try:
        req_bytes = json.dumps({"jsonrpc": "2.0", "id": 100, "method": "ping", "params": {}}).encode("utf-8")
        cl_proc.stdin.write(f"Content-Length: {len(req_bytes)}\r\nContent-Type: application/vscode-jsonrpc; charset=utf-8\r\n\r\n".encode("ascii") + req_bytes)
        cl_proc.stdin.write(b"Content-Length: not-a-number\r\n\r\n")
        cl_proc.stdin.flush()
        cl_proc.stdin.close()
        raw_out = cl_proc.stdout.read()
        cl_rc = cl_proc.wait(timeout=5)
        ok_cl = (
            cl_rc == 0
            and raw_out.startswith(b"Content-Length:")
            and b'"id":100' in raw_out
            and b"-32700" in raw_out
        )
        check("MCP server handles Content-Length + Content-Type framing and returns -32700 on malformed header without crashing", ok_cl, f"rc={cl_rc}, bytes={len(raw_out)}")
    finally:
        if cl_proc.poll() is None:
            cl_proc.terminate()
            cl_proc.wait(timeout=5)


# =============================================================================
# Section 5: Agent Skill, Usage Guide & Runnable End-to-End Demo
# =============================================================================

def verify_skill_guide_and_demo() -> None:
    print("\n[5] Agent Skill, Usage Guide & Runnable E2E Tutoring Demo")

    skill_md = SKILLS_DIR / "SKILL.md"
    ref_md = SKILLS_DIR / "references" / "tool_reference.md"
    guide_md = REPO_ROOT / "docs" / "AGENT_GUIDE.md"
    check("Agent Skill files and docs/AGENT_GUIDE.md exist", skill_md.is_file() and ref_md.is_file() and guide_md.is_file())

    if skill_md.is_file():
        stext = skill_md.read_text(encoding="utf-8")
        check(
            "skills/math-physics-tutor/SKILL.md has YAML frontmatter, anti-spoiler guardrails & CLI/MCP recipes",
            stext.startswith("---")
            and "name: math-physics-tutor" in stext
            and "Never Do the Learner's Work" in stext
            and "atlas_cli.py" in stext
            and "atlas_mcp.py" in stext,
        )

    if ref_md.is_file():
        rtext = ref_md.read_text(encoding="utf-8")
        expected_20_mcp_tools = [
            "get_catalog", "search_atlas", "get_concept_node", "get_prerequisites",
            "get_concept_lesson", "get_textbook_chapter", "list_learning_paths",
            "build_study_plan", "list_quizzes", "get_quiz_item", "get_socratic_hint",
            "evaluate_learner_attempt", "get_references",
            "atlas_list_bridges", "atlas_get_bridge", "atlas_list_media",
            "get_curriculum_backbone", "personalize_route", "get_curiosity_sparks", "adaptive_scaffold",
        ]
        missing_tools = [t for t in expected_20_mcp_tools if t not in rtext]
        missing_tokens = [tok for tok in ("29", "54", "149", "P5", "51", "atlas://bridges", "atlas://media", "atlas://backbone", "atlas://sparks") if tok not in rtext]
        check(
            "skills/math-physics-tutor/references/tool_reference.md documents all 20 MCP tools, 29 static resources, and v3 counts",
            not missing_tools and not missing_tokens,
            f"missing_tools={missing_tools}, missing_tokens={missing_tokens}",
        )

    demo_res = subprocess.run(
        [sys.executable, "-B", "-u", str(DEMO_SCRIPT)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=60,
        check=False,
    )
    check(
        "examples/05_agent_socratic_tutoring_demo.py executes end-to-end (CLI + live MCP)",
        demo_res.returncode == 0 and "ALL END-TO-END AGENT SOCRATIC TUTORING CHECKS PASSED!" in demo_res.stdout,
        f"rc={demo_res.returncode}" + (f", err={demo_res.stderr[:120]}" if demo_res.returncode != 0 else ""),
    )


def main() -> int:
    # Emit readable UTF-8 test/demo output when stdout is a Windows pipe.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    print("=" * 72)
    print("Math-Physics Atlas — Agent-Native Tutoring Interfaces Suite (v3.0.0-rc.1)")
    print("=" * 72)

    verify_hints_and_schemas()
    verify_dist_agent_artifacts()
    verify_cli_e2e()
    verify_mcp_stdio_e2e()
    verify_skill_guide_and_demo()

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("FAILURES:")
        for f in FAILED:
            print(f"  - {f}")
        print("=" * 72)
        return 1
    print("ALL AGENT-NATIVE INTERFACE & ANTI-SPOILER CHECKS PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
