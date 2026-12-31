#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""End-to-End Agent Socratic Tutoring Demo (Zero External Dependencies).

Demonstrates a realistic multi-turn tutoring workflow driving BOTH:
  Part A — The structured Agent CLI (`scripts/atlas_cli.py`)
  Part B — A live MCP JSON-RPC 2.0 stdio subprocess (`scripts/atlas_mcp.py`)

Scenario:
  A graduate student wants to master 1D quantum tunneling (`M10-04`) in 90 minutes,
  already comfortable with L0 dimensional/numerical primers (`PR01`, `PR02`) and
  linear algebra (`M01`). The tutoring agent:
    1. Searches for "量子隧穿" to resolve target node `M10-04`.
    2. Traces the transitive prerequisite DAG and builds a 90-minute study plan.
    3. Fetches layered intuition before derivations (`lesson M10 --section intuition`).
    4. Delivers quiz `Q30` in anti-spoiler mode and verifies reveal-without-attempt is blocked.
    5. Grades an incorrect learner attempt (`B`), surfaces the misconception & remediation node.
    6. Escalates progressive Socratic hints Tier 1 -> Tier 2 -> Tier 3 (zero spoiler).
    7. Grades the learner's revised correct choice (`D`), unlocking explanation & transfer probe.

Run from repository root:
  python3 -u examples/05_agent_socratic_tutoring_demo.py
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path
from typing import Any, Dict

REPO_ROOT = Path(__file__).resolve().parent.parent
CLI_SCRIPT = REPO_ROOT / "scripts" / "atlas_cli.py"
MCP_SCRIPT = REPO_ROOT / "scripts" / "atlas_mcp.py"


def run_cli(*args: str) -> Dict[str, Any]:
    proc = subprocess.run(
        [sys.executable, "-B", str(CLI_SCRIPT), "--format", "json", *args],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        encoding="utf-8",
        timeout=30,
        check=False,
    )
    if proc.returncode != 0:
        raise RuntimeError(f"CLI failed ({proc.returncode}): {proc.stdout}\n{proc.stderr}")
    return json.loads(proc.stdout)


def demo_cli_workflow() -> None:
    print("=" * 72)
    print("PART A: Structured Agent CLI End-to-End Socratic Tutoring Flow")
    print("=" * 72)

    # 1. Search concept
    sr = run_cli("search", "量子隧穿", "--limit", "4")
    top_node = next(r for r in sr["results"] if r["type"] == "node")
    print(f"[1] Search '量子隧穿' -> top node: {top_node['id']} ({top_node['title']})")
    assert top_node["id"] == "M10-04"

    # 2. Prerequisite DAG & 90-minute study plan
    prereqs = run_cli("prereqs", "M10-04", "--mastered", "PR01,PR02,M01")
    order_ids = [n["node_id"] for n in prereqs["study_order"]]
    print(
        f"[2] Transitive prerequisites={prereqs['transitive_prerequisite_count']}, "
        f"skipped_mastered={len(prereqs['skipped_mastered_ids'])}, active_order={order_ids}"
    )
    assert order_ids[-1] == "M10-04"

    plan = run_cli("plan", "M10-04", "--mastered", "PR01,PR02,M01", "--max-minutes", "90")
    sess_units = [u["unit_id"] for u in plan["current_session"]]
    print(
        f"[3] 90-min study plan -> current_session={sess_units} "
        f"({plan['session_estimated_minutes']} min), deferred={[u['unit_id'] for u in plan['deferred_units']]}"
    )
    assert len(sess_units) >= 1

    # 3. Layered lesson retrieval (intuition first!)
    intuition = run_cli("lesson", "M10", "--section", "intuition")
    print(f"[4] Layered lesson M10 (intuition): {intuition['public_hook'][:70]}...")
    assert "derivation_steps" not in intuition

    # 4. Anti-spoiler quiz delivery + guard check
    q30 = run_cli("quiz", "Q30")
    assert q30["answer_revealed"] is False and "answer_letter" not in q30
    q30_guard = run_cli("quiz", "Q30", "--reveal")
    assert q30_guard["answer_revealed"] is False and "policy_notice" in q30_guard
    print(f"[5] Quiz Q30 delivered without spoiler; premature --reveal blocked cleanly.")

    # 5. Learner makes a wrong first attempt (choice B: assumes T=1 for all E > V0)
    wrong = run_cli("check", "Q30", "--choice", "B", "--attempt", "1")
    assert wrong["correct"] is False and wrong["answer_revealed"] is False
    print(f"[6] Attempt 1 (choice B -> wrong): misconception='{wrong['misconception'][:56]}...'")
    print(f"    Socratic probe: {wrong['socratic_probe'][:72]}...")

    # 6. Escalate progressive hints Tier 1 -> 2 -> 3
    for tier in (1, 2, 3):
        h = run_cli("hint", "Q30", "--tier", str(tier))
        assert h["answer_revealed"] is False and "answer_letter" not in h
        print(f"[7.{tier}] Hint Tier {tier} ({h['hint_label']}): {h['hint'][:66]}...")

    # 7. Learner retries and chooses D -> unlocked explanation & transfer probe
    right = run_cli("check", "Q30", "--choice", "D", "--attempt", "2")
    assert right["correct"] is True and right["answer_revealed"] is True
    print(f"[8] Attempt 2 (choice D -> CORRECT!): explanation unlocked ({len(right['explanation'])} chars).")
    print(f"    Post-mastery transfer probe: {right['post_mastery_probe']}")


def demo_mcp_stdio_workflow() -> None:
    print("\n" + "=" * 72)
    print("PART B: Live MCP JSON-RPC 2.0 Stdio Server End-to-End Flow")
    print("=" * 72)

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
        if not line:
            raise RuntimeError("MCP server closed stdout unexpectedly")
        return json.loads(line)

    try:
        # 1. Initialize handshake
        init_resp = rpc(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {
                    "protocolVersion": "2025-03-26",
                    "capabilities": {},
                    "clientInfo": {"name": "atlas-demo-client", "version": "1.0.0"},
                },
            }
        )
        srv = init_resp["result"]["serverInfo"]
        print(f"[1] MCP initialized: {srv['name']} v{srv['version']} (protocol {init_resp['result']['protocolVersion']})")
        assert srv["name"] == "math-physics-atlas"

        # Notification: initialized
        proc.stdin.write(json.dumps({"jsonrpc": "2.0", "method": "notifications/initialized"}) + "\n")
        proc.stdin.flush()

        # 2. Discover tools, resources, prompts
        tools_resp = rpc({"jsonrpc": "2.0", "id": 2, "method": "tools/list", "params": {}})
        res_resp = rpc({"jsonrpc": "2.0", "id": 3, "method": "resources/list", "params": {}})
        prm_resp = rpc({"jsonrpc": "2.0", "id": 4, "method": "prompts/list", "params": {}})
        print(
            f"[2] Discovered {len(tools_resp['result']['tools'])} tools, "
            f"{len(res_resp['result']['resources'])} resources, "
            f"{len(prm_resp['result']['prompts'])} prompts."
        )

        # 3. Call evaluate_learner_attempt on Q30 (wrong choice B, then right choice D)
        eval_wrong = rpc(
            {
                "jsonrpc": "2.0",
                "id": 5,
                "method": "tools/call",
                "params": {
                    "name": "evaluate_learner_attempt",
                    "arguments": {"quiz_id": "Q30", "choice": "B", "attempt_count": 1},
                },
            }
        )["result"]["structuredContent"]
        assert eval_wrong["correct"] is False and eval_wrong["answer_revealed"] is False
        print(f"[3] MCP evaluate_learner_attempt(Q30, 'B') -> wrong, hint tier {eval_wrong['recommended_hint_tier']} recommended.")

        hint_t1 = rpc(
            {
                "jsonrpc": "2.0",
                "id": 6,
                "method": "tools/call",
                "params": {
                    "name": "get_socratic_hint",
                    "arguments": {"quiz_id": "Q30", "tier": 1, "learner_choice": "B"},
                },
            }
        )["result"]["structuredContent"]
        assert hint_t1["answer_revealed"] is False and "distractor_feedback" in hint_t1
        print(f"[4] MCP get_socratic_hint(Q30, tier=1) -> returned non-spoiling conceptual hint + distractor feedback.")

        eval_right = rpc(
            {
                "jsonrpc": "2.0",
                "id": 7,
                "method": "tools/call",
                "params": {
                    "name": "evaluate_learner_attempt",
                    "arguments": {"quiz_id": "Q30", "choice": "D", "attempt_count": 2},
                },
            }
        )["result"]["structuredContent"]
        assert eval_right["correct"] is True and eval_right["answer_revealed"] is True
        print(f"[5] MCP evaluate_learner_attempt(Q30, 'D') -> CORRECT! Unlocked explanation & transfer probe.")

        # 4. Read atlas://llms.txt resource & fetch prompt template
        llms_res = rpc(
            {
                "jsonrpc": "2.0",
                "id": 8,
                "method": "resources/read",
                "params": {"uri": "atlas://llms.txt"},
            }
        )["result"]["contents"][0]
        assert "Math-Physics Atlas" in llms_res["text"]

        prompt_res = rpc(
            {
                "jsonrpc": "2.0",
                "id": 9,
                "method": "prompts/get",
                "params": {
                    "name": "socratic_tutor_session",
                    "arguments": {"topic": "M10-04", "learner_level": "L2"},
                },
            }
        )["result"]
        assert "NEVER reveal answers" in prompt_res["messages"][0]["content"]["text"]
        print(f"[6] MCP resources/read(atlas://llms.txt) & prompts/get(socratic_tutor_session) verified.")

        # Clean shutdown by closing stdin
        proc.stdin.close()
        rc = proc.wait(timeout=5)
        assert rc == 0, f"MCP server exited with non-zero code {rc}"
        print(f"[7] MCP server exited cleanly (exit_code={rc}).")
    finally:
        if proc.poll() is None:
            proc.terminate()
            proc.wait(timeout=5)


def main() -> int:
    # Emit readable UTF-8 test/demo output when stdout is a Windows pipe.
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    demo_cli_workflow()
    demo_mcp_stdio_workflow()
    print("\nALL END-TO-END AGENT SOCRATIC TUTORING CHECKS PASSED!")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
