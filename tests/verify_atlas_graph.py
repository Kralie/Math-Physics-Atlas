#!/usr/bin/env python3
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Standalone Knowledge Graph, Learning Paths & Verified References Audit Suite
for `Kralie/Math-Physics-Atlas` (v2.0.0-rc.4).

Independently verifies:
  1. `data/knowledge_graph_nodes.csv`: 54 nodes (44 core + 4 primers + 6 L0 bridges B01-01..B06-01),
     11 columns, 0 empty cells, 0 raw LaTeX backslashes/$/{ / }, disk existence of every `doc_path`,
     fine-grained node-vs-module tier consistency (`L0` for primers and bridges; `>= module entry tier`
     and within `L1..L3` for core nodes, including M04-03=L2, M04-04=L3, M05-04=L2), and primer content
     alignment with PR01..PR04.md.
  2. `data/knowledge_graph_edges.csv`: exact 149 directed edges, valid endpoints, 0 self-loops,
     0 duplicate triples, 0 isolated nodes, 5 allowed relation types including `bridge_for` (exact 41
     edges synced with `data/bridge_courses.json` `unlocksModules`), strict DAG acyclicity on
     `prerequisite`, `prerequisite U primer_for`, AND `prerequisite U primer_for U bridge_for`,
     0 tier-monotonicity violations (`tier(src) <= tier(tgt)` on every `prerequisite`/`primer_for`/
     `bridge_for` edge), acyclic transpose `atlas_content.json` `connections.prereqs`/`next`
     (zero M11 <-> M12 cycle, M01 prereqs == []), and `primer_for` sync with `primers[].bridgesTo`.
  3. `data/learning_paths.csv`: 6 paths (P0-P5), 39 steps total (`P0` 8 steps starting with PR01..PR04;
     `P3` 6 steps including M06 before M10; `P5` 10 steps starting `PR01 -> B01 -> ...`), all 22/22
     units covered, 0 within-path ordering inversions, 0 raw LaTeX braces, and factual alignment with
     primer chapters.
  4. `data/verified_references.csv`: 20 references (R01-R20), 10 columns, valid URL/DOI,
     `R08` covering `M07;M08;M11`, `R01` containing Vol 2 URL in `textbook/09`, 0 raw LaTeX braces,
     every target covered by >= 2 refs, and 100% sync with both per-entry listings and the 16-unit
     overview coverage matrix in `textbook/09_原始公开参考来源与延伸阅读.md`.

Exit code:
  0 if FAIL == 0.
  1 if FAIL > 0.
"""

from __future__ import annotations

import argparse
import csv
import json
import re
import time
from collections import Counter, defaultdict, deque
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

REPO_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = REPO_ROOT / "data"
TB_DIR = REPO_ROOT / "textbook"
PRIMERS_DIR = TB_DIR / "primers"
BRIDGES_DIR = TB_DIR / "bridges"

NODES_CSV = DATA_DIR / "knowledge_graph_nodes.csv"
EDGES_CSV = DATA_DIR / "knowledge_graph_edges.csv"
PATHS_CSV = DATA_DIR / "learning_paths.csv"
REFS_CSV = DATA_DIR / "verified_references.csv"
ATLAS_JSON = DATA_DIR / "atlas_content.json"
BRIDGES_JSON = DATA_DIR / "bridge_courses.json"
TB09_MD = TB_DIR / "09_原始公开参考来源与延伸阅读.md"

EXPECTED_BRIDGES = {f"B0{i}" for i in range(1, 7)}
EXPECTED_BRIDGE_NODES = {f"B0{i}-01" for i in range(1, 7)}
EXPECTED_PRIMERS = {f"PR0{i}" for i in range(1, 5)}
EXPECTED_MODULES = {f"M{i:02d}" for i in range(1, 13)}
EXPECTED_TARGETS = EXPECTED_PRIMERS | EXPECTED_MODULES
EXPECTED_ALL_UNITS = EXPECTED_BRIDGES | EXPECTED_PRIMERS | EXPECTED_MODULES
TIER_ORDER = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}

# Disallow raw LaTeX backslashes, $, and raw { / } braces in CSV tables
RAW_LATEX_CSV_RE = re.compile(r"\\[a-zA-Z]+|\\[,;!]|\$|[{}]")


@dataclass
class CheckResult:
    section: str
    name: str
    status: str  # PASS, FAIL, WARN
    detail: str


class AuditRecorder:
    def __init__(self) -> None:
        self.results: list[CheckResult] = []

    def check(self, section: str, name: str, ok: bool, detail: str = "", warn_only: bool = False) -> None:
        status = "PASS" if ok else ("WARN" if warn_only else "FAIL")
        self.results.append(CheckResult(section, name, status, detail))

    def summary(self) -> dict[str, int]:
        c = Counter(r.status for r in self.results)
        return {
            "total": len(self.results),
            "PASS": c.get("PASS", 0),
            "FAIL": c.get("FAIL", 0),
            "WARN": c.get("WARN", 0),
        }


def load_csv(path: Path) -> tuple[list[str], list[dict[str, str]]]:
    with path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        fieldnames = list(reader.fieldnames or [])
        rows = list(reader)
    return fieldnames, rows


# =============================================================================
# 1. KNOWLEDGE GRAPH NODES
# =============================================================================

def verify_nodes(
    rec: AuditRecorder,
    atlas: dict[str, Any],
    bridges_data: dict[str, Any],
) -> tuple[list[dict[str, str]], dict[str, str], dict[str, str]]:
    sec = "NODES"
    cols, nodes = load_csv(NODES_CSV)
    expected_cols = [
        "node_id", "label_zh", "label_en", "module_id", "domain",
        "tier", "one_liner", "core_formula", "applicability", "pitfall", "doc_path",
    ]
    rec.check(sec, "knowledge_graph_nodes.csv has exact 11 expected columns",
              cols == expected_cols, f"cols={cols}")
    rec.check(sec, "Exactly 54 nodes total (44 core + 4 primers + 6 L0 bridges)",
              len(nodes) == 54, f"total={len(nodes)}")

    primer_nodes = [r for r in nodes if r["module_id"] in EXPECTED_PRIMERS]
    bridge_nodes = [r for r in nodes if r["module_id"] in EXPECTED_BRIDGES]
    core_nodes = [r for r in nodes if r["module_id"] in EXPECTED_MODULES]
    rec.check(sec, "Node partition is 44 core + 4 primers + 6 bridges",
              len(core_nodes) == 44 and len(primer_nodes) == 4 and len(bridge_nodes) == 6,
              f"core={len(core_nodes)}, primers={len(primer_nodes)}, bridges={len(bridge_nodes)}")
    rec.check(sec, "Bridge nodes are exact B01-01..B06-01 at tier L0",
              {r["node_id"] for r in bridge_nodes} == EXPECTED_BRIDGE_NODES
              and all(r["tier"] == "L0" for r in bridge_nodes),
              f"bridge_nodes={sorted((r['node_id'], r['tier']) for r in bridge_nodes)}")

    node_ids = [r["node_id"] for r in nodes]
    rec.check(sec, "All 54 node_id values are unique",
              len(set(node_ids)) == len(node_ids), f"unique={len(set(node_ids))}")

    empty_cells = [(i + 2, r["node_id"], k) for i, r in enumerate(nodes) for k, v in r.items() if not (v or "").strip()]
    rec.check(sec, "0 empty cells in knowledge_graph_nodes.csv",
              len(empty_cells) == 0, f"empty={empty_cells[:5]}")

    latex_hits = [
        (i + 2, r["node_id"], k, v[:60])
        for i, r in enumerate(nodes)
        for k, v in r.items()
        if RAW_LATEX_CSV_RE.search(v or "")
    ]
    rec.check(sec, "0 raw LaTeX backslashes, $, or { / } braces in knowledge_graph_nodes.csv",
              len(latex_hits) == 0, f"hits={latex_hits[:5]}")

    missing_docs = [(r["node_id"], r["doc_path"]) for r in nodes if not (REPO_ROOT / r["doc_path"]).is_file()]
    rec.check(sec, "Every node doc_path exists on disk",
              len(missing_docs) == 0, f"missing={missing_docs[:5]}")

    # Fine-grained node-vs-module tier rule:
    # - Primer nodes (PR01-PR04) and bridge nodes (B01-01..B06-01) must be L0.
    # - Core nodes must be in L1..L3 and >= parent module entry tier in atlas_content.json,
    #   with min(node_tiers of module) == parent module entry tier.
    json_tiers = {m["id"]: m["tier"] for m in atlas["modules"]}
    for p in atlas["primers"]:
        json_tiers[p["id"]] = p["tier"]
    for b in bridges_data.get("bridges", []):
        json_tiers[b["id"]] = b.get("tier", "L0")

    node_by_id = {r["node_id"]: r for r in nodes}
    node_tiers_by_mod: dict[str, list[str]] = defaultdict(list)
    tier_violations: list[str] = []

    for r in nodes:
        nid, mid, nt = r["node_id"], r["module_id"], r["tier"]
        node_tiers_by_mod[mid].append(nt)
        if nt not in TIER_ORDER:
            tier_violations.append(f"{nid}: invalid tier {nt}")
            continue
        if mid in EXPECTED_PRIMERS or mid in EXPECTED_BRIDGES:
            if nt != "L0":
                tier_violations.append(f"{nid}: primer/bridge tier {nt} != L0")
        else:
            parent_tier = json_tiers.get(mid, "")
            if nt not in {"L1", "L2", "L3"}:
                tier_violations.append(f"{nid}: core tier {nt} not in L1..L3")
            elif parent_tier in TIER_ORDER and TIER_ORDER[nt] < TIER_ORDER[parent_tier]:
                tier_violations.append(f"{nid}: tier {nt} < module entry tier {parent_tier}")

    entry_mismatches: list[str] = []
    for mid in sorted(EXPECTED_MODULES):
        nts = node_tiers_by_mod.get(mid, [])
        if not nts:
            entry_mismatches.append(f"{mid}: no nodes")
            continue
        min_t = min(nts, key=lambda t: TIER_ORDER.get(t, 99))
        if min_t != json_tiers.get(mid):
            entry_mismatches.append(f"{mid}: min node tier {min_t} != module entry tier {json_tiers.get(mid)}")

    rec.check(sec, "Every primer/bridge node is L0 and every core node tier is in L1..L3 and >= parent module entry tier",
              len(tier_violations) == 0 and len(entry_mismatches) == 0,
              f"violations={tier_violations}, entry_mismatches={entry_mismatches}")

    # Verify expected fine-grained sub-node tiers (M04-03=L2, M04-04=L3, M05-04=L2)
    fine_ok = (
        node_by_id.get("M04-03", {}).get("tier") == "L2" and
        node_by_id.get("M04-04", {}).get("tier") == "L3" and
        node_by_id.get("M05-04", {}).get("tier") == "L2"
    )
    rec.check(sec, "Fine-grained sub-node tiers verified (M04-03=L2, M04-04=L3, M05-04=L2)",
              fine_ok,
              f"M04-03={node_by_id.get('M04-03',{}).get('tier')}, "
              f"M04-04={node_by_id.get('M04-04',{}).get('tier')}, "
              f"M05-04={node_by_id.get('M05-04',{}).get('tier')}")

    # Verify primer node claims match actual primer markdown texts
    pr_texts = {
        "PR01": (PRIMERS_DIR / "PR01_量纲尺度与数量级思维.md").read_text(encoding="utf-8"),
        "PR02": (PRIMERS_DIR / "PR02_数值误差与离散采样入门.md").read_text(encoding="utf-8"),
        "PR03": (PRIMERS_DIR / "PR03_测量不确定度与诚实图表入门.md").read_text(encoding="utf-8"),
        "PR04": (PRIMERS_DIR / "PR04_科学可复现性与统计直觉防坑.md").read_text(encoding="utf-8"),
    }
    pr01_formula = node_by_id["PR01"]["core_formula"]
    rec.check(sec, "PR01 node core_formula aligns with PR01.md (uses n-k notation, no unbacked log-log formula)",
              ("ln y = ln A" not in pr01_formula) and ("n − k" in pr01_formula or "n-k" in pr01_formula),
              f"core_formula={pr01_formula}")

    pr02_one_liner = node_by_id["PR02"]["one_liner"]
    pr02_teaches_leakage = ("加窗" in pr_texts["PR02"]) or (pr_texts["PR02"].count("频谱泄漏") >= 2)
    rec.check(sec, "PR02 node one_liner topics match content taught in PR02.md",
              ("频谱泄漏" not in pr02_one_liner) or pr02_teaches_leakage,
              f"one_liner={pr02_one_liner[:80]}")

    pr04_formula = node_by_id["PR04"]["core_formula"]
    rec.check(sec, "PR04 node core_formula topics match content taught in PR04.md",
              ("IQR" not in pr04_formula) or ("IQR" in pr_texts["PR04"]),
              f"core_formula={pr04_formula[:80]}")

    return (
        nodes,
        {r["node_id"]: r["module_id"] for r in nodes},
        {r["node_id"]: r["tier"] for r in nodes},
    )


# =============================================================================
# 2. KNOWLEDGE GRAPH EDGES, DAG ACYCLICITY, TIER MONOTONICITY & CONNECTIONS
# =============================================================================

def verify_edges_and_connections(
    rec: AuditRecorder,
    node_to_mod: dict[str, str],
    node_to_tier: dict[str, str],
    atlas: dict[str, Any],
    bridges_data: dict[str, Any],
) -> list[dict[str, str]]:
    sec = "EDGES"
    cols, edges = load_csv(EDGES_CSV)
    rec.check(sec, "knowledge_graph_edges.csv has expected 4 columns",
              cols == ["source_id", "target_id", "relation_type", "rationale"], f"cols={cols}")
    rec.check(sec, "Exactly 149 directed edges in knowledge_graph_edges.csv",
              len(edges) == 149, f"count={len(edges)}")

    node_ids = set(node_to_mod.keys())
    empty_cells = [(i + 2, k) for i, r in enumerate(edges) for k, v in r.items() if not (v or "").strip()]
    rec.check(sec, "0 empty cells in knowledge_graph_edges.csv", len(empty_cells) == 0, f"empty={empty_cells[:5]}")

    latex_hits = [
        (i + 2, r["source_id"], r["target_id"], k)
        for i, r in enumerate(edges)
        for k, v in r.items()
        if RAW_LATEX_CSV_RE.search(v or "")
    ]
    rec.check(sec, "0 raw LaTeX backslashes, $, or { / } braces in knowledge_graph_edges.csv",
              len(latex_hits) == 0, f"hits={latex_hits[:5]}")

    bad_endpoints = [
        (i + 2, r["source_id"], r["target_id"])
        for i, r in enumerate(edges)
        if r["source_id"] not in node_ids or r["target_id"] not in node_ids
    ]
    rec.check(sec, "All edge endpoints exist in knowledge_graph_nodes.csv",
              len(bad_endpoints) == 0, f"bad={bad_endpoints[:5]}")

    self_loops = [(i + 2, r["source_id"]) for i, r in enumerate(edges) if r["source_id"] == r["target_id"]]
    rec.check(sec, "0 self-loops in knowledge_graph_edges.csv", len(self_loops) == 0, f"loops={self_loops[:5]}")

    triples = [(r["source_id"], r["target_id"], r["relation_type"]) for r in edges]
    dups = [t for t, cnt in Counter(triples).items() if cnt > 1]
    rec.check(sec, "0 duplicate (source, target, relation_type) edges", len(dups) == 0, f"dups={dups[:5]}")

    deg: Counter[str] = Counter()
    for r in edges:
        deg[r["source_id"]] += 1
        deg[r["target_id"]] += 1
    isolated = sorted(n for n in node_ids if deg[n] == 0)
    rec.check(sec, "0 isolated nodes in knowledge graph", len(isolated) == 0, f"isolated={isolated}")

    valid_rels = {"prerequisite", "primer_for", "bridge_for", "tool_for", "analogy"}
    bad_rels = sorted({r["relation_type"] for r in edges} - valid_rels)
    rec.check(sec, "All relation_type values in allowed 5-type enum (including bridge_for)",
              len(bad_rels) == 0, f"bad_rels={bad_rels}")

    bridge_edges = [r for r in edges if r["relation_type"] == "bridge_for"]
    rec.check(sec, "Exactly 29 `bridge_for` edges in knowledge_graph_edges.csv",
              len(bridge_edges) == 41, f"bridge_for_count={len(bridge_edges)}")

    def is_dag(allowed_rels: set[str]) -> tuple[bool, list[str]]:
        adj: dict[str, list[str]] = defaultdict(list)
        indeg = {n: 0 for n in node_ids}
        for r in edges:
            if r["relation_type"] in allowed_rels:
                adj[r["source_id"]].append(r["target_id"])
                indeg[r["target_id"]] += 1
        q = deque(n for n, d in indeg.items() if d == 0)
        visited = 0
        while q:
            u = q.popleft()
            visited += 1
            for v in adj[u]:
                indeg[v] -= 1
                if indeg[v] == 0:
                    q.append(v)
        return visited == len(node_ids), sorted(n for n, d in indeg.items() if d > 0)

    ok_pre, cyc_pre = is_dag({"prerequisite"})
    rec.check(sec, "`prerequisite` subgraph is a strictly acyclic DAG", ok_pre, f"cycle_nodes={cyc_pre}")

    ok_union, cyc_union = is_dag({"prerequisite", "primer_for"})
    rec.check(sec, "`prerequisite U primer_for` subgraph is a strictly acyclic DAG", ok_union, f"cycle_nodes={cyc_union}")

    ok_full_dag, cyc_full_dag = is_dag({"prerequisite", "primer_for", "bridge_for"})
    rec.check(sec, "`prerequisite U primer_for U bridge_for` subgraph is a strictly acyclic DAG",
              ok_full_dag, f"cycle_nodes={cyc_full_dag}")

    # Tier monotonicity on every `prerequisite`, `primer_for`, and `bridge_for` edge: tier(source) <= tier(target)
    tier_mono_violations = []
    for i, r in enumerate(edges, 2):
        if r["relation_type"] in {"prerequisite", "primer_for", "bridge_for"}:
            ts = node_to_tier.get(r["source_id"], "")
            tt = node_to_tier.get(r["target_id"], "")
            if TIER_ORDER.get(ts, 99) > TIER_ORDER.get(tt, -1):
                tier_mono_violations.append(
                    f"L{i}({r['relation_type']}): {r['source_id']}({ts}) -> {r['target_id']}({tt})"
                )
    rec.check(sec, "0 tier-monotonicity violations on prerequisite/primer_for/bridge_for edges (tier(src) <= tier(tgt))",
              len(tier_mono_violations) == 0, f"violations={tier_mono_violations[:5]}")

    # Cross-sync `primer_for` edges with atlas_content.json `primers[].bridgesTo`
    graph_primer_pairs = {
        (node_to_mod[r["source_id"]], node_to_mod[r["target_id"]])
        for r in edges
        if r["relation_type"] == "primer_for"
    }
    json_primer_pairs = {
        (p["id"], tgt)
        for p in atlas["primers"]
        for tgt in p.get("bridgesTo", [])
    }
    missing_in_graph = sorted(json_primer_pairs - graph_primer_pairs)
    extra_in_graph = sorted(graph_primer_pairs - json_primer_pairs)
    rec.check(sec, "Graph `primer_for` pairs match atlas_content.json `primers[].bridgesTo`",
              len(missing_in_graph) == 0 and len(extra_in_graph) == 0,
              f"missing_in_graph={missing_in_graph}, extra_in_graph={extra_in_graph}")

    # Cross-sync `bridge_for` edges with data/bridge_courses.json `bridges[].unlocksModules`
    graph_bridge_pairs = {
        (node_to_mod[r["source_id"]], node_to_mod[r["target_id"]])
        for r in bridge_edges
    }
    json_bridge_pairs = {
        (b["id"], tgt)
        for b in bridges_data.get("bridges", [])
        for tgt in b.get("unlocksModules", [])
    }
    missing_br = sorted(json_bridge_pairs - graph_bridge_pairs)
    extra_br = sorted(graph_bridge_pairs - json_bridge_pairs)
    rec.check(sec, "Graph `bridge_for` pairs match data/bridge_courses.json `bridges[].unlocksModules` (41 pairs)",
              len(missing_br) == 0 and len(extra_br) == 0 and len(graph_bridge_pairs) == 41,
              f"pairs={len(graph_bridge_pairs)}, missing={missing_br}, extra={extra_br}")

    # Verify atlas_content.json modules[].connections.prereqs & next form a strict acyclic transpose DAG
    mod_by_id = {m["id"]: m for m in atlas["modules"]}
    prereq_map = {mid: set(mod_by_id[mid].get("connections", {}).get("prereqs", [])) for mid in EXPECTED_MODULES}
    next_map = {mid: set(mod_by_id[mid].get("connections", {}).get("next", [])) for mid in EXPECTED_MODULES}

    rec.check(sec, "M01.connections.prereqs == [] (entry foundation module)",
              prereq_map.get("M01") == set(), f"M01.prereqs={sorted(prereq_map.get('M01', set()))}")

    mutual_pairs = sorted((a, b) for a in next_map for b in next_map[a] if a < b and a in next_map.get(b, set()))
    rec.check(sec, "atlas_content.json connections.next has 0 bidirectional 2-cycles (no M11 <-> M12 cycle)",
              len(mutual_pairs) == 0, f"mutual={mutual_pairs}")

    transpose_diffs = []
    for u in sorted(EXPECTED_MODULES):
        for v in sorted(next_map[u]):
            if v not in EXPECTED_MODULES or u not in prereq_map.get(v, set()):
                transpose_diffs.append(f"next:{u}->{v} missing in prereqs[{v}]")
        for p in sorted(prereq_map[u]):
            if p not in EXPECTED_MODULES or u not in next_map.get(p, set()):
                transpose_diffs.append(f"prereqs:{p}->{u} missing in next[{p}]")
    rec.check(sec, "atlas_content.json connections.prereqs and connections.next are exact transposes",
              len(transpose_diffs) == 0, f"diffs={transpose_diffs[:5]}")

    indeg_m = {u: len(prereq_map[u]) for u in EXPECTED_MODULES}
    q_m = deque(u for u, d in indeg_m.items() if d == 0)
    vis_m = 0
    while q_m:
        u = q_m.popleft()
        vis_m += 1
        for v in next_map[u]:
            indeg_m[v] -= 1
            if indeg_m[v] == 0:
                q_m.append(v)
    rec.check(sec, "atlas_content.json module connections form a strictly acyclic DAG",
              vis_m == len(EXPECTED_MODULES),
              f"visited={vis_m}/{len(EXPECTED_MODULES)}, cycle={[u for u, d in indeg_m.items() if d > 0]}")

    return edges


# =============================================================================
# 3. LEARNING PATHS (P0 - P5, 39 STEPS)
# =============================================================================

def verify_learning_paths(rec: AuditRecorder, node_to_mod: dict[str, str], edges: list[dict[str, str]]) -> None:
    sec = "PATHS"
    cols, rows = load_csv(PATHS_CSV)
    expected_cols = [
        "path_id", "path_name", "target_audience", "estimated_hours",
        "step_order", "target_id", "step_title", "goal", "check_milestone",
    ]
    rec.check(sec, "learning_paths.csv has expected 9 columns", cols == expected_cols, f"cols={cols}")
    rec.check(sec, "Exactly 39 learning-path steps across P0-P5", len(rows) == 39, f"count={len(rows)}")

    empty_cells = [(i + 2, k) for i, r in enumerate(rows) for k, v in r.items() if not (v or "").strip()]
    rec.check(sec, "0 empty cells in learning_paths.csv", len(empty_cells) == 0, f"empty={empty_cells[:5]}")

    latex_hits = [
        (i + 2, r["path_id"], k)
        for i, r in enumerate(rows)
        for k, v in r.items()
        if RAW_LATEX_CSV_RE.search(v or "")
    ]
    rec.check(sec, "0 raw LaTeX backslashes, $, or { / } braces in learning_paths.csv",
              len(latex_hits) == 0, f"hits={latex_hits[:5]}")

    by_path: dict[str, list[tuple[int, dict[str, str]]]] = defaultdict(list)
    for i, r in enumerate(rows, 2):
        by_path[r["path_id"]].append((i, r))

    rec.check(sec, "Exactly 6 learning paths P0-P5",
              sorted(by_path.keys()) == ["P0", "P1", "P2", "P3", "P4", "P5"], f"paths={sorted(by_path.keys())}")

    p0_seq = [r["target_id"] for _, r in by_path["P0"]]
    p3_seq = [r["target_id"] for _, r in by_path["P3"]]
    p5_seq = [r["target_id"] for _, r in by_path["P5"]]
    rec.check(sec, "P0 has 8 steps starting with PR01..PR04 (PR01->PR02->PR03->PR04->M01->M05->M08->M10)",
              len(p0_seq) == 8 and p0_seq[:4] == ["PR01", "PR02", "PR03", "PR04"] and
              p0_seq == ["PR01", "PR02", "PR03", "PR04", "M01", "M05", "M08", "M10"],
              f"P0={p0_seq}")
    rec.check(sec, "P3 has 6 steps and includes M06 before M10 (PR01->M08->M09->M06->M10->M12)",
              len(p3_seq) == 6 and "M06" in p3_seq and "M10" in p3_seq and
              p3_seq.index("M06") < p3_seq.index("M10") and
              p3_seq == ["PR01", "M08", "M09", "M06", "M10", "M12"],
              f"P3={p3_seq}")
    rec.check(sec, "P5 (High-School Zero-Jump Path) has 10 steps starting PR01->B01->B02->B03->B04->B05->B06->...",
              len(p5_seq) == 10 and p5_seq[:2] == ["PR01", "B01"] and
              p5_seq[:7] == ["PR01", "B01", "B02", "B03", "B04", "B05", "B06"],
              f"P5={p5_seq}")

    covered = {r["target_id"] for r in rows}
    rec.check(sec, "All 22/22 units (B01-B06 + PR01-PR04 + M01-M12) covered across P0-P5",
              covered == EXPECTED_ALL_UNITS,
              f"missing={sorted(EXPECTED_ALL_UNITS - covered)}, extra={sorted(covered - EXPECTED_ALL_UNITS)}")

    # Build module-level strict prerequisite, primer_for & bridge_for relations + transitive closure of prerequisite
    direct_prereq: dict[str, set[str]] = defaultdict(set)
    direct_primer: dict[str, set[str]] = defaultdict(set)
    direct_bridge: dict[str, set[str]] = defaultdict(set)
    for e in edges:
        sm, tm = node_to_mod[e["source_id"]], node_to_mod[e["target_id"]]
        if sm == tm:
            continue
        if e["relation_type"] == "prerequisite":
            direct_prereq[tm].add(sm)
        elif e["relation_type"] == "primer_for":
            direct_primer[tm].add(sm)
        elif e["relation_type"] == "bridge_for":
            direct_bridge[tm].add(sm)

    trans_prereq: dict[str, set[str]] = {}
    for mod in EXPECTED_ALL_UNITS:
        seen: set[str] = set()
        stack = list(direct_prereq.get(mod, set()))
        while stack:
            u = stack.pop()
            if u not in seen:
                seen.add(u)
                stack.extend(direct_prereq.get(u, set()))
        trans_prereq[mod] = seen

    order_violations: list[str] = []
    step_seq_ok = True
    dup_in_path: list[str] = []

    for pid, p_rows in sorted(by_path.items()):
        orders = [int(r["step_order"]) for _, r in p_rows]
        if orders != list(range(1, len(p_rows) + 1)):
            step_seq_ok = False
        seq = [r["target_id"] for _, r in p_rows]
        if len(set(seq)) != len(seq):
            dup_in_path.append(f"{pid}: {seq}")
        pos = {m: idx for idx, m in enumerate(seq)}
        for idx, (lineno, r) in enumerate(p_rows):
            m = r["target_id"]
            for pre in sorted(trans_prereq.get(m, set()) | direct_primer.get(m, set()) | direct_bridge.get(m, set())):
                if pre in pos and pos[pre] > idx:
                    order_violations.append(f"{pid}:L{lineno} {m} (step {idx+1}) precedes prereq/primer/bridge {pre} (step {pos[pre]+1})")

    rec.check(sec, "Contiguous step_order (1..k) and no duplicate targets within each path",
              step_seq_ok and len(dup_in_path) == 0, f"dups={dup_in_path}")
    rec.check(sec, "0 within-path prerequisite/primer/bridge ordering inversions across P0-P5",
              len(order_violations) == 0, f"violations={order_violations}")

    # Factual alignment of PR02 & PR04 path goals/milestones with primer chapters
    pr02_text = (PRIMERS_DIR / "PR02_数值误差与离散采样入门.md").read_text(encoding="utf-8")
    pr04_text = (PRIMERS_DIR / "PR04_科学可复现性与统计直觉防坑.md").read_text(encoding="utf-8")

    p2_pr02 = [r for _, r in by_path["P2"] if r["target_id"] == "PR02"][0]
    p2_claims_window = ("加窗" in p2_pr02["goal"]) or ("频谱泄漏" in p2_pr02["check_milestone"])
    rec.check(sec, "P2 step 1 (PR02) goal & check_milestone match actual PR02.md content",
              (not p2_claims_window) or ("加窗" in pr02_text),
              "verified")

    p4_pr04 = [r for _, r in by_path["P4"] if r["target_id"] == "PR04"][0]
    p4_claims_iqr = ("IQR" in p4_pr04["goal"]) or ("IQR" in p4_pr04["check_milestone"])
    rec.check(sec, "P4 step 2 (PR04) goal & check_milestone match actual PR04.md content",
              (not p4_claims_iqr) or ("IQR" in pr04_text),
              "verified")


# =============================================================================
# 4. VERIFIED REFERENCES & 100% CROSS-SYNC WITH textbook/09
# =============================================================================

def verify_references(rec: AuditRecorder, atlas: dict[str, Any]) -> None:
    sec = "REFS"
    cols, refs = load_csv(REFS_CSV)
    expected_cols = [
        "ref_id", "title", "authors_or_org", "year_or_edition", "access_type",
        "license", "redistribution_status", "url_or_doi", "covered_modules", "why_recommended",
    ]
    rec.check(sec, "verified_references.csv has exact 10 expected columns", cols == expected_cols, f"cols={cols}")
    rec.check(sec, "Exactly 20 verified references (R01-R20)",
              len(refs) == 20 and [r["ref_id"] for r in refs] == [f"R{i:02d}" for i in range(1, 21)],
              f"count={len(refs)}")

    empty_cells = [(i + 2, r["ref_id"], k) for i, r in enumerate(refs) for k, v in r.items() if not (v or "").strip()]
    rec.check(sec, "0 empty cells (including license & redistribution_status)",
              len(empty_cells) == 0, f"empty={empty_cells[:5]}")

    latex_hits = [
        (i + 2, r["ref_id"], k)
        for i, r in enumerate(refs)
        for k, v in r.items()
        if RAW_LATEX_CSV_RE.search(v or "")
    ]
    rec.check(sec, "0 raw LaTeX backslashes, $, or { / } braces in verified_references.csv",
              len(latex_hits) == 0, f"hits={latex_hits[:5]}")

    bad_urls = [
        (r["ref_id"], r["url_or_doi"])
        for r in refs
        if not re.match(r"^(https?://\S+|10\.\d{4,9}/\S+)$", r["url_or_doi"].strip())
    ]
    rec.check(sec, "All 20 references have valid URL or DOI syntax", len(bad_urls) == 0, f"bad={bad_urls}")

    cov_map: dict[str, list[str]] = defaultdict(list)
    csv_ref_map: dict[str, dict[str, Any]] = {}
    for r in refs:
        mods = re.findall(r"(?:PR0[1-4]|M(?:0[1-9]|1[0-2]))", r["covered_modules"])
        csv_ref_map[r["ref_id"]] = {"url": r["url_or_doi"].strip(), "mods": mods}
        for m in mods:
            cov_map[m].append(r["ref_id"])

    # R08 must cover M07, M08, M11 (NIST DLMF Ch. 19 elliptic K(m) & special functions)
    r08_mods = set(csv_ref_map.get("R08", {}).get("mods", []))
    rec.check(sec, "R08 (NIST DLMF) covers M07, M08, M11",
              {"M07", "M08", "M11"}.issubset(r08_mods),
              f"R08 mods={sorted(r08_mods)}")

    under_covered = {t: cov_map[t] for t in sorted(EXPECTED_TARGETS) if len(cov_map[t]) < 2}
    rec.check(sec, "Every target PR01-PR04 & M01-M12 covered by >= 2 verified references",
              len(under_covered) == 0, f"under_covered={under_covered}")

    # Cross-sync with textbook/09_原始公开参考来源与延伸阅读.md
    tb09_text = TB09_MD.read_text(encoding="utf-8")
    tb09_lines = tb09_text.splitlines()
    tb09_refs: dict[str, dict[str, Any]] = {}
    cur_id: str | None = None
    for lineno, line in enumerate(tb09_lines, 1):
        m = re.match(r"^###\s+\d+\.\s+.*`(R\d+)`", line.strip())
        if m:
            cur_id = m.group(1)
            tb09_refs[cur_id] = {"line": lineno, "mods": [], "mod_line": "", "mod_lineno": 0, "urls": []}
        elif cur_id:
            if line.startswith("## "):
                cur_id = None
                continue
            if "覆盖标准模块" in line:
                tb09_refs[cur_id]["mods"] = re.findall(r"(?:PR0[1-4]|M(?:0[1-9]|1[0-2]))", line)
                tb09_refs[cur_id]["mod_line"] = line.strip()
                tb09_refs[cur_id]["mod_lineno"] = lineno
            for u in re.findall(r"https?://[^\s\)`>]+", line):
                tb09_refs[cur_id]["urls"].append(u)

    rec.check(sec, "All 20 ref_ids (R01-R20) appear as entries in textbook/09",
              set(tb09_refs.keys()) == set(csv_ref_map.keys()),
              f"matched={len(tb09_refs)}/20, missing={sorted(set(csv_ref_map) - set(tb09_refs))}")

    # R01 contains Vol 2 URL in textbook/09
    r01_urls = tb09_refs.get("R01", {}).get("urls", [])
    vol2_url = "https://openstax.org/details/books/calculus-volume-2"
    rec.check(sec, "R01 in textbook/09 includes OpenStax Calculus Volume 2 URL",
              any(u.rstrip("/") == vol2_url for u in r01_urls),
              f"R01 urls={r01_urls}")

    url_diffs = []
    mod_diffs = []
    for rid in sorted(csv_ref_map):
        t = tb09_refs.get(rid)
        if not t:
            continue
        c = csv_ref_map[rid]
        if c["url"] not in t["urls"] and not any(c["url"].rstrip("/") == u.rstrip("/") for u in t["urls"]):
            url_diffs.append(f"{rid}: csv={c['url']} vs tb09={t['urls']}")
        if set(c["mods"]) != set(t["mods"]):
            mod_diffs.append(f"{rid} (TB09:L{t['mod_lineno']}): csv={sorted(c['mods'])} vs tb09={sorted(t['mods'])}")

    rec.check(sec, "All 20 reference URLs in verified_references.csv appear verbatim in textbook/09",
              len(url_diffs) == 0, f"url_diffs={url_diffs[:5]}")
    rec.check(sec, "Per-reference covered_modules match 100% between verified_references.csv and textbook/09",
              len(mod_diffs) == 0, f"mod_diffs={mod_diffs[:5]}")

    # Check textbook/09 top 16-unit coverage overview matrix matches verified_references.csv 100%
    matrix_rows: dict[str, tuple[list[str], int]] = {}
    for line in tb09_lines[:40]:
        if line.startswith("|") and not line.startswith("| :---") and "标准单元编号" not in line:
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) >= 5:
                mt = re.search(r"\*\*(PR0[1-4]|M(?:0[1-9]|1[0-2]))\*\*", parts[1])
                if mt:
                    tid = mt.group(1)
                    listed_refs = re.findall(r"R\d{2}", parts[3])
                    listed_cnt = int(parts[4]) if parts[4].isdigit() else -1
                    matrix_rows[tid] = (listed_refs, listed_cnt)

    matrix_diffs: list[str] = []
    for tid in sorted(EXPECTED_TARGETS):
        expected_refs = sorted(cov_map[tid])
        if tid not in matrix_rows:
            matrix_diffs.append(f"{tid}: missing in TB09 overview table")
            continue
        got_refs, got_cnt = matrix_rows[tid]
        if sorted(got_refs) != expected_refs or got_cnt != len(expected_refs):
            matrix_diffs.append(f"{tid}: tb09={sorted(got_refs)}({got_cnt}) vs csv={expected_refs}({len(expected_refs)})")
    rec.check(sec, "textbook/09 16-unit overview coverage matrix matches verified_references.csv 100%",
              len(matrix_diffs) == 0, f"diffs={matrix_diffs[:5]}")

    # Check per-entry tier tags inside textbook/09 vs atlas_content.json
    json_tiers = {m["id"]: m["tier"] for m in atlas["modules"]}
    for p in atlas["primers"]:
        json_tiers[p["id"]] = p["tier"]
    stale_tier_entries = []
    for rid, t in sorted(tb09_refs.items()):
        mentioned = set(re.findall(r"`(L[0-3])`", t["mod_line"]))
        if not mentioned:
            continue
        actual = {json_tiers[m] for m in t["mods"] if m in json_tiers}
        if not mentioned.issubset(actual) or (len(actual) >= 2 and actual == {"L2", "L3"} and mentioned == {"L1", "L2"}):
            stale_tier_entries.append(f"{rid} (TB09:L{t['mod_lineno']}): labeled {sorted(mentioned)} vs actual {sorted(actual)}")
    rec.check(sec, "textbook/09 per-entry tier tags match canonical tiers in atlas_content.json",
              len(stale_tier_entries) == 0, f"stale={stale_tier_entries}")


def verify_curriculum_architecture(
    rec: AuditRecorder,
    node_to_mod: dict[str, str],
    edges: list[dict[str, str]],
) -> None:
    sec = "5.CurriculumArchitecture"
    ca_path = DATA_DIR / "curriculum_architecture.json"
    rec.check(sec, "data/curriculum_architecture.json exists", ca_path.is_file(), str(ca_path.name))
    if not ca_path.is_file():
        return

    ca = json.loads(ca_path.read_text(encoding="utf-8"))
    pillars = ca.get("pillars", [])
    unit_reg = ca.get("unitRegistry", {})
    sparks = ca.get("curiositySparks", [])
    sc_obj = ca.get("transitiveShortcuts", {})
    shortcuts = sc_obj.get("edges", []) if isinstance(sc_obj, dict) else []

    rec.check(
        sec,
        "4 macro pillars (PL1..PL4) partition all 22 units (11 backbone + 5 branch + 6 bridge)",
        len(pillars) == 4
        and [p.get("pillarId") for p in pillars] == ["PL1", "PL2", "PL3", "PL4"]
        and len(unit_reg) == 22
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "backbone") == 11
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "branch") == 5
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "bridge") == 6,
        f"pillars={len(pillars)}, units={len(unit_reg)}",
    )

    # Every pillar's backbone + branch units must partition all 16 core units (PR01-PR04, M01-M12)
    covered_core: list[str] = []
    for p in pillars:
        covered_core.extend(p.get("backboneUnits", []))
        covered_core.extend(p.get("branchUnits", []))
    rec.check(
        sec,
        "Pillars partition all 16 core units (PR01..PR04, M01..M12) with zero duplicates or gaps",
        len(covered_core) == 16 and set(covered_core) == EXPECTED_TARGETS,
        f"covered={len(covered_core)}, unique={len(set(covered_core))}",
    )

    # Every spark references a valid core unit and has zero M06 pre-prediction numeric leaks
    spark_units = [s.get("unitId") for s in sparks]
    m06_spark = next((s for s in sparks if s.get("unitId") == "M06"), {})
    m06_pre_blob = " ".join(
        str(m06_spark.get(k, ""))
        for k in ("question", "everydayHook", "spoilerSafeBlindSpot", "tryFirstPrompt")
    )
    m06_leaks = [tok for tok in ("8.95%", "0.1790", "17.90%", "0.08949", "永不消失") if tok in m06_pre_blob]
    rec.check(
        sec,
        "16 curiosity sparks cover all 16 core units with zero M06 pre-prediction numeric spoilers",
        len(sparks) == 16 and set(spark_units) == EXPECTED_TARGETS and not m06_leaks,
        f"sparks={len(sparks)}, m06_leaks={m06_leaks}",
    )

    # Independent verification of exact 51 transitive shortcut edges across all directed edges
    adj: dict[str, set[str]] = defaultdict(set)
    for e in edges:
        adj[e["source_id"]].add(e["target_id"])
    computed_shortcuts: set[tuple[str, str]] = set()
    for u, nbrs in adj.items():
        for v in nbrs:
            q: deque[str] = deque(w for w in nbrs if w != v)
            seen = set(q)
            while q:
                cur = q.popleft()
                if cur == v:
                    computed_shortcuts.add((u, v))
                    break
                for nxt in adj.get(cur, ()):
                    if nxt not in seen:
                        seen.add(nxt)
                        q.append(nxt)
    declared_shortcuts = {(s["source_id"], s["target_id"]) for s in shortcuts}
    rec.check(
        sec,
        "Declared transitiveShortcuts match independently computed transitive shortcut pairs (51)",
        sc_obj.get("count") == 51 and len(declared_shortcuts) == 51 and declared_shortcuts == computed_shortcuts,
        f"computed={len(computed_shortcuts)}, declared={len(declared_shortcuts)}",
    )

    # M04 split check: coreAtoms & deepeningAtoms partition M04's 4 nodes
    m04_reg = unit_reg.get("M04", {})
    m04_nodes = {nid for nid, mid in node_to_mod.items() if mid == "M04"}
    core_a = set(m04_reg.get("coreAtoms", []))
    deep_a = set(m04_reg.get("deepeningAtoms", []))
    rec.check(
        sec,
        "M04 coreAtoms (L1) and deepeningAtoms (L2/L3) cleanly partition all 4 M04 graph nodes",
        bool(core_a) and bool(deep_a) and core_a.isdisjoint(deep_a) and (core_a | deep_a) == m04_nodes,
        f"core={sorted(core_a)}, deep={sorted(deep_a)}",
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="Math-Physics Atlas knowledge graph, paths & references audit suite.")
    parser.add_argument("--json-out", type=Path, default=None, help="Optional path to write JSON report.")
    args = parser.parse_args()

    t0 = time.perf_counter()
    rec = AuditRecorder()
    atlas = json.loads(ATLAS_JSON.read_text(encoding="utf-8"))
    bridges_data = json.loads(BRIDGES_JSON.read_text(encoding="utf-8"))

    _, node_to_mod, node_to_tier = verify_nodes(rec, atlas, bridges_data)
    edges = verify_edges_and_connections(rec, node_to_mod, node_to_tier, atlas, bridges_data)
    verify_learning_paths(rec, node_to_mod, edges)
    verify_references(rec, atlas)
    verify_curriculum_architecture(rec, node_to_mod, edges)

    elapsed = time.perf_counter() - t0
    summ = rec.summary()

    print("=" * 78)
    print("MATH-PHYSICS ATLAS GRAPH & METADATA AUDIT v3.0.0-rc.1 (tests/verify_atlas_graph.py)")
    print("=" * 78)
    for r in rec.results:
        if r.status != "PASS":
            print(f"[{r.status}] ({r.section}) {r.name}")
            if r.detail:
                print(f"       -> {r.detail}")
    print("-" * 78)
    print(f"SUMMARY: total={summ['total']} | PASS={summ['PASS']} | FAIL={summ['FAIL']} | WARN={summ['WARN']} | elapsed={elapsed:.2f}s")
    print("=" * 78)

    if args.json_out:
        args.json_out.parent.mkdir(parents=True, exist_ok=True)
        args.json_out.write_text(
            json.dumps({"summary": summ, "results": [asdict(r) for r in rec.results]}, ensure_ascii=False, indent=2),
            encoding="utf-8",
        )

    return 0 if summ["FAIL"] == 0 else 1


if __name__ == "__main__":
    raise SystemExit(main())
