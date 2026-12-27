#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Automated End-to-End Verification Suite for Agent-Native Tutoring Interfaces
in `Kralie/Math-Physics-Atlas` (v1.0.0-rc.4).

Zero third-party dependencies (Python 3.9+ standard library only). Verifies:
  1. `data/tutor_hints.json` & JSON Schemas (`schemas/*.schema.json`):
     - Valid JSON for all 3 schema files and `tutor_hints.json`
     - Exact 44/44 quiz parity (`Q01`..`Q44`) with `data/atlas_content.json`
     - Exactly 3 progressive Socratic hint tiers per quiz (132 total)
     - Exactly 3 distractor misconception diagnostics per quiz matching the 3 wrong options (132 total)
     - 100% valid `target_nodes`, `remediation_nodes`, and `review_node` against `knowledge_graph_nodes.csv`
     - Anti-spoiler scan: 0 explicit answer-letter spoilers across all 132 hints
  2. Machine-Readable Build Artifacts (`dist/agent_catalog.json` & `dist/llms.txt`):
     - Exact counts matching source data (4 primers, 12 modules, 48 nodes, 108 edges, 5 paths, 44 quizzes, 14 chapters, 20 refs)
     - ZERO answer keys (`answerIndex`, `answer_index`, `answer_letter`, `explanation`) anywhere in `dist/agent_catalog.json`
     - `dist/llms.txt` contains pedagogical anti-spoiler rules, CLI & MCP commands, and all 16 unit IDs
  3. Structured Agent CLI (`scripts/atlas_cli.py`) Real Subprocess E2E Tests:
     - All 13 subcommands (`catalog`, `search`, `node`, `prereqs`, `lesson`, `chapter`,
       `path`, `plan`, `quizzes`, `quiz`, `hint`, `check`, `refs`) in JSON & Markdown formats
     - Anti-spoiler invariants: default `quiz` hides answer; `quiz --reveal` without
       `--learner-attempted` refuses reveal; `quiz --reveal --learner-attempted` unlocks;
       `hint` Tiers 1..3 never reveal answer; `check` on wrong attempt 1 & 2 hides answer,
       returns misconception + remediation nodes, and only reveals on `attempt >= 3 --reveal-on-wrong`
     - Error handling: unknown node/quiz exits 2 with structured JSON error object
  4. Live MCP JSON-RPC 2.0 Stdio Server (`scripts/atlas_mcp.py`) Real Subprocess E2E Tests:
     - NDJSON transport: `initialize`, `notifications/initialized`, `ping`, `tools/list` (13 tools),
       `tools/call` across core, prerequisite, quiz anti-spoiler, hint, grading, and error cases,
       `resources/list` + `resources/read` (`atlas://catalog`, `atlas://llms.txt`, `atlas://nodes/M10-04`,
       `atlas://lessons/M10`, `atlas://chapters/07`), `prompts/list` + `prompts/get` (all 3 prompts),
       unknown method (`-32601`) and unknown tool (`-32602`), clean EOF shutdown (exit 0)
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
        "schemas/tool_io.schema.json defines contracts for all 13 tools + error & revealed quiz",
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
    check("100% of target_nodes, remediation_nodes, and review_node exist in 48-node graph", not bad_nodes, f"bad={bad_nodes[:5]}")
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
    expected_counts = {
        "primers": 4,
        "modules": 12,
        "nodes": 48,
        "edges": 108,
        "learning_paths": 5,
        "quizzes": 44,
        "hint_profiles": 44,
        "textbook_chapters": 14,
        "verified_references": 20,
    }
    check(
        "dist/agent_catalog.json counts match canonical curriculum dimensions",
        counts == expected_counts,
        f"counts={counts}",
    )

    # Strict anti-spoiler check on dist/agent_catalog.json
    forbidden_keys = {"answerIndex", "answer_index", "answer_letter", "explanation"}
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
        "dist/agent_catalog.json contains ZERO quiz answer keys or explanations (anti-spoiler)",
        len(leaked) == 0 and len(cat.get("quizzes_spoiler_free", [])) == 44,
        f"leaked={leaked[:5]}, quizzes={len(cat.get('quizzes_spoiler_free', []))}",
    )

    llms_text = llms_path.read_text(encoding="utf-8")
    missing_units = [u for u in [f"PR0{i}" for i in range(1, 5)] + [f"M{i:02d}" for i in range(1, 13)] if u not in llms_text]
    check(
        "dist/llms.txt includes anti-spoiler policy, CLI/MCP commands, and all 16 units",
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
    check("CLI `catalog` returns valid schema-compliant JSON with 48 nodes & 44 quizzes", rc == 0 and ok_s and cat.get("counts", {}).get("nodes") == 48 and cat.get("counts", {}).get("quizzes") == 44, err[:100] or msg_s)

    rc_post, out_post, _ = run_cli("catalog", "--repo-root", str(REPO_ROOT), "--compact")
    check("CLI accepts `--repo-root` and `--compact` after subcommand", rc_post == 0 and "\n" not in out_post.strip())

    rc_md, out_md, _ = run_cli("--format", "md", "catalog")
    check("CLI `--format md catalog` renders Markdown summary", rc_md == 0 and "# " in out_md and "M01" in out_md)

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
                    "clientInfo": {"name": "verify-suite", "version": "1.0.0"},
                },
            }
        )
        check(
            "MCP `initialize` negotiates protocol 2025-03-26 and advertises tools/resources/prompts",
            init.get("result", {}).get("protocolVersion") == "2025-03-26"
            and init["result"]["serverInfo"]["name"] == "math-physics-atlas"
            and "tools" in init["result"]["capabilities"]
            and "resources" in init["result"]["capabilities"]
            and "prompts" in init["result"]["capabilities"],
        )

        # Notification must emit no reply; verify via immediate ping
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()
        pong = rpc({"jsonrpc": "2.0", "id": 2, "method": "ping", "params": {}})
        check("MCP `notifications/initialized` silent + `ping` returns empty result", pong.get("id") == 2 and pong.get("result") == {})

        tlist = rpc({"jsonrpc": "2.0", "id": 3, "method": "tools/list", "params": {}})
        tools = tlist.get("result", {}).get("tools", [])
        tool_by_name = {t["name"]: t for t in tools}
        expected_tools = {
            "get_catalog", "search_atlas", "get_concept_node", "get_prerequisites",
            "get_concept_lesson", "get_textbook_chapter", "list_learning_paths",
            "build_study_plan", "list_quizzes", "get_quiz_item", "get_socratic_hint",
            "evaluate_learner_attempt", "get_references",
        }
        dom_enum = tool_by_name.get("search_atlas", {}).get("inputSchema", {}).get("properties", {}).get("domain", {}).get("enum", [])
        check(
            "MCP `tools/list` exposes all 13 read-only tutoring tools with `bridge` domain enum",
            set(tool_by_name.keys()) == expected_tools
            and all(t.get("annotations", {}).get("readOnlyHint") is True for t in tools)
            and "bridge" in dom_enum and "synthesis" not in dom_enum,
            f"count={len(tools)}, domains={dom_enum}",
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
        check("MCP `resources/list` exposes catalog, llms.txt, paths, and 16 lessons", {"atlas://catalog", "atlas://llms.txt", "atlas://paths", "atlas://lessons/M01", "atlas://lessons/PR01"}.issubset(uris), f"count={len(uris)}")

        rtlist = rpc({"jsonrpc": "2.0", "id": 23, "method": "resources/templates/list", "params": {}})
        rt_uris = {t["uriTemplate"] for t in rtlist.get("result", {}).get("resourceTemplates", [])}
        check(
            "MCP `resources/templates/list` exposes all 3 URI templates (nodes, lessons, chapters)",
            rt_uris == {"atlas://nodes/{node_id}", "atlas://lessons/{unit_id}", "atlas://chapters/{chapter_id}"},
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

        # Prompts
        plist = rpc({"jsonrpc": "2.0", "id": 30, "method": "prompts/list", "params": {}})
        pnames = {p["name"] for p in plist["result"]["prompts"]}
        check("MCP `prompts/list` exposes all 3 Socratic prompt templates", pnames == {"socratic_tutor_session", "diagnose_and_remediate", "study_plan_coach"})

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

    demo_res = subprocess.run(
        [sys.executable, "-B", "-u", str(DEMO_SCRIPT)],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=60,
        check=False,
    )
    check(
        "examples/05_agent_socratic_tutoring_demo.py executes end-to-end (CLI + live MCP)",
        demo_res.returncode == 0 and "ALL END-TO-END AGENT SOCRATIC TUTORING CHECKS PASSED!" in demo_res.stdout,
        f"rc={demo_res.returncode}" + (f", err={demo_res.stderr[:120]}" if demo_res.returncode != 0 else ""),
    )


def main() -> int:
    print("=" * 72)
    print("Math-Physics Atlas — Agent-Native Tutoring Interfaces Suite (v1.0.0-rc.4)")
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
