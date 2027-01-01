#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Reusable STEM Interactive Teaching Template Contract & Portability Suite (v3.0.0-rc.1).

Verifies that Math-Physics Atlas functions not only as a math-physics curriculum,
but also as a clean, manifest-driven, domain-agnostic interactive teaching and
Agent-tutoring template:
  1. JSON Schema Draft 2020-12 validation of `template_manifest.json` and
     `data/curriculum_architecture.json`.
  2. Manifest-to-disk path integrity and pedagogical policy parity.
  3. Zero-code-change Template Portability Test: instantiates a completely
     non-physics synthetic toy subject ("Introductory Statistical Ecology") in an
     isolated temporary directory and verifies that `AtlasEngine` and
     `AtlasMCPServer` load, index, personalize routes, enforce strict Predict-First
     anti-spoiler rules, and deliver UCO `l0`–`l4` scaffolding without modifying
     a single line of engine code.

Usage:
  python3 -u tests/verify_template_contract.py
"""

from __future__ import annotations

import csv
import json
import sys
import tempfile
from pathlib import Path
from typing import Any, Dict, List

try:
    from jsonschema import Draft202012Validator
except ImportError:
    Draft202012Validator = None  # type: ignore[assignment,misc]

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT / "scripts"))

from atlas_core import AtlasEngine  # noqa: E402
from atlas_mcp import AtlasMCPServer  # noqa: E402

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        PASSED.append(name)
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAILED.append(f"{name}: {detail}")
        print(f"  [FAIL] {name}" + (f" -> {detail}" if detail else ""))


def verify_production_template_contract() -> None:
    print("\n[1] Production Template Manifest & Curriculum Architecture Contract")

    manifest_path = REPO_ROOT / "template_manifest.json"
    ca_path = REPO_ROOT / "data" / "curriculum_architecture.json"
    manifest_schema_path = REPO_ROOT / "schemas" / "template_manifest.schema.json"
    ca_schema_path = REPO_ROOT / "schemas" / "curriculum_architecture.schema.json"
    doc_path = REPO_ROOT / "docs" / "TEMPLATE_ARCHITECTURE.md"

    check(
        "Core template contract files exist (manifest, architecture, 2 schemas, docs/TEMPLATE_ARCHITECTURE.md)",
        all(p.is_file() for p in (manifest_path, ca_path, manifest_schema_path, ca_schema_path, doc_path)),
    )
    if not all(p.is_file() for p in (manifest_path, ca_path, manifest_schema_path, ca_schema_path)):
        return

    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    ca = json.loads(ca_path.read_text(encoding="utf-8"))
    manifest_schema = json.loads(manifest_schema_path.read_text(encoding="utf-8"))
    ca_schema = json.loads(ca_schema_path.read_text(encoding="utf-8"))

    if Draft202012Validator is not None:
        m_errs = list(Draft202012Validator(manifest_schema).iter_errors(manifest))
        check(
            "template_manifest.json validates against schemas/template_manifest.schema.json (Draft 2020-12)",
            not m_errs,
            m_errs[0].message if m_errs else "0 errors",
        )
        c_errs = list(Draft202012Validator(ca_schema).iter_errors(ca))
        check(
            "data/curriculum_architecture.json validates against schemas/curriculum_architecture.schema.json (Draft 2020-12)",
            not c_errs,
            c_errs[0].message if c_errs else "0 errors",
        )

    # Verify every declared data path in template_manifest.json exists on disk
    missing_paths: List[str] = []
    for k, rel_p in (manifest.get("dataFiles") or {}).items():
        if isinstance(rel_p, str) and not (REPO_ROOT / rel_p).exists():
            missing_paths.append(f"dataFiles.{k}:{rel_p}")
    tb_root = (manifest.get("textbookLayout") or {}).get("rootDir", "textbook")
    if not (REPO_ROOT / tb_root).is_dir():
        missing_paths.append(f"textbookLayout.rootDir:{tb_root}")
    check(
        "All paths declared in template_manifest.json resolve to existing files/dirs on disk",
        not missing_paths and len(manifest.get("dataFiles") or {}) >= 10,
        f"missing={missing_paths}" if missing_paths else f"{len(manifest.get('dataFiles') or {})} dataFiles + textbook dir verified",
    )

    # Verify engine loads manifest cleanly and exposes template metadata
    eng = AtlasEngine(repo_root=REPO_ROOT)
    cat = eng.get_catalog()
    bb = eng.get_curriculum_backbone()
    check(
        "AtlasEngine loads template_manifest.json and exposes 4-pillar backbone summary",
        manifest.get("templateSchemaVersion") == "1.0.0"
        and cat.get("version") == "3.0.0-rc.1"
        and bb.get("summary", {}).get("total_pillars") == 4
        and bb.get("summary", {}).get("backbone_units") == 11
        and bb.get("summary", {}).get("branch_units") == 5
        and bb.get("summary", {}).get("bridge_units") == 6,
        f"templateSchemaVersion={manifest.get('templateSchemaVersion')}, summary={bb.get('summary')}",
    )

    # Verify anti-spoiler policy flags declared in manifest match runtime defaults
    rules = manifest.get("antiSpoilerRules", {})
    m06_strict = eng.get_lesson("M06", section="all", strict_predict_first=True)
    m06_strict_txt = json.dumps(m06_strict, ensure_ascii=False)
    m06_leaks = [tok for tok in ("8.95%", "0.1790", "17.90%", "0.08949", "永不消失") if tok in m06_strict_txt]
    check(
        "Manifest antiSpoilerRules (strictPredictFirstSupported, minAttemptsForRevealOnWrong>=3) enforced at runtime",
        rules.get("strictPredictFirstSupported") is True
        and int(rules.get("minAttemptsForRevealOnWrong", 0)) >= 3
        and "textbook_blind_spot" not in m06_strict
        and not m06_leaks,
        f"m06_leaks={m06_leaks}",
    )


def _write_csv(path: Path, fieldnames: List[str], rows: List[Dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fieldnames)
        w.writeheader()
        for r in rows:
            w.writerow(r)


def _build_synthetic_ecology_curriculum(root: Path) -> None:
    """Create a minimal, non-physics synthetic curriculum to prove template portability."""
    (root / "VERSION").write_text("0.1.0-toy\n", encoding="utf-8")
    (root / "data").mkdir(parents=True, exist_ok=True)
    (root / "textbook" / "primers").mkdir(parents=True, exist_ok=True)
    (root / "textbook" / "bridges").mkdir(parents=True, exist_ok=True)

    # Textbook markdown files
    (root / "textbook" / "00_preface.md").write_text("# Toy Ecology Atlas Preface\n\nWelcome.\n", encoding="utf-8")
    (root / "textbook" / "bridges" / "B01_ratios.md").write_text(
        "# B01 Ratios & Growth Rates\n\nCore intuition.\n\n<details><summary>Self-check answer</summary>Answer: B</details>\n",
        encoding="utf-8",
    )
    (root / "textbook" / "primers" / "PR01_units.md").write_text("# PR01 Ecological Units & Scaling\n\nPopulation density.\n", encoding="utf-8")
    (root / "textbook" / "01_logistic.md").write_text("# 01 Logistic Growth\n\n## Carrying Capacity\n\nLogistic ODE dN/dt = r N (1 - N/K).\n", encoding="utf-8")
    (root / "textbook" / "02_predator_prey.md").write_text("# 02 Predator-Prey Cycles\n\nLotka-Volterra phase plane.\n", encoding="utf-8")

    # template_manifest.json (canonical schema)
    manifest = {
        "templateSchemaVersion": "1.0.0",
        "domainSlug": "toy-statistical-ecology",
        "title": "Toy Statistical Ecology Atlas",
        "titleEn": "Toy Statistical Ecology Atlas",
        "version": "0.1.0-toy",
        "maintainer": "TemplateTest",
        "repository": "https://example.org/toy-statistical-ecology",
        "licenses": {
            "code": "PolyForm-Noncommercial-1.0.0",
            "content": "CC-BY-NC-SA-4.0",
            "thirdPartyNotice": "SOURCES_AND_LICENSES.md",
        },
        "taxonomy": {
            "domains": ["ecology", "bridge"],
            "domainAliases": {},
            "tiers": ["L0", "L1", "L2"],
            "unitIdPatterns": {
                "bridge": "^B\\d{2}$",
                "primer": "^PR\\d{2}$",
                "module": "^M\\d{2}$",
                "quiz": "^Q\\d{2}$",
                "path": "^P\\d+$",
                "spark": "^SPK-(PR|M)\\d{2}$",
            },
            "prereqEdgeTypes": {
                "core": ["prerequisite", "primer_for"],
                "withBridges": ["prerequisite", "primer_for", "bridge_for"],
            },
        },
        "dataFiles": {
            "content": "data/atlas_content.json",
            "bridges": "data/bridge_courses.json",
            "lessonGuides": "data/lesson_guides.json",
            "curriculumArchitecture": "data/curriculum_architecture.json",
            "mediaManifest": "data/media_manifest.json",
            "hints": "data/tutor_hints.json",
            "nodes": "data/knowledge_graph_nodes.csv",
            "edges": "data/knowledge_graph_edges.csv",
            "paths": "data/learning_paths.csv",
            "references": "data/verified_references.csv",
        },
        "textbookLayout": {
            "rootDir": "textbook",
            "chapterGroups": [
                {"groupId": "bridges", "subdir": "bridges", "sortOffset": -100, "redactionMode": "details_blocks"},
                {"groupId": "main", "subdir": "", "sortOffset": 0, "redactionMode": "heading_cut", "redactionChapterIds": [], "redactionHeadingKeyword": "Solutions"},
            ],
        },
        "antiSpoilerRules": {
            "minAttemptsForRevealOnWrong": 3,
            "strictPredictFirstSupported": True,
            "l0RemediationCeiling": True,
            "forbiddenCatalogKeys": ["answerIndex", "answer_index", "answer_letter", "explanation", "predictAnswerIndex", "checkAnswerIndex"],
        },
        "uiTheme": {"brandTitle": "Toy Ecology Atlas", "defaultDepthLayer": "spark", "defaultStrictPredictMode": True},
        "agentRuntime": {"serverName": "toy-ecology-atlas", "skillName": "toy-ecology-tutor", "defaultLanguage": "en"},
    }
    (root / "template_manifest.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")

    # data/atlas_content.json
    atlas_content = {
        "meta": {"title": "Toy Statistical Ecology Atlas", "version": "0.1.0-toy"},
        "primers": [
            {
                "id": "PR01",
                "title": "Ecological Units & Density",
                "titleEn": "Ecological Units & Density",
                "tier": "L0",
                "domain": "ecology",
                "docPath": "textbook/primers/PR01_units.md",
                "readMinutes": 20,
                "bridgesTo": ["M01"],
                "summary": "Normalize population counts by habitat area before comparing sites.",
                "intuition": "Ten deer in 1 km^2 is denser than twenty deer in 10 km^2.",
                "coreFormulas": ["rho = N / A"],
                "pitfalls": ["Comparing raw counts across unequal sampling areas."],
                "workedExamples": [{"title": "Site Density", "problem": "N=40, A=2 km^2", "steps": ["40/2 = 20"], "answer": "20 / km^2"}],
            }
        ],
        "modules": [
            {
                "id": "M01",
                "title": "Logistic Growth & Carrying Capacity",
                "enTitle": "Logistic Growth & Carrying Capacity",
                "tier": "L1",
                "domain": "ecology",
                "docPath": "textbook/01_logistic.md",
                "readMinutes": 35,
                "summary": "Finite resources bend exponential growth into an S-curve approaching K.",
                "intuition": "Per-capita growth drops linearly as population fills carrying capacity K.",
                "coreFormulas": ["dN/dt = r*N*(1 - N/K)"],
                "pitfalls": ["Assuming maximum growth rate occurs near K instead of K/2."],
                "connections": {"prereqs": ["PR01"], "next": ["M02"]},
                "workedExamples": [
                    {"title": "Peak Growth Point", "problem": "Find N maximizing dN/dt.", "steps": ["Set d/dN [rN(1-N/K)] = 0"], "answer": "N = K/2"}
                ],
            },
            {
                "id": "M02",
                "title": "Lotka-Volterra Predator-Prey Cycles",
                "enTitle": "Lotka-Volterra Predator-Prey Cycles",
                "tier": "L2",
                "domain": "ecology",
                "docPath": "textbook/02_predator_prey.md",
                "readMinutes": 40,
                "summary": "Coupled prey-predator feedback creates phase-lagged oscillations.",
                "intuition": "Predators peak after prey peak.",
                "coreFormulas": ["dx/dt = a*x - b*x*y", "dy/dt = c*x*y - d*y"],
                "pitfalls": ["Expecting predator and prey peaks to coincide in phase."],
                "connections": {"prereqs": ["M01"], "next": []},
                "workedExamples": [
                    {"title": "Coexistence Equilibrium", "problem": "Solve dx/dt=0, dy/dt=0.", "steps": ["y*=a/b, x*=d/c"], "answer": "(d/c, a/b)"}
                ],
            },
        ],
        "quizzes": [
            {
                "id": "Q01",
                "moduleId": "M01",
                "tier": "L1",
                "question": "Under logistic growth dN/dt = rN(1 - N/K), at what population N is the total growth rate dN/dt maximized?",
                "options": ["N = 0", "N = K / 2", "N = K", "N = 2K"],
                "answerIndex": 1,
                "explanation": "rN(1 - N/K) is a downward parabola with roots at 0 and K, so its vertex is at N = K/2.",
            }
        ],
    }
    (root / "data" / "atlas_content.json").write_text(json.dumps(atlas_content, indent=2), encoding="utf-8")

    # data/bridge_courses.json
    bridges = {
        "bridges": [
            {
                "id": "B01",
                "title": "Ratios & Per-Capita Rates",
                "tier": "L0",
                "readMinutes": 10,
                "docPath": "textbook/bridges/B01_ratios.md",
                "unlocksModules": ["M01"],
                "summary": "Distinguish total change dN/dt from per-capita change (1/N)dN/dt.",
                "symbolGlossary": [{"symbol": "r", "meaning": "intrinsic per-capita growth rate"}],
                "zeroSkipDerivations": [{"title": "Per-capita division", "steps": ["Divide dN/dt by N"]}],
                "selfCheckQuiz": [
                    {
                        "question": "If N=100 and dN/dt=10/yr, what is the per-capita rate?",
                        "options": ["0.01/yr", "0.10/yr", "10/yr", "1000/yr"],
                        "answerIndex": 1,
                        "explanation": "10 / 100 = 0.10 per year.",
                    }
                ],
            }
        ]
    }
    (root / "data" / "bridge_courses.json").write_text(json.dumps(bridges, indent=2), encoding="utf-8")

    # data/lesson_guides.json (canonical 'units' dict keyed by unitId)
    guides = {
        "units": {
            "M01": {
                "unitId": "M01",
                "highSchoolHook": "Why does a pond of duckweed double fast at first and then stall?",
                "symbolGlossary": [{"symbol": "K", "meaning": "carrying capacity"}],
                "zeroSkipDerivations": [{"title": "Vertex of Logistic Rate", "steps": ["Peak occurs at exact midpoint K/2 = 50.0% of K."]}],
                "poeLab": {
                    "predictQuestion": "When will total new individuals per day be highest?",
                    "predictOptions": ["Near N=0", "Near N=K/2", "Near N=K"],
                    "predictAnswerIndex": 1,
                    "presets": [{"id": "p1", "label": "Low density", "hint": "Secret hint: peaks at 50.0% of K"}],
                    "observePrompts": ["Compare slope at N=0.1K, 0.5K, 0.9K."],
                    "explainSynthesis": "Secret synthesis: maximum dN/dt occurs at exactly 50.0% of K.",
                    "checkQuestion": "If K doubles, how does peak growth N* change?",
                    "checkOptions": ["Unchanged", "Doubles to 50.0% of new K"],
                    "checkAnswerIndex": 1,
                },
            }
        }
    }
    (root / "data" / "lesson_guides.json").write_text(json.dumps(guides, indent=2), encoding="utf-8")

    # data/tutor_hints.json
    hints = {
        "contentLicense": "CC-BY-NC-SA-4.0",
        "items": [
            {
                "quiz_id": "Q01",
                "module_id": "M01",
                "tier": "L1",
                "target_nodes": ["M01-01"],
                "remediation_nodes": ["PR01-01", "B01-01"],
                "hints": [
                    {"tier": 1, "prompt": "Sketch f(N) = N(1 - N/K) as a function of N between 0 and K."},
                    {"tier": 2, "prompt": "Notice f(N) vanishes at both N=0 and N=K; where does a symmetric parabola peak?"},
                    {"tier": 3, "prompt": "Differentiate f(N) = N - N^2/K with respect to N and set the derivative equal to zero."},
                ],
                "distractor_misconceptions": {
                    "A": {"misconception": "Confused zero population with maximum growth.", "socratic_probe": "If N=0, how many individuals can reproduce?", "review_node": "B01-01"},
                    "C": {"misconception": "Confused maximum population size with maximum growth rate.", "socratic_probe": "Plug N=K into (1 - N/K): what is the remaining growth factor?", "review_node": "PR01-01"},
                    "D": {"misconception": "Ignored negative feedback above carrying capacity.", "socratic_probe": "What is the sign of (1 - N/K) when N > K?", "review_node": "M01-01"},
                },
                "post_mastery_probe": "How would an Allee effect threshold change the lower root of dN/dt?",
            }
        ],
    }
    (root / "data" / "tutor_hints.json").write_text(json.dumps(hints, indent=2), encoding="utf-8")

    # data/media_manifest.json
    (root / "data" / "media_manifest.json").write_text(json.dumps({"items": []}, indent=2), encoding="utf-8")

    # data/curriculum_architecture.json (canonical schema)
    ca = {
        "schemaVersion": "3.0.0",
        "contentLicense": "CC-BY-NC-SA-4.0",
        "compatibleWithAtlas": "0.1.0-toy",
        "semanticZoomLevels": [
            {"level": 0, "name": "pillars", "labelZh": "学科支柱"},
            {"level": 1, "name": "backbone_and_branches", "labelZh": "主干与分支"},
            {"level": 2, "name": "atoms", "labelZh": "概念原子"},
        ],
        "canonicalDomains": {
            "enum": ["ecology", "bridge"],
            "legacyAliasMap": {},
        },
        "pillars": [
            {
                "pillarId": "PL1",
                "order": 1,
                "titleZh": "Single-Species Dynamics",
                "titleEn": "Single-Species Dynamics",
                "tagline": "Scaling & carrying capacity",
                "bigIdea": "Why can't biological populations grow exponentially forever?",
                "backboneUnits": ["PR01", "M01"],
                "branchUnits": [],
                "primaryBridges": ["B01"],
                "accentColor": "#2563eb",
            },
            {
                "pillarId": "PL2",
                "order": 2,
                "titleZh": "Interacting Species",
                "titleEn": "Interacting Species",
                "tagline": "Feedback & oscillation",
                "bigIdea": "Why do predator and prey populations cycle out of phase?",
                "backboneUnits": [],
                "branchUnits": ["M02"],
                "primaryBridges": [],
                "accentColor": "#7c3aed",
            },
        ],
        "unitRegistry": {
            "B01": {"pillarId": "PL1", "trackRole": "bridge", "backboneOrder": None, "canonicalDomain": "bridge", "coreAtoms": ["B01-01"], "deepeningAtoms": [], "directBridges": [], "sparkMinutes": 10, "readMinutes": 10},
            "PR01": {"pillarId": "PL1", "trackRole": "backbone", "backboneOrder": 1, "canonicalDomain": "ecology", "coreAtoms": ["PR01-01"], "deepeningAtoms": [], "directBridges": [], "sparkMinutes": 15, "readMinutes": 20},
            "M01": {"pillarId": "PL1", "trackRole": "backbone", "backboneOrder": 2, "canonicalDomain": "ecology", "coreAtoms": ["M01-01"], "deepeningAtoms": [], "directBridges": ["B01"], "sparkMinutes": 20, "readMinutes": 35},
            "M02": {"pillarId": "PL2", "trackRole": "branch", "backboneOrder": None, "canonicalDomain": "ecology", "coreAtoms": ["M02-01"], "deepeningAtoms": [], "directBridges": [], "sparkMinutes": 20, "readMinutes": 40},
        },
        "jitBridgeRules": [
            {
                "bridgeId": "B01",
                "skillKey": "per_capita_rates",
                "labelZh": "人均增长率桥接",
                "selfCheckPrompt": "Can you separate total dN/dt from per-capita (1/N)dN/dt?",
                "triggerSymptom": "Confusing total rate dN/dt with per-capita rate r",
                "directTriggerUnits": ["M01"],
                "directTriggerAtoms": ["M01-01"],
                "estimatedMinutes": 10,
            }
        ],
        "curiositySparks": [
            {
                "sparkId": "SPK-M01",
                "unitId": "M01",
                "pillarId": "PL1",
                "featuredHome": True,
                "badge": "Population Peak",
                "title": "Why harvesting too late or too early misses maximum yield",
                "paradox": "Why does harvesting fish too aggressively collapse yield even when fish are still plentiful?",
                "stakes": ["Predict whether growth is fastest when the pond is 10%, 50%, or 90% full."],
                "everydayAnchor": "Pond duckweed & sustainable fishery yield",
                "thinkingMethod": "Inspect boundary zeros and symmetry before computing derivatives",
                "spoilerSafeBlindSpot": "Most texts write the logistic formula without showing why peak yield does not happen at peak stock.",
                "textbookBlindSpot": {
                    "trap": "Assuming maximum total growth occurs near carrying capacity K instead of 50.0% of K.",
                    "scientistHeuristic": "Locate the two zeros (0 and K) and check the inflection midpoint 50.0% of K first.",
                },
                "realWorldLens": [
                    {"domain": "Fisheries", "mechanism": "Maximum sustainable yield (MSY) management"},
                    {"domain": "Epidemiology", "mechanism": "Epidemic inflection point timing"},
                ],
                "linkedNodeIds": ["M01-01"],
            }
        ],
        "routeTemplates": [
            {"mode": "2h_sprint", "labelZh": "Fast Ecology Backbone", "maxMinutes": 60, "startingDepthLayer": "spark", "usePrereqClosure": True, "jitBridges": True}
        ],
        "transitiveShortcuts": {"count": 0, "totalUniqueDirectedPairs": 3, "edges": []},
    }
    (root / "data" / "curriculum_architecture.json").write_text(json.dumps(ca, indent=2), encoding="utf-8")

    # CSVs (matching canonical Atlas CSV schemas)
    _write_csv(
        root / "data" / "knowledge_graph_nodes.csv",
        ["node_id", "label_zh", "label_en", "module_id", "domain", "tier", "one_liner", "core_formula", "applicability", "pitfall", "doc_path"],
        [
            {"node_id": "B01-01", "label_zh": "人均增长率桥接", "label_en": "Per-Capita Rates", "module_id": "B01", "domain": "bridge", "tier": "L0", "one_liner": "Distinguish total vs per-capita growth rate.", "core_formula": "r = (1/N) dN/dt", "applicability": "N > 0", "pitfall": "Confusing dN/dt with r", "doc_path": "textbook/bridges/B01_ratios.md"},
            {"node_id": "PR01-01", "label_zh": "种群密度与尺度", "label_en": "Population Density", "module_id": "PR01", "domain": "ecology", "tier": "L0", "one_liner": "Normalize counts by habitat area.", "core_formula": "rho = N / A", "applicability": "A > 0", "pitfall": "Comparing raw counts across unequal areas", "doc_path": "textbook/primers/PR01_units.md"},
            {"node_id": "M01-01", "label_zh": "逻辑斯蒂增长与环境容纳量", "label_en": "Logistic Growth", "module_id": "M01", "domain": "ecology", "tier": "L1", "one_liner": "Finite resources bend exponential growth into an S-curve approaching K.", "core_formula": "dN/dt = r N (1 - N/K)", "applicability": "Closed population with carrying capacity K", "pitfall": "Assuming max growth rate occurs near K", "doc_path": "textbook/01_logistic.md"},
            {"node_id": "M02-01", "label_zh": "捕食者-猎物耦合循环", "label_en": "Lotka-Volterra Cycles", "module_id": "M02", "domain": "ecology", "tier": "L2", "one_liner": "Coupled prey-predator feedback creates phase-lagged oscillations.", "core_formula": "dx/dt = ax - bxy; dy/dt = cxy - dy", "applicability": "Two-species well-mixed habitat", "pitfall": "Expecting in-phase peaks", "doc_path": "textbook/02_predator_prey.md"},
        ],
    )
    _write_csv(
        root / "data" / "knowledge_graph_edges.csv",
        ["source_id", "target_id", "relation_type", "rationale"],
        [
            {"source_id": "B01-01", "target_id": "M01-01", "relation_type": "bridge_for", "rationale": "Per-capita rate underlies r"},
            {"source_id": "PR01-01", "target_id": "M01-01", "relation_type": "primer_for", "rationale": "Density scales K"},
            {"source_id": "M01-01", "target_id": "M02-01", "relation_type": "prerequisite", "rationale": "Single-species precedes two-species"},
        ],
    )
    _write_csv(
        root / "data" / "learning_paths.csv",
        ["path_id", "path_name", "target_audience", "estimated_hours", "step_order", "target_id", "step_title", "goal", "check_milestone"],
        [
            {"path_id": "P0", "path_name": "Toy Ecology Path", "target_audience": "General", "estimated_hours": "2", "step_order": "1", "target_id": "PR01", "step_title": "Density", "goal": "Normalize counts", "check_milestone": "Compute density"},
            {"path_id": "P0", "path_name": "Toy Ecology Path", "target_audience": "General", "estimated_hours": "2", "step_order": "2", "target_id": "M01", "step_title": "Logistic", "goal": "Carrying capacity", "check_milestone": "Find peak growth N*"},
            {"path_id": "P0", "path_name": "Toy Ecology Path", "target_audience": "General", "estimated_hours": "2", "step_order": "3", "target_id": "M02", "step_title": "Cycles", "goal": "Predator-prey", "check_milestone": "Locate equilibrium"},
        ],
    )
    _write_csv(
        root / "data" / "verified_references.csv",
        ["ref_id", "title", "authors_or_org", "year_or_edition", "access_type", "license", "redistribution_status", "url_or_doi", "covered_modules", "why_recommended"],
        [
            {"ref_id": "R01", "title": "Toy Ecology Reference", "authors_or_org": "Open Ecology", "year_or_edition": "2024", "access_type": "Open Access", "license": "CC BY 4.0", "redistribution_status": "External bibliographic link only (not redistributed)", "url_or_doi": "https://example.org/ecology", "covered_modules": "PR01;M01;M02", "why_recommended": "Synthetic test ref"}
        ],
    )


def verify_synthetic_non_physics_reuse() -> None:
    print("\n[2] Zero-Code-Change Synthetic Non-Physics Subject Reuse Test (Statistical Ecology)")

    with tempfile.TemporaryDirectory(prefix="atlas_template_toy_") as tmp:
        toy_root = Path(tmp)
        _build_synthetic_ecology_curriculum(toy_root)

        eng = AtlasEngine(repo_root=toy_root)
        cat = eng.get_catalog()
        check(
            "AtlasEngine loads synthetic non-physics subject with zero engine modifications",
            cat.get("version") == "0.1.0-toy"
            and cat.get("counts", {}).get("nodes") == 4
            and cat.get("counts", {}).get("modules") == 2
            and cat.get("counts", {}).get("bridges") == 1,
            f"version={cat.get('version')}, counts={cat.get('counts')}",
        )

        bb = eng.get_curriculum_backbone()
        check(
            "Synthetic curriculum exposes 2 pillars, 2 backbone units, 1 branch unit, 1 bridge unit",
            bb.get("summary", {}).get("total_pillars") == 2
            and bb.get("summary", {}).get("backbone_units") == 2
            and bb.get("summary", {}).get("branch_units") == 1
            and bb.get("summary", {}).get("bridge_units") == 1,
            f"summary={bb.get('summary')}",
        )

        route = eng.personalize_route(goal_unit_or_node="M02", background="high_school", time_budget_minutes=60)
        seq_steps = (route.get("current_session") or []) + (route.get("deferred_steps") or [])
        seq_units = [s.get("unit_id") or s.get("node_id") for s in seq_steps]
        jit_ids = [b.get("bridge_id") or b.get("id") for b in (route.get("jit_bridges_on_demand") or [])]
        check(
            "MSMS route personalization orders ecology prerequisites and injects JIT bridge B01",
            any("M02" in str(u) for u in seq_units)
            and "B01" in jit_ids,
            f"seq={seq_units}, jit={jit_ids}",
        )

        sparks = eng.get_curiosity_sparks(unit_id="M01")
        sparks_txt = json.dumps(sparks, ensure_ascii=False)
        check(
            "Curiosity sparks on synthetic subject withhold post-lab numeric secret (50.0% of K)",
            sparks.get("count") == 1 and "50.0% of K" not in sparks_txt and "textbookBlindSpot" not in sparks_txt,
            f"count={sparks.get('count')}",
        )

        strict_les = eng.get_lesson("M01", section="all", strict_predict_first=True)
        strict_txt = json.dumps(strict_les, ensure_ascii=False)
        unlocked_les = eng.get_lesson("M01", section="all", include_poe_answers=True, strict_predict_first=False)
        check(
            "Strict Predict-First withholds synthetic secret (50.0% of K) and textbook_blind_spot until unlocked",
            "50.0% of K" not in strict_txt
            and "textbook_blind_spot" not in strict_les
            and "50.0% of K" in json.dumps(unlocked_les, ensure_ascii=False)
            and bool(unlocked_les.get("textbook_blind_spot")),
            "strict redacted; unlocked restored",
        )

        scaf_ok = True
        for lvl in ("l0", "l1", "l2", "l3", "l4"):
            sc = eng.adaptive_scaffold(quiz_id="Q01", level=lvl, attempt_count=1, learner_choice="C", learner_state=("frustrated" if lvl == "l4" else "neutral"))
            if sc.get("answer_revealed") is not False or "N = K / 2" in json.dumps(sc, ensure_ascii=False):
                scaf_ok = False
        check(
            "UCO adaptive_scaffold l0..l4 runs on synthetic subject with zero answer leakage",
            scaf_ok,
        )

        # Post-audit P1-3: verify MCP Server derives dynamic domain/tier/pillar enums from manifest and serves domain='ecology'
        srv = AtlasMCPServer(eng)
        init_resp = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 1,
                "method": "initialize",
                "params": {"protocolVersion": "2025-03-26", "capabilities": {}, "clientInfo": {"name": "toy-test", "version": "1.0"}},
            }
        )
        tlist_resp = srv.handle_request({"jsonrpc": "2.0", "id": 10, "method": "tools/list", "params": {}})
        tool_map = {t["name"]: t for t in (tlist_resp or {}).get("result", {}).get("tools", [])}
        eco_dom_enum = tool_map.get("search_atlas", {}).get("inputSchema", {}).get("properties", {}).get("domain", {}).get("enum", [])
        eco_pillar_enum = tool_map.get("get_curriculum_backbone", {}).get("inputSchema", {}).get("properties", {}).get("pillar_id", {}).get("enum", [])
        eco_search = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 11,
                "method": "tools/call",
                "params": {"name": "search_atlas", "arguments": {"query": "carrying capacity", "domain": "ecology"}},
            }
        )
        bad_dom_search = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 12,
                "method": "tools/call",
                "params": {"name": "search_atlas", "arguments": {"query": "carrying capacity", "domain": "physics"}},
            }
        )
        bb_resp = srv.handle_request(
            {
                "jsonrpc": "2.0",
                "id": 2,
                "method": "tools/call",
                "params": {"name": "get_curriculum_backbone", "arguments": {}},
            }
        )
        check(
            "AtlasMCPServer dynamically derives domain/pillar enums from manifest and serves search_atlas(domain='ecology')",
            init_resp is not None
            and init_resp.get("result", {}).get("serverInfo", {}).get("version") == "0.1.0-toy"
            and eco_dom_enum == ["ecology", "bridge"]
            and eco_pillar_enum == ["PL1", "PL2"]
            and eco_search is not None
            and not eco_search.get("result", {}).get("isError")
            and eco_search.get("result", {}).get("structuredContent", {}).get("total_matches", 0) >= 1
            and bad_dom_search is not None
            and bad_dom_search.get("error", {}).get("code") == -32602
            and bb_resp is not None
            and bb_resp.get("result", {}).get("structuredContent", {}).get("summary", {}).get("total_pillars") == 2,
            f"dom_enum={eco_dom_enum}, pillar_enum={eco_pillar_enum}",
        )

        # Post-audit P1-3: verify custom textbookLayout.rootDir & manifest redactionChapterIds + scripts/build.py portability
        import shutil
        custom_tb = toy_root / "custom_chapters"
        shutil.move(str(toy_root / "textbook"), str(custom_tb))
        (custom_tb / "02_predator_prey.md").write_text(
            "# 02 Predator-Prey Cycles\n\nLotka-Volterra phase plane.\n\n## Answer Key\n\nSecret solution: (d/c, a/b).\n",
            encoding="utf-8",
        )
        mf_path = toy_root / "template_manifest.json"
        mf_obj = json.loads(mf_path.read_text(encoding="utf-8"))
        mf_obj["textbookLayout"] = {
            "rootDir": "custom_chapters",
            "chapterGroups": [
                {"groupId": "bridges", "subdir": "bridges", "sortOffset": -100, "redactionMode": "details_blocks"},
                {"groupId": "main", "subdir": "", "sortOffset": 0, "redactionMode": "heading_cut", "redactionChapterIds": ["02"], "redactionHeadingKeyword": "Answer Key"},
            ],
        }
        mf_path.write_text(json.dumps(mf_obj, indent=2), encoding="utf-8")

        eng_custom = AtlasEngine(repo_root=toy_root)
        ch02_red = eng_custom.get_chapter("02", max_chars=20000)
        ch02_unl = eng_custom.get_chapter("02", include_solutions=True, learner_attempted=True, max_chars=20000)
        check(
            "AtlasEngine honors custom textbookLayout.rootDir ('custom_chapters') and manifest redactionChapterIds (['02'])",
            ch02_red.get("solutions_redacted") is True
            and "Secret solution" not in ch02_red.get("content", "")
            and ch02_unl.get("solutions_redacted") is False
            and "Secret solution" in ch02_unl.get("content", ""),
            f"redacted={ch02_red.get('solutions_redacted')}, unlocked={ch02_unl.get('solutions_redacted')}",
        )

        shutil.copytree(REPO_ROOT / "src", toy_root / "src")
        import build as atlas_build
        built_map = atlas_build.build_artifacts(toy_root)
        built_names = {p.name for p in built_map.keys()}
        compiled_txt = built_map[toy_root / "dist" / "textbook_compiled.md"].decode("utf-8")
        html_txt = built_map[toy_root / "dist" / "index.html"].decode("utf-8")
        check(
            "scripts/build.py builds all 5 dist/ artifacts on synthetic non-physics curriculum using template_manifest.json",
            built_names == {"index.html", "atlas_data_bundle.json", "textbook_compiled.md", "agent_catalog.json", "llms.txt"}
            and "Toy Statistical Ecology Atlas" in compiled_txt
            and "custom_chapters/01_logistic.md" in compiled_txt
            and "0.1.0-toy" in html_txt,
            f"artifacts={len(built_map)}",
        )



def main() -> int:
    print("=" * 72)
    print("Math-Physics Atlas — Reusable Template Contract Suite (v3.0.0-rc.1)")
    print("=" * 72)

    verify_production_template_contract()
    verify_synthetic_non_physics_reuse()

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("FAILURES:")
        for f in FAILED:
            print(f"  - {f}")
        print("=" * 72)
        return 1
    print("ALL TEMPLATE CONTRACT & SYNTHETIC PORTABILITY CHECKS PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
