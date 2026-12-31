#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Zero-dependency core query, prerequisite-DAG, and Socratic tutoring engine
for Math-Physics Atlas (Python 3.9+ standard library only).

Shared single source of truth used by:
  - scripts/atlas_cli.py   (structured JSON/Markdown Agent CLI)
  - scripts/atlas_mcp.py   (stdlib MCP JSON-RPC 2.0 stdio server)
  - scripts/build.py       (dist/agent_catalog.json & dist/llms.txt generation)

Pedagogical anti-spoiler contract:
  - Quiz answers and full explanations are withheld by default across catalog,
    search, quiz listing, quiz retrieval, and hint retrieval.
  - Evaluating a wrong learner attempt returns distractor-specific misconception
    diagnostics, a Socratic probe, and prerequisite remediation nodes while
    keeping the correct answer hidden until either the learner succeeds or
    explicitly requests reveal after >= 3 attempts.
"""

from __future__ import annotations

import csv
import json
import math
import re
from collections import defaultdict
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional, Sequence, Set, Tuple

TIER_ORDER: Dict[str, int] = {"L0": 0, "L1": 1, "L2": 2, "L3": 3}
VALID_DOMAINS: Tuple[str, ...] = ("math", "physics", "measurement", "primer", "bridge")
OPTION_LETTERS: Tuple[str, ...] = ("A", "B", "C", "D")
PREREQ_EDGE_TYPES_CORE: Set[str] = {"prerequisite"}
PREREQ_EDGE_TYPES_WITH_PRIMERS: Set[str] = {"prerequisite", "primer_for", "bridge_for"}

CHAPTER_SORT_KEYS: Dict[str, Tuple[int, str]] = {
    "00": (0, "00"),
    "PR01": (1, "PR01"),
    "PR02": (2, "PR02"),
    "PR03": (3, "PR03"),
    "PR04": (4, "PR04"),
    "B01": (5, "B01"),
    "B02": (6, "B02"),
    "B03": (7, "B03"),
    "B04": (8, "B04"),
    "B05": (9, "B05"),
    "B06": (10, "B06"),
}


class AtlasError(ValueError):
    """Structured domain error raised on unknown IDs or invalid query arguments."""

    def __init__(self, code: str, message: str, details: Optional[Dict[str, Any]] = None) -> None:
        super().__init__(message)
        self.code = code
        self.message = message
        self.details = details or {}

    def to_dict(self) -> Dict[str, Any]:
        out: Dict[str, Any] = {"error": {"code": self.code, "message": self.message}}
        if self.details:
            out["error"]["details"] = self.details
        return out


def _read_csv(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(row) for row in csv.DictReader(f)]


def _normalize_id(raw: str) -> str:
    if not isinstance(raw, str):
        raise AtlasError("INVALID_ARGUMENT", f"Identifier must be a string (got {type(raw).__name__}).")
    return raw.strip().upper()


def _require_int(
    value: Any,
    name: str,
    min_value: int,
    max_value: Optional[int] = None,
    code: str = "INVALID_ARGUMENT",
) -> int:
    """Validate an integer argument strictly (rejecting booleans and non-integers)."""
    if isinstance(value, bool) or not isinstance(value, int):
        raise AtlasError(code, f"{name} must be an integer (got {value!r}).")
    if value < min_value or (max_value is not None and value > max_value):
        bound = f"between {min_value} and {max_value}" if max_value is not None else f">= {min_value}"
        raise AtlasError(code, f"{name} must be {bound} (got {value}).")
    return value


def _normalize_choice(raw: Any) -> int:
    """Convert 'A'/'B'/'C'/'D' or 0/1/2/3 into option index 0..3."""
    if isinstance(raw, bool):
        raise AtlasError("INVALID_CHOICE", "Choice must be A, B, C, D or integer 0..3.")
    if isinstance(raw, int):
        if 0 <= raw <= 3:
            return raw
        raise AtlasError("INVALID_CHOICE", f"Choice index out of range: {raw} (expected 0..3).")
    s = str(raw).strip().upper()
    if s in OPTION_LETTERS:
        return OPTION_LETTERS.index(s)
    if s in {"0", "1", "2", "3"}:
        return int(s)
    raise AtlasError(
        "INVALID_CHOICE",
        f"Invalid quiz choice {raw!r}; expected A, B, C, D (or 0..3).",
    )


def _tokenize_query(query: str) -> List[str]:
    """Extract lowercase ASCII tokens and CJK phrases/bigrams for bilingual search."""
    q = query.strip().lower()
    if not q:
        return []
    tokens: List[str] = []
    # ASCII/alphanumeric words and IDs like M10-04, Q30, SVD, GUM
    for tok in re.findall(r"[a-z0-9][a-z0-9_\-\.]*", q):
        if tok not in tokens:
            tokens.append(tok)
    # CJK contiguous segments + overlapping 2-char bigrams for recall
    for seg in re.findall(r"[\u4e00-\u9fff]+", q):
        if seg not in tokens:
            tokens.append(seg)
        if len(seg) >= 2:
            for i in range(len(seg) - 1):
                bg = seg[i : i + 2]
                if bg not in tokens:
                    tokens.append(bg)
    return tokens


def _score_text(query_lower: str, tokens: Sequence[str], primary: str, secondary: str = "") -> float:
    """Deterministic bilingual relevance score."""
    p = primary.lower()
    s = secondary.lower()
    score = 0.0
    if query_lower in p:
        score += 12.0
    elif query_lower in s:
        score += 6.0
    for tok in tokens:
        w = 3.0 if len(tok) >= 3 else 1.5
        if tok in p:
            score += w * 2.0
        elif tok in s:
            score += w
    return round(score, 3)


def _parse_markdown_sections(md_text: str) -> List[Dict[str, Any]]:
    """Parse Markdown ## / ### headings with character spans (skipping fenced code blocks)."""
    lines = md_text.splitlines(keepends=True)
    headings: List[Tuple[int, int, str, int]] = []  # (level, line_no, title, char_start)
    pos = 0
    in_fence = False
    for idx, line in enumerate(lines, start=1):
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            pos += len(line)
            continue
        if not in_fence:
            m = re.match(r"^(#{1,4})\s+(.+?)\s*#*\s*$", line.rstrip("\r\n"))
            if m:
                headings.append((len(m.group(1)), idx, m.group(2).strip(), pos))
        pos += len(line)

    sections: List[Dict[str, Any]] = []
    total_len = len(md_text)
    for i, (lvl, line_no, title, start_char) in enumerate(headings):
        end_char = total_len
        for j in range(i + 1, len(headings)):
            if headings[j][0] <= lvl:
                end_char = headings[j][3]
                break
        sections.append(
            {
                "index": i + 1,
                "level": lvl,
                "line": line_no,
                "title": title,
                "start_char": start_char,
                "end_char": end_char,
                "char_length": end_char - start_char,
            }
        )
    return sections


def _chapter_id_from_path(rel_posix: str) -> str:
    name = Path(rel_posix).name
    m_pr = re.match(r"^(PR\d{2})_", name)
    if m_pr:
        return m_pr.group(1)
    m_br = re.match(r"^(B\d{2})_", name)
    if m_br:
        return m_br.group(1)
    m_num = re.match(r"^(\d{2})_", name)
    if m_num:
        return m_num.group(1)
    return Path(rel_posix).stem


def _chapter_sort_key(ch_id: str) -> Tuple[int, str]:
    if ch_id in CHAPTER_SORT_KEYS:
        return CHAPTER_SORT_KEYS[ch_id]
    m_br = re.fullmatch(r"B(\d{2})", ch_id)
    if m_br:
        return (4 + int(m_br.group(1)), ch_id)
    if ch_id.isdigit():
        return (20 + int(ch_id), ch_id)
    return (99, ch_id)


class AtlasEngine:
    """In-memory read-only Math-Physics Atlas tutoring & curriculum engine."""

    def __init__(self, repo_root: Optional[Path] = None) -> None:
        self.repo_root = (repo_root or Path(__file__).resolve().parent.parent).resolve()
        self.data_dir = self.repo_root / "data"
        self.textbook_dir = self.repo_root / "textbook"

        ver_path = self.repo_root / "VERSION"
        self.version = ver_path.read_text(encoding="utf-8").strip() if ver_path.is_file() else "unknown"

        with (self.data_dir / "atlas_content.json").open("r", encoding="utf-8") as f:
            self.content: Dict[str, Any] = json.load(f)

        hints_path = self.data_dir / "tutor_hints.json"
        if hints_path.is_file():
            with hints_path.open("r", encoding="utf-8") as f:
                self.hints_doc: Dict[str, Any] = json.load(f)
        else:
            self.hints_doc = {"schemaVersion": "1.0.0", "items": []}

        bridges_path = self.data_dir / "bridge_courses.json"
        if bridges_path.is_file():
            with bridges_path.open("r", encoding="utf-8") as f:
                self.bridges_doc: Dict[str, Any] = json.load(f)
        else:
            self.bridges_doc = {"schemaVersion": "2.0.0", "bridges": []}

        lesson_guides_path = self.data_dir / "lesson_guides.json"
        if lesson_guides_path.is_file():
            with lesson_guides_path.open("r", encoding="utf-8") as f:
                self.lesson_guides_doc: Dict[str, Any] = json.load(f)
        else:
            self.lesson_guides_doc = {"schemaVersion": "2.0.0", "unitCount": 0, "units": {}}

        media_path = self.data_dir / "media_manifest.json"
        if media_path.is_file():
            with media_path.open("r", encoding="utf-8") as f:
                self.media_doc: Dict[str, Any] = json.load(f)
        else:
            self.media_doc = {"schemaVersion": "2.0.0", "count": 0, "totalBytes": 0, "items": []}

        self.nodes: List[Dict[str, str]] = _read_csv(self.data_dir / "knowledge_graph_nodes.csv")
        self.edges: List[Dict[str, str]] = _read_csv(self.data_dir / "knowledge_graph_edges.csv")
        self.path_rows: List[Dict[str, str]] = _read_csv(self.data_dir / "learning_paths.csv")
        self.references: List[Dict[str, str]] = _read_csv(self.data_dir / "verified_references.csv")

        # Primary lookup indices
        self.node_by_id: Dict[str, Dict[str, str]] = {n["node_id"]: n for n in self.nodes}
        self.bridges: List[Dict[str, Any]] = list(self.bridges_doc.get("bridges", []))
        self.bridge_by_id: Dict[str, Dict[str, Any]] = {b["id"]: b for b in self.bridges}
        self.module_by_id: Dict[str, Dict[str, Any]] = {m["id"]: m for m in self.content.get("modules", [])}
        self.primer_by_id: Dict[str, Dict[str, Any]] = {p["id"]: p for p in self.content.get("primers", [])}
        self.unit_by_id: Dict[str, Dict[str, Any]] = {
            **self.bridge_by_id,
            **self.primer_by_id,
            **self.module_by_id,
        }
        self.lesson_guides_by_id: Dict[str, Dict[str, Any]] = dict(self.lesson_guides_doc.get("units", {}))
        self.media_items: List[Dict[str, Any]] = list(self.media_doc.get("items", []))
        self.media_by_id: Dict[str, Dict[str, Any]] = {m["id"]: m for m in self.media_items}
        self.quiz_by_id: Dict[str, Dict[str, Any]] = {q["id"]: q for q in self.content.get("quizzes", [])}
        self.hint_by_quiz: Dict[str, Dict[str, Any]] = {
            h["quiz_id"]: h for h in self.hints_doc.get("items", [])
        }
        self.ref_by_id: Dict[str, Dict[str, str]] = {r["ref_id"]: r for r in self.references}

        # Graph indices
        self.nodes_by_unit: Dict[str, List[str]] = defaultdict(list)
        for n in self.nodes:
            self.nodes_by_unit[n["module_id"]].append(n["node_id"])

        self.quizzes_by_unit: Dict[str, List[str]] = defaultdict(list)
        self.quizzes_by_node: Dict[str, List[str]] = defaultdict(list)
        for q in self.content.get("quizzes", []):
            qid = q["id"]
            self.quizzes_by_unit[q["moduleId"]].append(qid)
            hint_entry = self.hint_by_quiz.get(qid, {})
            for nid in hint_entry.get("target_nodes", []):
                if qid not in self.quizzes_by_node[nid]:
                    self.quizzes_by_node[nid].append(qid)

        self.incoming_edges: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        self.outgoing_edges: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        for e in self.edges:
            self.outgoing_edges[e["source_id"]].append(e)
            self.incoming_edges[e["target_id"]].append(e)

        # Learning paths grouped by path_id
        self.paths_by_id: Dict[str, Dict[str, Any]] = {}
        grouped_steps: Dict[str, List[Dict[str, str]]] = defaultdict(list)
        for row in self.path_rows:
            grouped_steps[row["path_id"]].append(row)
        for pid in sorted(grouped_steps.keys()):
            rows = sorted(grouped_steps[pid], key=lambda r: int(r["step_order"]))
            head = rows[0]
            self.paths_by_id[pid] = {
                "path_id": pid,
                "path_name": head["path_name"],
                "target_audience": head["target_audience"],
                "estimated_hours": float(head["estimated_hours"]),
                "step_count": len(rows),
                "steps": [
                    {
                        "step_order": int(r["step_order"]),
                        "target_id": r["target_id"],
                        "step_title": r["step_title"],
                        "goal": r["goal"],
                        "check_milestone": r["check_milestone"],
                        "quiz_ids": list(self.quizzes_by_unit.get(r["target_id"], [])),
                    }
                    for r in rows
                ],
            }

        # Textbook chapters index
        self.chapters: List[Dict[str, Any]] = self._load_chapters()
        self.chapter_by_id: Dict[str, Dict[str, Any]] = {c["chapter_id"]: c for c in self.chapters}
        self.chapter_by_path: Dict[str, Dict[str, Any]] = {c["path"]: c for c in self.chapters}

    def _load_chapters(self) -> List[Dict[str, Any]]:
        candidates: List[Path] = []
        if self.textbook_dir.is_dir():
            candidates.extend(sorted(self.textbook_dir.glob("*.md")))
            primers_dir = self.textbook_dir / "primers"
            if primers_dir.is_dir():
                candidates.extend(sorted(primers_dir.glob("*.md")))
            bridges_dir = self.textbook_dir / "bridges"
            if bridges_dir.is_dir():
                candidates.extend(sorted(bridges_dir.glob("*.md")))
        chapters: List[Dict[str, Any]] = []
        for path in candidates:
            rel = path.relative_to(self.repo_root).as_posix()
            ch_id = _chapter_id_from_path(rel)
            text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
            sections = _parse_markdown_sections(text)
            title = sections[0]["title"] if sections else path.stem
            chapters.append(
                {
                    "chapter_id": ch_id,
                    "path": rel,
                    "title": title,
                    "char_count": len(text),
                    "sections": sections,
                    "_text": text,
                }
            )
        chapters.sort(key=lambda c: (_chapter_sort_key(c["chapter_id"]), c["path"]))
        return chapters

    # ------------------------------------------------------------------
    # Internal Anti-Spoiler & Media Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _serialize_media_item(item: Dict[str, Any]) -> Dict[str, Any]:
        return {
            "id": item["id"],
            "source_type": item.get("source_type", ""),
            "local_path": item.get("local_path", ""),
            "mime": item.get("mime", ""),
            "license": item.get("license", ""),
            "license_url": item.get("license_url", ""),
            "author": item.get("author", ""),
            "source_url": item.get("source_url", ""),
            "units": list(item.get("units", [])),
            "role": item.get("role", ""),
            "width": item.get("width"),
            "height": item.get("height"),
            "bytes": item.get("bytes"),
            "caption_zh": item.get("caption_zh", ""),
            "observation_points_zh": list(item.get("observation_points_zh", [])),
        }

    def _resolve_figures(self, figure_ids: Sequence[str]) -> List[Dict[str, Any]]:
        resolved: List[Dict[str, Any]] = []
        for fid in figure_ids:
            item = self.media_by_id.get(fid)
            if item is not None:
                resolved.append(self._serialize_media_item(item))
        return resolved

    @staticmethod
    def _sanitize_poe_lab(
        poe_lab: Dict[str, Any],
        include_poe_answers: bool = False,
        strict_predict_first: bool = False,
    ) -> Dict[str, Any]:
        spoiler_keys = {
            "predictAnswerIndex",
            "predictExplanation",
            "predictRationale",
            "checkQuestion",
            "checkOptions",
            "checkChoices",
            "checkAnswerIndex",
            "checkExplanation",
            "checkRationale",
            "explainSynthesis",
        }
        out: Dict[str, Any] = {}
        for k, v in poe_lab.items():
            if not include_poe_answers and k in spoiler_keys:
                continue
            if k == "presets" and isinstance(v, list):
                cleaned_presets: List[Dict[str, Any]] = []
                for preset in v:
                    if isinstance(preset, dict):
                        if include_poe_answers:
                            cleaned_presets.append(dict(preset))
                        else:
                            cleaned_presets.append(
                                {pk: pv for pk, pv in preset.items() if pk != "hint"}
                            )
                    else:
                        cleaned_presets.append(preset)
                out[k] = cleaned_presets
            else:
                out[k] = v
        hide_observe = bool(strict_predict_first) and not bool(include_poe_answers)
        if hide_observe:
            out["observePrompts"] = []
        out["answers_revealed"] = bool(include_poe_answers)
        out["explain_redacted"] = not bool(include_poe_answers)
        out["preset_hints_redacted"] = not bool(include_poe_answers)
        out["check_redacted"] = not bool(include_poe_answers)
        out["observe_redacted"] = hide_observe
        if not include_poe_answers:
            out["poe_redaction_note"] = (
                "Anti-spoiler guard active: predictAnswerIndex, predictExplanation, checkQuestion, "
                "checkOptions, checkAnswerIndex, checkExplanation, explainSynthesis, and presets[].hint "
                "are hidden by default"
                + (" (and observePrompts + post-lab derivations/examples are withheld in strict_predict_first mode)" if hide_observe else "")
                + "; pass include_poe_answers=true only after the learner completes Predict -> Operate -> Observe."
            )
        return out

    def _build_sanitized_lesson_guide(
        self,
        uid: str,
        include_poe_answers: bool = False,
        strict_predict_first: bool = False,
    ) -> Optional[Dict[str, Any]]:
        raw = self.lesson_guides_by_id.get(uid)
        if not raw:
            return None
        fig_ids = list(raw.get("figureIds", []))
        has_poe = isinstance(raw.get("poeLab"), dict)
        redact_post_lab = bool(strict_predict_first) and has_poe and not bool(include_poe_answers)
        guide: Dict[str, Any] = {
            "readingTime": raw.get("readingTime", ""),
            "hsEntryStory": raw.get("hsEntryStory", ""),
            "prerequisites": list(raw.get("prerequisites", [])),
            "symbolGlossary": list(raw.get("symbolGlossary", [])),
            "ladderSteps": list(raw.get("ladderSteps", [])),
            "zeroSkipDerivations": [] if redact_post_lab else list(raw.get("zeroSkipDerivations", [])),
            "conditionsAndCounterexamples": [] if redact_post_lab else list(raw.get("conditionsAndCounterexamples", [])),
            "workedExamples": [] if redact_post_lab else list(raw.get("workedExamples", [])),
            "figureIds": fig_ids,
            "figures": self._resolve_figures(fig_ids),
            "post_lab_redacted": redact_post_lab,
        }
        if redact_post_lab:
            guide["withheld_counts"] = {
                "zeroSkipDerivations": len(raw.get("zeroSkipDerivations", [])),
                "conditionsAndCounterexamples": len(raw.get("conditionsAndCounterexamples", [])),
                "workedExamples": len(raw.get("workedExamples", [])),
            }
        if has_poe:
            guide["poeLab"] = self._sanitize_poe_lab(
                raw["poeLab"],
                include_poe_answers=include_poe_answers,
                strict_predict_first=strict_predict_first,
            )
        return guide

    # ------------------------------------------------------------------
    # Public Query API (all JSON-serializable, spoiler-free by default)
    # ------------------------------------------------------------------

    def get_catalog(self) -> Dict[str, Any]:
        """Return compact machine-readable curriculum catalog (zero quiz answers)."""
        return {
            "version": self.version,
            "schema_version": "2.0.0",
            "title": self.content.get("projectTitle", "数学物理知识图谱与交互教材"),
            "title_en": self.content.get("meta", {}).get(
                "titleEn", "Math-Physics Interactive Knowledge Atlas & Open Textbook"
            ),
            "licenses": {
                "code": self.content.get("meta", {}).get("codeLicense", "PolyForm-Noncommercial-1.0.0"),
                "content": self.content.get("meta", {}).get("contentLicense", "CC-BY-NC-SA-4.0"),
            },
            "conventions": self.content.get("conventions", {}),
            "anti_spoiler_policy": {
                "answers_withheld_by_default": True,
                "hint_tiers": [1, 2, 3],
                "rule": (
                    "Tutoring agents must present questions without solutions, elicit learner "
                    "attempts first, diagnose misconceptions, escalate hints from Tier 1 to Tier 3, "
                    "withhold bridge self-check and POE lab answers by default, and never complete "
                    "graded assignments on the learner's behalf."
                ),
            },
            "counts": {
                "bridges": len(self.bridge_by_id),
                "primers": len(self.primer_by_id),
                "modules": len(self.module_by_id),
                "lesson_guides": len(self.lesson_guides_by_id),
                "media": len(self.media_items),
                "nodes": len(self.nodes),
                "edges": len(self.edges),
                "learning_paths": len(self.paths_by_id),
                "quizzes": len(self.quiz_by_id),
                "hint_profiles": len(self.hint_by_quiz),
                "textbook_chapters": len(self.chapters),
                "verified_references": len(self.references),
            },
            "lesson_guides_count": len(self.lesson_guides_by_id),
            "media_count": len(self.media_items),
            "bridges": self.list_bridges()["bridges"],
            "primers": [
                {
                    "id": p["id"],
                    "title": p["title"],
                    "title_en": p.get("titleEn", ""),
                    "domain": p["domain"],
                    "tier": p["tier"],
                    "read_minutes": p["readMinutes"],
                    "doc_path": p["docPath"],
                    "bridges_to": p.get("bridgesTo", []),
                    "quiz_ids": list(self.quizzes_by_unit.get(p["id"], [])),
                }
                for p in self.content.get("primers", [])
            ],
            "modules": [
                {
                    "id": m["id"],
                    "title": m["title"],
                    "title_en": m.get("enTitle", ""),
                    "domain": m["domain"],
                    "tier": m["tier"],
                    "read_minutes": m["readMinutes"],
                    "doc_path": m["docPath"],
                    "node_ids": list(self.nodes_by_unit.get(m["id"], [])),
                    "quiz_ids": list(self.quizzes_by_unit.get(m["id"], [])),
                    "prereqs": m.get("connections", {}).get("prereqs", []),
                    "next": m.get("connections", {}).get("next", []),
                }
                for m in self.content.get("modules", [])
            ],
            "learning_paths": [
                {
                    "path_id": p["path_id"],
                    "path_name": p["path_name"],
                    "estimated_hours": p["estimated_hours"],
                    "step_count": p["step_count"],
                    "unit_sequence": [s["target_id"] for s in p["steps"]],
                }
                for p in self.paths_by_id.values()
            ],
            "chapters": [
                {
                    "chapter_id": c["chapter_id"],
                    "path": c["path"],
                    "title": c["title"],
                    "char_count": c["char_count"],
                    "section_count": len(c["sections"]),
                }
                for c in self.chapters
            ],
        }

    def list_units(self) -> Dict[str, Any]:
        """List all curriculum units (6 bridges, 4 primers, 12 modules) with guide/media counts."""
        cat = self.get_catalog()
        return {
            "counts": {
                "bridges": len(self.bridge_by_id),
                "primers": len(self.primer_by_id),
                "modules": len(self.module_by_id),
                "lesson_guides_count": len(self.lesson_guides_by_id),
                "media_count": len(self.media_items),
            },
            "lesson_guides_count": len(self.lesson_guides_by_id),
            "media_count": len(self.media_items),
            "bridges": cat["bridges"],
            "primers": cat["primers"],
            "modules": cat["modules"],
        }

    def list_bridges(self) -> Dict[str, Any]:
        """List all high-school bridge micro-courses (B01..B06) without quiz answers."""
        items = [
            {
                "id": b["id"],
                "title": b["title"],
                "titleEn": b.get("titleEn", ""),
                "tier": b.get("tier", "L0"),
                "readMinutes": b.get("readMinutes", 10),
                "hsStartingPoint": b.get("hsStartingPoint", ""),
                "unlocksModules": list(b.get("unlocksModules", [])),
                "docPath": b.get("docPath", ""),
                "figureIds": list(b.get("figureIds", [])),
                "selfCheckCount": len(b.get("selfCheckQuiz", [])),
            }
            for b in self.bridges
        ]
        return {"count": len(items), "bridges": items}

    def get_bridge(self, bridge_id: str, include_answers: bool = False) -> Dict[str, Any]:
        """Retrieve a full high-school bridge micro-course (spoiler-free selfCheckQuiz by default)."""
        bid = _normalize_id(bridge_id)
        if bid not in self.bridge_by_id:
            raise AtlasError(
                "BRIDGE_NOT_FOUND",
                f"Unknown bridge course ID: {bridge_id!r} (expected B01..B06).",
                {"valid_bridge_ids": sorted(self.bridge_by_id.keys())},
            )
        b = self.bridge_by_id[bid]
        fig_ids = list(b.get("figureIds", []))
        sanitized_quiz: List[Dict[str, Any]] = []
        for q in b.get("selfCheckQuiz", []):
            item: Dict[str, Any] = {
                "id": q["id"],
                "prompt": q["prompt"],
                "choices": list(q.get("choices", [])),
                "answer_revealed": bool(include_answers),
            }
            if include_answers:
                ans_idx = int(q["answerIndex"])
                item["answerIndex"] = ans_idx
                item["answer_letter"] = OPTION_LETTERS[ans_idx]
                item["explanation"] = q.get("explanation", "")
            sanitized_quiz.append(item)

        return {
            "id": b["id"],
            "title": b["title"],
            "titleEn": b.get("titleEn", ""),
            "tier": b.get("tier", "L0"),
            "domain": b.get("domain", "桥接短课"),
            "readMinutes": b.get("readMinutes", 10),
            "docPath": b.get("docPath", ""),
            "hsStartingPoint": b.get("hsStartingPoint", ""),
            "unlocksModules": list(b.get("unlocksModules", [])),
            "publicHook": b.get("publicHook", ""),
            "intuition": b.get("intuition", ""),
            "symbolGlossary": list(b.get("symbolGlossary", [])),
            "coreConcepts": list(b.get("coreConcepts", [])),
            "zeroSkipDerivations": list(b.get("zeroSkipDerivations", [])),
            "workedExamples": list(b.get("workedExamples", [])),
            "pitfalls": list(b.get("pitfalls", [])),
            "figureIds": fig_ids,
            "figures": self._resolve_figures(fig_ids),
            "selfCheckCount": len(sanitized_quiz),
            "selfCheckQuiz": sanitized_quiz,
            "answers_revealed": bool(include_answers),
        }

    def list_media(self, unit_id: Optional[str] = None) -> Dict[str, Any]:
        """List verified visual assets, optionally filtered by unit ID (B01..B06, PR01..PR04, M01..M12)."""
        uid = _normalize_id(unit_id) if unit_id else None
        if uid and uid not in self.unit_by_id:
            raise AtlasError(
                "UNIT_NOT_FOUND",
                f"Unknown unit ID: {unit_id!r}.",
                {"valid_unit_ids": sorted(self.unit_by_id.keys())},
            )
        items: List[Dict[str, Any]] = []
        for raw in self.media_items:
            units = [u.upper() for u in raw.get("units", [])]
            if uid and uid not in units:
                continue
            items.append(self._serialize_media_item(raw))
        return {"count": len(items), "unit_filter": uid, "items": items}

    def search(
        self,
        query: str,
        types: Optional[Sequence[str]] = None,
        domain: Optional[str] = None,
        tier: Optional[str] = None,
        limit: int = 10,
    ) -> Dict[str, Any]:
        """Search nodes, modules, primers, bridges, spoiler-free quizzes, chapters, references, and media."""
        q_clean = query.strip() if isinstance(query, str) else ""
        if not q_clean:
            raise AtlasError("EMPTY_QUERY", "Search query must be a non-empty string.")
        limit = _require_int(limit, "limit", 1, 50, "INVALID_LIMIT")

        allowed_types = {"node", "module", "primer", "bridge", "quiz", "chapter", "reference", "media"}
        if types is not None:
            if isinstance(types, str) or not isinstance(types, (list, tuple, set)):
                raise AtlasError("INVALID_TYPE", "types must be a list of entity type names.")
            target_types = set()
            for t in types:
                if not isinstance(t, str):
                    raise AtlasError("INVALID_TYPE", f"Search type must be a string (got {type(t).__name__}).")
                if t.strip():
                    target_types.add(t.strip().lower())
            bad = sorted(target_types - allowed_types)
            if bad:
                raise AtlasError(
                    "INVALID_TYPE",
                    f"Unknown search type(s): {bad}. Allowed: {sorted(allowed_types)}.",
                )
            if not target_types:
                target_types = allowed_types
        else:
            target_types = allowed_types

        dom_filter = domain.strip().lower() if isinstance(domain, str) and domain.strip() else None
        if dom_filter and dom_filter not in VALID_DOMAINS:
            raise AtlasError(
                "INVALID_DOMAIN",
                f"Unknown domain {dom_filter!r}; expected one of {list(VALID_DOMAINS)}.",
            )
        tier_filter = tier.strip().upper() if isinstance(tier, str) and tier.strip() else None
        if tier_filter and tier_filter not in TIER_ORDER:
            raise AtlasError("INVALID_TIER", f"Unknown tier {tier_filter!r}; expected L0, L1, L2, or L3.")

        q_lower = q_clean.lower()
        tokens = _tokenize_query(q_clean)
        hits: List[Dict[str, Any]] = []

        if "node" in target_types:
            for n in self.nodes:
                if dom_filter and n["domain"].lower() != dom_filter:
                    continue
                if tier_filter and n["tier"].upper() != tier_filter:
                    continue
                primary = f"{n['node_id']} {n['label_zh']} {n['label_en']} {n['module_id']}"
                secondary = f"{n['one_liner']} {n['core_formula']} {n['applicability']} {n['pitfall']}"
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hits.append(
                        {
                            "type": "node",
                            "id": n["node_id"],
                            "title": n["label_zh"],
                            "title_en": n["label_en"],
                            "module_id": n["module_id"],
                            "domain": n["domain"],
                            "tier": n["tier"],
                            "snippet": n["one_liner"],
                            "doc_path": n["doc_path"],
                            "score": sc,
                        }
                    )

        if "module" in target_types:
            for m in self.content.get("modules", []):
                if dom_filter and m["domain"].lower() != dom_filter:
                    continue
                if tier_filter and m["tier"].upper() != tier_filter:
                    continue
                guide = self.lesson_guides_by_id.get(m["id"], {})
                gloss_txt = " ".join(
                    f"{g.get('symbol', '')} {g.get('name', '')} {g.get('plainMeaning', '')} {g.get('hsAnalogy', '')}"
                    for g in guide.get("symbolGlossary", [])
                )
                primary = f"{m['id']} {m['title']} {m.get('enTitle', '')}"
                eq_text = " ".join(e.get("label", "") + " " + e.get("expr", "") for e in m.get("coreEquations", []))
                secondary = (
                    f"{m.get('publicHook', '')} {m.get('intuition', '')} {eq_text} "
                    f"{guide.get('hsEntryStory', '')} {gloss_txt}"
                )
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hits.append(
                        {
                            "type": "module",
                            "id": m["id"],
                            "title": m["title"],
                            "title_en": m.get("enTitle", ""),
                            "domain": m["domain"],
                            "tier": m["tier"],
                            "snippet": m.get("publicHook", ""),
                            "doc_path": m["docPath"],
                            "score": sc,
                        }
                    )

        if "primer" in target_types:
            for p in self.content.get("primers", []):
                if dom_filter and p["domain"].lower() != dom_filter:
                    continue
                if tier_filter and p["tier"].upper() != tier_filter:
                    continue
                guide = self.lesson_guides_by_id.get(p["id"], {})
                gloss_txt = " ".join(
                    f"{g.get('symbol', '')} {g.get('name', '')} {g.get('plainMeaning', '')} {g.get('hsAnalogy', '')}"
                    for g in guide.get("symbolGlossary", [])
                )
                primary = f"{p['id']} {p['title']} {p.get('titleEn', '')}"
                secondary = (
                    f"{p.get('publicHook', '')} {p.get('intuition', '')} "
                    f"{guide.get('hsEntryStory', '')} {gloss_txt}"
                )
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hits.append(
                        {
                            "type": "primer",
                            "id": p["id"],
                            "title": p["title"],
                            "title_en": p.get("titleEn", ""),
                            "domain": p["domain"],
                            "tier": p["tier"],
                            "snippet": p.get("publicHook", ""),
                            "doc_path": p["docPath"],
                            "score": sc,
                        }
                    )

        if "bridge" in target_types:
            for b in self.bridges:
                b_dom = b.get("domain", "桥接短课")
                if dom_filter and b_dom.lower() != dom_filter:
                    continue
                if tier_filter and b.get("tier", "L0").upper() != tier_filter:
                    continue
                # Anti-spoiler: never index selfCheckQuiz answerIndex or explanation!
                gloss_txt = " ".join(
                    f"{g.get('symbol', '')} {g.get('name', '')} {g.get('plainMeaning', '')} {g.get('hsAnalogy', '')}"
                    for g in b.get("symbolGlossary", [])
                )
                concept_txt = " ".join(
                    f"{c.get('title', '')} {c.get('plainExplanation', '')} {c.get('formula', '')}"
                    for c in b.get("coreConcepts", [])
                )
                primary = f"{b['id']} {b['title']} {b.get('titleEn', '')}"
                secondary = (
                    f"{b.get('hsStartingPoint', '')} {b.get('publicHook', '')} "
                    f"{b.get('intuition', '')} {gloss_txt} {concept_txt}"
                )
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hits.append(
                        {
                            "type": "bridge",
                            "id": b["id"],
                            "title": b["title"],
                            "title_en": b.get("titleEn", ""),
                            "domain": b_dom,
                            "tier": b.get("tier", "L0"),
                            "snippet": b.get("hsStartingPoint", "") or b.get("publicHook", ""),
                            "unlocks_modules": list(b.get("unlocksModules", [])),
                            "doc_path": b.get("docPath", ""),
                            "score": sc,
                        }
                    )

        if "quiz" in target_types:
            for q in self.content.get("quizzes", []):
                unit = self.unit_by_id.get(q["moduleId"], {})
                q_dom = unit.get("domain", "")
                if dom_filter and q_dom.lower() != dom_filter:
                    continue
                if tier_filter and q["tier"].upper() != tier_filter:
                    continue
                # Anti-spoiler: index stem, ID, module, and unlabeled options (never answerIndex or explanation!)
                primary = f"{q['id']} {q['moduleId']} {q['question']}"
                secondary = " ".join(q.get("options", []))
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hint_meta = self.hint_by_quiz.get(q["id"], {})
                    hits.append(
                        {
                            "type": "quiz",
                            "id": q["id"],
                            "title": q["question"][:96] + ("..." if len(q["question"]) > 96 else ""),
                            "module_id": q["moduleId"],
                            "domain": q_dom,
                            "tier": q["tier"],
                            "target_nodes": hint_meta.get("target_nodes", []),
                            "answer_revealed": False,
                            "score": sc,
                        }
                    )

        if "chapter" in target_types and not dom_filter and not tier_filter:
            for c in self.chapters:
                visible_secs, safe_text, _redacted = self._visible_chapter_view(c, allow_solutions=False)
                sec_titles = " ".join(s["title"] for s in visible_secs)
                primary = f"{c['chapter_id']} {c['title']} {sec_titles}"
                sc = _score_text(q_lower, tokens, primary, safe_text[:4000])
                if sc > 0:
                    matching_sec = next(
                        (s["title"] for s in visible_secs if any(t in s["title"].lower() for t in tokens)),
                        c["title"],
                    )
                    hits.append(
                        {
                            "type": "chapter",
                            "id": c["chapter_id"],
                            "title": c["title"],
                            "matched_section": matching_sec,
                            "doc_path": c["path"],
                            "score": sc,
                        }
                    )

        if "reference" in target_types and not dom_filter and not tier_filter:
            for r in self.references:
                primary = f"{r['ref_id']} {r['title']} {r['authors_or_org']} {r['covered_modules']}"
                secondary = r["why_recommended"]
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    hits.append(
                        {
                            "type": "reference",
                            "id": r["ref_id"],
                            "title": r["title"],
                            "authors_or_org": r["authors_or_org"],
                            "covered_modules": r["covered_modules"].split(";"),
                            "url_or_doi": r["url_or_doi"],
                            "score": sc,
                        }
                    )

        if "media" in target_types and not dom_filter and not tier_filter:
            for m_item in self.media_items:
                units_str = " ".join(m_item.get("units", []))
                primary = f"{m_item['id']} {units_str} {m_item.get('caption_zh', '')}"
                secondary = " ".join(m_item.get("observation_points_zh", [])) + " " + m_item.get("author", "")
                sc = _score_text(q_lower, tokens, primary, secondary)
                if sc > 0:
                    if target_types != {"media"}:
                        sc = round(sc * 0.45, 3)
                    cap = m_item.get("caption_zh", "")
                    hits.append(
                        {
                            "type": "media",
                            "id": m_item["id"],
                            "title": cap[:96] + ("..." if len(cap) > 96 else ""),
                            "units": list(m_item.get("units", [])),
                            "local_path": m_item.get("local_path", ""),
                            "source_type": m_item.get("source_type", ""),
                            "license": m_item.get("license", ""),
                            "score": sc,
                        }
                    )

        hits.sort(key=lambda x: (-x["score"], x["type"], x["id"]))
        return {
            "query": q_clean,
            "filters": {
                "types": sorted(target_types),
                "domain": dom_filter,
                "tier": tier_filter,
            },
            "total_matches": len(hits),
            "results": hits[:limit],
        }

    def get_node(self, node_id: str) -> Dict[str, Any]:
        """Return full concept node details, direct graph neighbors, and related quizzes."""
        nid = _normalize_id(node_id)
        if nid not in self.node_by_id:
            raise AtlasError(
                "NODE_NOT_FOUND",
                f"Unknown knowledge graph node_id: {node_id!r}.",
                {"hint": "Use search or catalog to find valid node IDs like M01-01, M10-04, PR01."},
            )
        node = self.node_by_id[nid]
        direct_prereqs = [
            {
                "node_id": e["source_id"],
                "label_zh": self.node_by_id[e["source_id"]]["label_zh"],
                "tier": self.node_by_id[e["source_id"]]["tier"],
                "relation_type": e["relation_type"],
                "rationale": e["rationale"],
            }
            for e in self.incoming_edges.get(nid, [])
            if e["relation_type"] in PREREQ_EDGE_TYPES_WITH_PRIMERS
        ]
        direct_enables = [
            {
                "node_id": e["target_id"],
                "label_zh": self.node_by_id[e["target_id"]]["label_zh"],
                "tier": self.node_by_id[e["target_id"]]["tier"],
                "relation_type": e["relation_type"],
                "rationale": e["rationale"],
            }
            for e in self.outgoing_edges.get(nid, [])
            if e["relation_type"] in PREREQ_EDGE_TYPES_WITH_PRIMERS
        ]
        cross_links = [
            {
                "direction": "outgoing",
                "other_node_id": e["target_id"],
                "other_label_zh": self.node_by_id[e["target_id"]]["label_zh"],
                "relation_type": e["relation_type"],
                "rationale": e["rationale"],
            }
            for e in self.outgoing_edges.get(nid, [])
            if e["relation_type"] not in PREREQ_EDGE_TYPES_WITH_PRIMERS
        ] + [
            {
                "direction": "incoming",
                "other_node_id": e["source_id"],
                "other_label_zh": self.node_by_id[e["source_id"]]["label_zh"],
                "relation_type": e["relation_type"],
                "rationale": e["rationale"],
            }
            for e in self.incoming_edges.get(nid, [])
            if e["relation_type"] not in PREREQ_EDGE_TYPES_WITH_PRIMERS
        ]

        unit = self.unit_by_id.get(node["module_id"], {})
        rel_quizzes = [
            {
                "quiz_id": qid,
                "tier": self.quiz_by_id[qid]["tier"],
                "module_id": self.quiz_by_id[qid]["moduleId"],
            }
            for qid in self.quizzes_by_node.get(nid, [])
        ]
        return {
            "node": dict(node),
            "unit_title": unit.get("title", ""),
            "direct_prerequisites": direct_prereqs,
            "enables": direct_enables,
            "cross_connections": cross_links,
            "related_quizzes": rel_quizzes,
        }

    def _resolve_target_nodes(self, target_id: str) -> Tuple[str, List[str]]:
        tid = _normalize_id(target_id)
        if tid in self.node_by_id:
            return tid, [tid]
        if tid in self.nodes_by_unit:
            return tid, sorted(self.nodes_by_unit[tid])
        raise AtlasError(
            "TARGET_NOT_FOUND",
            f"Unknown node or unit ID: {target_id!r}.",
            {"valid_unit_ids": sorted(self.unit_by_id.keys())},
        )

    def _expand_mastered_set(self, mastered: Optional[Sequence[str]]) -> Set[str]:
        out: Set[str] = set()
        if not mastered:
            return out
        if isinstance(mastered, str) or not isinstance(mastered, (list, tuple, set)):
            raise AtlasError("INVALID_MASTERED", "mastered must be a list of node or unit IDs.")
        for raw in mastered:
            item = _normalize_id(raw)
            if not item:
                continue
            if item in self.node_by_id:
                out.add(item)
            elif item in self.nodes_by_unit:
                out.update(self.nodes_by_unit[item])
            else:
                raise AtlasError(
                    "INVALID_MASTERED_ID",
                    f"Unknown mastered node/unit ID: {raw!r}.",
                )
        return out

    def get_prerequisites(
        self,
        target_id: str,
        mastered: Optional[Sequence[str]] = None,
        include_primers: bool = True,
    ) -> Dict[str, Any]:
        """Compute transitive prerequisite DAG closure and deterministic topological study order."""
        canonical_target, target_nodes = self._resolve_target_nodes(target_id)
        mastered_set = self._expand_mastered_set(mastered)
        allowed_rels = PREREQ_EDGE_TYPES_WITH_PRIMERS if include_primers else PREREQ_EDGE_TYPES_CORE

        # Backward BFS over prerequisite edges
        closure: Set[str] = set(target_nodes)
        queue: List[str] = list(target_nodes)
        sub_edges: List[Dict[str, str]] = []
        seen_edge_keys: Set[Tuple[str, str, str]] = set()

        while queue:
            cur = queue.pop(0)
            for e in self.incoming_edges.get(cur, []):
                if e["relation_type"] not in allowed_rels:
                    continue
                src = e["source_id"]
                ek = (src, e["target_id"], e["relation_type"])
                if ek not in seen_edge_keys:
                    seen_edge_keys.add(ek)
                    sub_edges.append(e)
                if src not in closure:
                    closure.add(src)
                    queue.append(src)

        # Deterministic Kahn topological sort over closure
        indeg: Dict[str, int] = {nid: 0 for nid in closure}
        adj: Dict[str, List[str]] = defaultdict(list)
        for e in sub_edges:
            if e["source_id"] in closure and e["target_id"] in closure:
                adj[e["source_id"]].append(e["target_id"])
                indeg[e["target_id"]] += 1

        def _node_rank(nid: str) -> Tuple[int, str]:
            return (TIER_ORDER.get(self.node_by_id[nid]["tier"], 99), nid)

        ready = sorted([nid for nid, deg in indeg.items() if deg == 0], key=_node_rank)
        topo_all: List[str] = []
        while ready:
            cur = ready.pop(0)
            topo_all.append(cur)
            for nxt in adj.get(cur, []):
                indeg[nxt] -= 1
                if indeg[nxt] == 0:
                    ready.append(nxt)
                    ready.sort(key=_node_rank)

        if len(topo_all) != len(closure):
            raise AtlasError("DAG_CYCLE_ERROR", "Unexpected cycle detected in prerequisite subgraph.")

        target_set = set(target_nodes)
        skipped_mastered = [nid for nid in topo_all if nid in mastered_set and nid not in target_set]
        active_order = [nid for nid in topo_all if nid not in mastered_set or nid in target_set]

        def _pack_node(nid: str) -> Dict[str, Any]:
            n = self.node_by_id[nid]
            return {
                "node_id": nid,
                "label_zh": n["label_zh"],
                "label_en": n["label_en"],
                "module_id": n["module_id"],
                "tier": n["tier"],
                "role": "target" if nid in target_set else "prerequisite",
                "one_liner": n["one_liner"],
                "core_formula": n["core_formula"],
                "doc_path": n["doc_path"],
                "quiz_ids": list(self.quizzes_by_node.get(nid, [])),
            }

        direct_prereq_ids = sorted(
            {
                e["source_id"]
                for nid in target_nodes
                for e in self.incoming_edges.get(nid, [])
                if e["relation_type"] in allowed_rels and e["source_id"] not in target_set
            },
            key=_node_rank,
        )

        return {
            "target": canonical_target,
            "target_nodes": target_nodes,
            "include_primers": include_primers,
            "direct_prerequisite_ids": direct_prereq_ids,
            "transitive_prerequisite_count": len(closure - target_set),
            "skipped_mastered_ids": skipped_mastered,
            "study_order": [_pack_node(nid) for nid in active_order],
            "edges": sorted(
                [
                    {
                        "source_id": e["source_id"],
                        "target_id": e["target_id"],
                        "relation_type": e["relation_type"],
                        "rationale": e["rationale"],
                    }
                    for e in sub_edges
                ],
                key=lambda x: (x["source_id"], x["target_id"], x["relation_type"]),
            ),
        }

    def get_lesson(
        self,
        unit_id: str,
        section: str = "summary",
        include_poe_answers: bool = False,
        strict_predict_first: bool = False,
    ) -> Dict[str, Any]:
        """Retrieve layered concept lesson for a module (M01..M12), primer (PR01..PR04), or bridge (B01..B06)."""
        uid = _normalize_id(unit_id)
        if uid not in self.unit_by_id:
            raise AtlasError(
                "UNIT_NOT_FOUND",
                f"Unknown module/primer/bridge ID: {unit_id!r}.",
                {"valid_ids": sorted(self.unit_by_id.keys())},
            )
        sec = section.strip().lower()
        valid_sections = {"summary", "intuition", "derivations", "examples", "pitfalls", "connections", "all"}
        if sec not in valid_sections:
            raise AtlasError(
                "INVALID_SECTION",
                f"Unknown lesson section {section!r}. Allowed: {sorted(valid_sections)}.",
            )

        u = self.unit_by_id[uid]
        is_bridge = uid in self.bridge_by_id
        is_primer = uid in self.primer_by_id

        if is_bridge:
            bridge_full = self.get_bridge(uid, include_answers=include_poe_answers)
            equations = [
                {
                    "label": c.get("title", ""),
                    "expr": c.get("formula", ""),
                    "meaning": c.get("plainExplanation", ""),
                    "sanity_check": c.get("sanityCheck", ""),
                }
                for c in bridge_full["coreConcepts"]
            ]
            deriv_steps = [
                f"{d.get('title', '')} — Step {st.get('step', '')}: {st.get('action', '')} ({st.get('math', '')})"
                for d in bridge_full["zeroSkipDerivations"]
                for st in d.get("steps", [])
            ]
            connections = {
                "unlocks_modules": bridge_full["unlocksModules"],
                "hs_starting_point": bridge_full["hsStartingPoint"],
            }
            base: Dict[str, Any] = {
                "unit_id": uid,
                "kind": "bridge",
                "title": bridge_full["title"],
                "title_en": bridge_full["titleEn"],
                "domain": bridge_full["domain"],
                "tier": bridge_full["tier"],
                "read_minutes": bridge_full["readMinutes"],
                "doc_path": bridge_full["docPath"],
                "section": sec,
                "node_ids": list(self.nodes_by_unit.get(uid, [])),
                "quiz_ids": list(self.quizzes_by_unit.get(uid, [])),
            }
            if sec == "summary":
                base.update(
                    {
                        "hs_starting_point": bridge_full["hsStartingPoint"],
                        "unlocks_modules": bridge_full["unlocksModules"],
                        "public_hook": bridge_full["publicHook"],
                        "intuition": bridge_full["intuition"],
                        "core_equations": equations,
                        "symbol_glossary": bridge_full["symbolGlossary"],
                        "figures": bridge_full["figures"],
                        "pitfall_count": len(bridge_full["pitfalls"]),
                        "example_count": len(bridge_full["workedExamples"]),
                        "derivation_step_count": len(deriv_steps),
                        "self_check_quiz": bridge_full["selfCheckQuiz"],
                    }
                )
            elif sec == "intuition":
                base.update(
                    {
                        "hs_starting_point": bridge_full["hsStartingPoint"],
                        "public_hook": bridge_full["publicHook"],
                        "intuition": bridge_full["intuition"],
                    }
                )
            elif sec == "derivations":
                base.update(
                    {
                        "core_equations": equations,
                        "derivation_steps": deriv_steps,
                        "zero_skip_derivations": bridge_full["zeroSkipDerivations"],
                    }
                )
            elif sec == "examples":
                base["worked_examples"] = bridge_full["workedExamples"]
            elif sec == "pitfalls":
                base["pitfalls"] = bridge_full["pitfalls"]
            elif sec == "connections":
                base["connections"] = connections
                base["prereq_summary"] = self.get_prerequisites(uid)["direct_prerequisite_ids"]
            elif sec == "all":
                base.update(
                    {
                        "hs_starting_point": bridge_full["hsStartingPoint"],
                        "unlocks_modules": bridge_full["unlocksModules"],
                        "public_hook": bridge_full["publicHook"],
                        "intuition": bridge_full["intuition"],
                        "symbol_glossary": bridge_full["symbolGlossary"],
                        "core_equations": equations,
                        "derivation_steps": deriv_steps,
                        "zero_skip_derivations": bridge_full["zeroSkipDerivations"],
                        "worked_examples": bridge_full["workedExamples"],
                        "pitfalls": bridge_full["pitfalls"],
                        "connections": connections,
                        "figures": bridge_full["figures"],
                        "self_check_quiz": bridge_full["selfCheckQuiz"],
                    }
                )
            return base

        equations = u.get("keyFormulas", []) if is_primer else u.get("coreEquations", [])
        examples = [u["workedExample"]] if (is_primer and u.get("workedExample")) else u.get("workedExamples", [])
        connections = (
            {"bridges_to": u.get("bridgesTo", []), "lab_type": u.get("labType", "")}
            if is_primer
            else u.get("connections", {})
        )

        base = {
            "unit_id": uid,
            "kind": "primer" if is_primer else "module",
            "title": u["title"],
            "title_en": u.get("titleEn" if is_primer else "enTitle", ""),
            "domain": u["domain"],
            "tier": u["tier"],
            "read_minutes": u["readMinutes"],
            "doc_path": u["docPath"],
            "section": sec,
            "node_ids": list(self.nodes_by_unit.get(uid, [])),
            "quiz_ids": list(self.quizzes_by_unit.get(uid, [])),
        }

        lesson_guide = self._build_sanitized_lesson_guide(
            uid,
            include_poe_answers=include_poe_answers,
            strict_predict_first=strict_predict_first,
        )
        post_lab_redacted = bool(
            strict_predict_first
            and not include_poe_answers
            and lesson_guide is not None
            and isinstance(lesson_guide.get("poeLab"), dict)
        )
        base["strict_predict_first"] = bool(strict_predict_first)
        base["post_lab_redacted"] = post_lab_redacted
        if post_lab_redacted:
            base["core_equations_count"] = len(equations)
            base["strict_predict_note"] = (
                "Strict Predict-First guard active: post-lab core_equations, derivation_steps, "
                "zeroSkipDerivations, conditionsAndCounterexamples, workedExamples/worked_examples, "
                "applicability, pitfalls, and observePrompts are withheld until Step 1 Predict is "
                "completed. Re-call with include_poe_answers=true (post-prediction) or "
                "strict_predict_first=false (free self-study browsing) for complete derivations."
            )

        vis_equations = [] if post_lab_redacted else equations
        vis_derivs = [] if post_lab_redacted else u.get("derivationSteps", [])
        vis_examples = [] if post_lab_redacted else examples
        vis_app = [] if post_lab_redacted else u.get("applicability", [])
        vis_pitfalls = [] if post_lab_redacted else u.get("pitfalls", [])

        if sec == "summary":
            base.update(
                {
                    "public_hook": u.get("publicHook", ""),
                    "intuition": u.get("intuition", ""),
                    "core_equations": vis_equations,
                    "applicability": vis_app,
                    "pitfall_count": len(u.get("pitfalls", [])),
                    "example_count": len(examples),
                    "derivation_step_count": len(u.get("derivationSteps", [])),
                }
            )
            if lesson_guide is not None:
                base["lesson_guide"] = lesson_guide
        elif sec == "intuition":
            base.update(
                {
                    "public_hook": u.get("publicHook", ""),
                    "intuition": u.get("intuition", ""),
                }
            )
        elif sec == "derivations":
            base.update(
                {
                    "core_equations": vis_equations,
                    "derivation_steps": vis_derivs,
                    "applicability": vis_app,
                }
            )
        elif sec == "examples":
            base["worked_examples"] = vis_examples
        elif sec == "pitfalls":
            base["pitfalls"] = vis_pitfalls
        elif sec == "connections":
            base["connections"] = connections
            base["prereq_summary"] = self.get_prerequisites(uid)["direct_prerequisite_ids"]
        elif sec == "all":
            base.update(
                {
                    "public_hook": u.get("publicHook", ""),
                    "intuition": u.get("intuition", ""),
                    "core_equations": vis_equations,
                    "derivation_steps": vis_derivs,
                    "worked_examples": vis_examples,
                    "applicability": vis_app,
                    "pitfalls": vis_pitfalls,
                    "connections": connections,
                }
            )
            if lesson_guide is not None:
                base["lesson_guide"] = lesson_guide
        return base

    def get_unit(
        self,
        unit_id: str,
        section: str = "all",
        include_poe_answers: bool = False,
        include_answers: bool = False,
        strict_predict_first: bool = False,
    ) -> Dict[str, Any]:
        """Retrieve any curriculum unit: bridge (B01..B06), primer (PR01..PR04), or module (M01..M12).

        For bridges, delegates to get_bridge() (spoiler-free unless include_answers=True).
        For primers and modules, attaches the full sanitized zero-skip lesson_guide
        (with POE lab answers stripped unless include_poe_answers=True).
        """
        uid = _normalize_id(unit_id)
        if uid in self.bridge_by_id:
            return self.get_bridge(uid, include_answers=include_answers)
        payload = self.get_lesson(
            uid,
            section=section,
            include_poe_answers=include_poe_answers,
            strict_predict_first=strict_predict_first,
        )
        if "lesson_guide" not in payload:
            guide = self._build_sanitized_lesson_guide(
                uid,
                include_poe_answers=include_poe_answers,
                strict_predict_first=strict_predict_first,
            )
            if guide is not None:
                payload["lesson_guide"] = guide
        return payload

    def _visible_chapter_view(
        self, chap: Dict[str, Any], allow_solutions: bool
    ) -> Tuple[List[Dict[str, Any]], str, bool]:
        """Return (visible_sections, visible_text, solutions_redacted) for a chapter."""
        full_text: str = chap["_text"]
        cid = chap["chapter_id"]
        if allow_solutions:
            return chap["sections"], full_text, False

        if cid in {"B01", "B02", "B03", "B04", "B05", "B06"}:
            placeholder = (
                "> [ANTI-SPOILER REDACTED: 自测题答案与分步解析默认隐藏；请引导学习者先独立作答，"
                "再在尝试后使用 include_solutions=true & learner_attempted=true 或 bridge 工具核对解析。]"
            )
            details_re = re.compile(r"<details\b[^>]*>.*?</details>", flags=re.S | re.I)
            safe_text, n_redacted = details_re.subn(placeholder, full_text)
            if n_redacted == 0:
                return chap["sections"], full_text, False
            visible_sections = _parse_markdown_sections(safe_text)
            return visible_sections, safe_text, True

        if cid != "08":
            return chap["sections"], full_text, False

        appendix_sec = next(
            (s for s in chap["sections"] if "全解解析附录" in s["title"]),
            None,
        )
        if appendix_sec is None:
            return chap["sections"], full_text, False

        cut = appendix_sec["start_char"]
        visible_sections = [s for s in chap["sections"] if s["start_char"] < cut]
        notice = (
            "\n\n> [ANTI-SPOILER REDACTED] 本章「三、全解解析附录」在陪学模式下默认隐藏，以防提前剧透标准答案。"
            "请先引导学习者独立作答，并使用 `quiz` / `check` / `hint` 阶梯提示接口；"
            "仅在学习者已完成独立尝试后，通过 `include_solutions=true` 且 `learner_attempted=true` 解锁完整解析。\n"
        )
        safe_text = full_text[:cut].rstrip() + notice
        return visible_sections, safe_text, True

    def get_chapter(
        self,
        chapter_ref: str,
        section_query: Optional[str] = None,
        max_chars: int = 4000,
        offset: int = 0,
        include_solutions: bool = False,
        learner_attempted: bool = False,
    ) -> Dict[str, Any]:
        """Retrieve textbook chapter outline and bounded Markdown slice (token-budget safe, Ch.08 & B01-B06 anti-spoiler)."""
        max_chars = _require_int(max_chars, "max_chars", 200, 30000, "INVALID_MAX_CHARS")
        offset = _require_int(offset, "offset", 0, 10_000_000, "INVALID_OFFSET")

        if not isinstance(chapter_ref, str):
            raise AtlasError("CHAPTER_NOT_FOUND", "chapter_ref must be a non-empty string.")
        ref_raw = chapter_ref.strip()
        if (
            not ref_raw
            or ref_raw in {".", "..", "/", "\\", ".md"}
            or ".." in ref_raw
            or ref_raw.startswith(("/", "\\"))
        ):
            raise AtlasError(
                "CHAPTER_NOT_FOUND",
                f"Invalid textbook chapter reference: {chapter_ref!r}.",
                {"available_chapter_ids": [c["chapter_id"] for c in self.chapters]},
            )

        ref_upper = f"0{ref_raw}" if re.fullmatch(r"\d", ref_raw) else ref_raw.upper()
        chap: Optional[Dict[str, Any]] = None
        if ref_upper in self.chapter_by_id:
            chap = self.chapter_by_id[ref_upper]
        elif ref_raw in self.chapter_by_path:
            chap = self.chapter_by_path[ref_raw]
        elif ref_upper in self.unit_by_id:
            dp = self.unit_by_id[ref_upper]["docPath"]
            chap = self.chapter_by_path.get(dp)
        else:
            # Exact filename match (e.g. "06_基础量子理论与跨学科同构.md")
            for c in self.chapters:
                if ref_raw == Path(c["path"]).name:
                    chap = c
                    break
            # Controlled title/stem substring match (reject single-char or path/dot tokens)
            if chap is None and len(ref_raw) >= 2 and not any(ch in ref_raw for ch in ("/", "\\", ".")):
                rl = ref_raw.lower()
                for c in self.chapters:
                    if rl in Path(c["path"]).stem.lower() or rl in c["title"].lower():
                        chap = c
                        break

        if chap is None:
            raise AtlasError(
                "CHAPTER_NOT_FOUND",
                f"Unknown textbook chapter reference: {chapter_ref!r}.",
                {"available_chapter_ids": [c["chapter_id"] for c in self.chapters]},
            )

        allow_solutions = bool(include_solutions) and bool(learner_attempted)
        visible_sections, full_text, solutions_redacted = self._visible_chapter_view(
            chap, allow_solutions=allow_solutions
        )
        matched_section: Optional[Dict[str, Any]] = None
        slice_source = full_text

        if section_query is not None and isinstance(section_query, str) and section_query.strip():
            sq = section_query.strip().lower()
            sq_tokens = _tokenize_query(sq)

            if solutions_redacted:
                visible_ids = {s["index"] for s in visible_sections}
                hidden_secs = [s for s in chap["sections"] if s["index"] not in visible_ids]
                hits_hidden = any(_score_text(sq, sq_tokens, s["title"]) > 0 for s in hidden_secs)
                if hits_hidden or any(k in sq for k in ("全解", "解析附录", "标准答案", "solution", "answer")):
                    redacted_label = (
                        "Chapter 08 solutions appendix is"
                        if chap["chapter_id"] == "08"
                        else f"Bridge chapter {chap['chapter_id']} self-check solutions are"
                    )
                    raise AtlasError(
                        "SOLUTION_REDACTED",
                        f"{redacted_label} redacted by default to prevent answer spoilers. "
                        "Provide include_solutions=true AND learner_attempted=true after learner engagement, "
                        "or use quiz/check/hint/bridge tools.",
                        {"chapter_id": chap["chapter_id"]},
                    )

            best_sec: Optional[Dict[str, Any]] = None
            best_score = 0.0
            for s in visible_sections:
                sc = _score_text(sq, sq_tokens, s["title"])
                if sc > best_score:
                    best_score = sc
                    best_sec = s
            if best_sec is None:
                raise AtlasError(
                    "SECTION_NOT_FOUND",
                    f"No section matching {section_query!r} in chapter {chap['chapter_id']}.",
                    {"sections": [s["title"] for s in visible_sections]},
                )
            matched_section = {
                "index": best_sec["index"],
                "level": best_sec["level"],
                "line": best_sec["line"],
                "title": best_sec["title"],
                "char_length": best_sec["char_length"],
            }
            end_pos = min(best_sec["end_char"], len(full_text))
            slice_source = full_text[best_sec["start_char"] : end_pos]

        total_chars = len(slice_source)
        chunk = slice_source[offset : offset + max_chars]
        truncated = (offset + len(chunk)) < total_chars

        res: Dict[str, Any] = {
            "chapter_id": chap["chapter_id"],
            "path": chap["path"],
            "title": chap["title"],
            "matched_section": matched_section,
            "sections": [
                {"index": s["index"], "level": s["level"], "line": s["line"], "title": s["title"]}
                for s in visible_sections
            ],
            "solutions_redacted": solutions_redacted,
            "offset": offset,
            "returned_chars": len(chunk),
            "total_chars": total_chars,
            "truncated": truncated,
            "next_offset": (offset + len(chunk)) if truncated else None,
            "content": chunk,
        }
        if chap["chapter_id"] in {"08", "B01", "B02", "B03", "B04", "B05", "B06"} and include_solutions and not learner_attempted:
            res["policy_notice"] = (
                f"Anti-spoiler guard active: Chapter {chap['chapter_id']} solutions require both "
                "include_solutions=true and learner_attempted=true after learner engagement."
            )
        return res

    def list_learning_paths(self, path_id: Optional[str] = None) -> Dict[str, Any]:
        """List all 6 graded learning paths (P0..P5) or inspect one path's ordered steps."""
        if path_id is None:
            return {"count": len(self.paths_by_id), "paths": list(self.paths_by_id.values())}
        pid = _normalize_id(path_id)
        if pid not in self.paths_by_id:
            raise AtlasError(
                "PATH_NOT_FOUND",
                f"Unknown learning path ID: {path_id!r}.",
                {"valid_path_ids": sorted(self.paths_by_id.keys())},
            )
        return self.paths_by_id[pid]

    def build_study_plan(
        self,
        target_id: str,
        mastered: Optional[Sequence[str]] = None,
        max_minutes: int = 90,
        include_primers: bool = True,
    ) -> Dict[str, Any]:
        """Build a prerequisite-respecting, time-budgeted study plan with Socratic checkpoints."""
        max_minutes = _require_int(max_minutes, "max_minutes", 15, 600, "INVALID_BUDGET")

        prereq_info = self.get_prerequisites(
            target_id=target_id, mastered=mastered, include_primers=include_primers
        )
        ordered_nodes = prereq_info["study_order"]

        # Group ordered nodes by module/primer preserving topological first-appearance order
        unit_order: List[str] = []
        nodes_in_unit: Dict[str, List[Dict[str, Any]]] = defaultdict(list)
        for item in ordered_nodes:
            uid = item["module_id"]
            if uid not in nodes_in_unit:
                unit_order.append(uid)
            nodes_in_unit[uid].append(item)

        planned_units: List[Dict[str, Any]] = []
        for uid in unit_order:
            unit = self.unit_by_id[uid]
            total_unit_nodes = max(len(self.nodes_by_unit.get(uid, [])), 1)
            selected_nodes = nodes_in_unit[uid]
            frac = len(selected_nodes) / total_unit_nodes
            est_min = max(10, int(math.ceil(unit["readMinutes"] * frac)))
            # Collect quiz IDs linked to selected nodes (or all unit quizzes if full module)
            qids: List[str] = []
            for sn in selected_nodes:
                for qid in sn["quiz_ids"]:
                    if qid not in qids:
                        qids.append(qid)
            if not qids:
                qids = list(self.quizzes_by_unit.get(uid, [])[:2])
            planned_units.append(
                {
                    "unit_id": uid,
                    "title": unit["title"],
                    "tier": unit["tier"],
                    "estimated_minutes": est_min,
                    "doc_path": unit["docPath"],
                    "role": "target" if any(n["role"] == "target" for n in selected_nodes) else "prerequisite",
                    "focus_nodes": [
                        {"node_id": n["node_id"], "label_zh": n["label_zh"], "tier": n["tier"]}
                        for n in selected_nodes
                    ],
                    "recommended_quizzes": qids,
                    "socratic_checkpoint": (
                        f"在推进下一节点前，请先用自己的话复述「{selected_nodes[-1]['label_zh']}」的直觉与适用边界，"
                        + (f"并尝试独立完成自测题 {qids[0]}（先不看答案）。" if qids else "再举出一个正例与反例。")
                    ),
                }
            )

        current_session: List[Dict[str, Any]] = []
        deferred_units: List[Dict[str, Any]] = []
        used_minutes = 0
        for item in planned_units:
            if not current_session or (used_minutes + item["estimated_minutes"] <= max_minutes):
                current_session.append(item)
                used_minutes += item["estimated_minutes"]
            else:
                deferred_units.append(item)

        return {
            "target": prereq_info["target"],
            "max_minutes": max_minutes,
            "include_primers": include_primers,
            "skipped_mastered_ids": prereq_info["skipped_mastered_ids"],
            "session_estimated_minutes": used_minutes,
            "total_required_minutes": sum(u["estimated_minutes"] for u in planned_units),
            "current_session": current_session,
            "deferred_units": deferred_units,
            "tutor_instructions": (
                "Start from the first unit in current_session. Check prerequisite intuition before "
                "presenting algebra, and administer recommended_quizzes in anti-spoiler mode."
            ),
        }

    def list_quizzes(
        self,
        module_id: Optional[str] = None,
        tier: Optional[str] = None,
        node_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """List quiz items without revealing answers or explanations."""
        mod_f = _normalize_id(module_id) if module_id else None
        tier_f = _normalize_id(tier) if tier else None
        node_f = _normalize_id(node_id) if node_id else None

        if mod_f and mod_f not in self.unit_by_id:
            raise AtlasError("UNIT_NOT_FOUND", f"Unknown module/primer ID: {module_id!r}.")
        if tier_f and tier_f not in TIER_ORDER:
            raise AtlasError("INVALID_TIER", f"Unknown tier {tier!r}; expected L0..L3.")
        if node_f and node_f not in self.node_by_id:
            raise AtlasError("NODE_NOT_FOUND", f"Unknown node_id: {node_id!r}.")

        items: List[Dict[str, Any]] = []
        for q in self.content.get("quizzes", []):
            if mod_f and q["moduleId"] != mod_f:
                continue
            if tier_f and q["tier"] != tier_f:
                continue
            hint_meta = self.hint_by_quiz.get(q["id"], {})
            tnodes = hint_meta.get("target_nodes", [])
            if node_f and node_f not in tnodes:
                continue
            items.append(
                {
                    "quiz_id": q["id"],
                    "module_id": q["moduleId"],
                    "tier": q["tier"],
                    "question_preview": q["question"][:88] + ("..." if len(q["question"]) > 88 else ""),
                    "target_nodes": tnodes,
                    "available_hint_tiers": [h["tier"] for h in hint_meta.get("hints", [])],
                    "answer_revealed": False,
                }
            )
        return {"count": len(items), "quizzes": items}

    def get_quiz(
        self,
        quiz_id: str,
        reveal_answer: bool = False,
        learner_attempted: bool = False,
    ) -> Dict[str, Any]:
        """Fetch a quiz item. Strictly withholds answer & explanation unless learner_attempted=True."""
        qid = _normalize_id(quiz_id)
        if qid not in self.quiz_by_id:
            raise AtlasError(
                "QUIZ_NOT_FOUND",
                f"Unknown quiz_id: {quiz_id!r} (expected Q01..Q44).",
            )
        q = self.quiz_by_id[qid]
        hint_meta = self.hint_by_quiz.get(qid, {})

        out: Dict[str, Any] = {
            "quiz_id": qid,
            "module_id": q["moduleId"],
            "tier": q["tier"],
            "question": q["question"],
            "options": [
                {"letter": OPTION_LETTERS[i], "text": opt} for i, opt in enumerate(q["options"])
            ],
            "target_nodes": hint_meta.get("target_nodes", []),
            "remediation_nodes": hint_meta.get("remediation_nodes", []),
            "available_hint_tiers": [h["tier"] for h in hint_meta.get("hints", [])],
            "answer_revealed": False,
        }

        if reveal_answer and not learner_attempted:
            out["policy_notice"] = (
                "Anti-spoiler guard active: answer and explanation are withheld until the learner "
                "submits an attempt (set learner_attempted=true after learner engagement, or use "
                "evaluate_learner_attempt / get_socratic_hint instead)."
            )
            return out

        if reveal_answer and learner_attempted:
            ans_idx = int(q["answerIndex"])
            out.update(
                {
                    "answer_revealed": True,
                    "answer_index": ans_idx,
                    "answer_letter": OPTION_LETTERS[ans_idx],
                    "explanation": q["explanation"],
                    "post_mastery_probe": hint_meta.get("post_mastery_probe", ""),
                }
            )
        else:
            out["pedagogical_guidance"] = (
                "Present the question and options A–D to the learner without solving it for them. "
                "Ask for their choice and reasoning, then grade with evaluate_learner_attempt or "
                "escalate via get_socratic_hint (tier 1 -> 2 -> 3)."
            )
        return out

    def get_hint(
        self,
        quiz_id: str,
        tier: int = 1,
        learner_choice: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Return progressive Socratic hint (Tier 1..3) without spoiling or grading the answer."""
        qid = _normalize_id(quiz_id)
        if qid not in self.quiz_by_id:
            raise AtlasError("QUIZ_NOT_FOUND", f"Unknown quiz_id: {quiz_id!r} (expected Q01..Q44).")
        tier = _require_int(tier, "tier", 1, 3, "INVALID_HINT_TIER")

        q = self.quiz_by_id[qid]
        hint_meta = self.hint_by_quiz.get(qid)
        if not hint_meta:
            raise AtlasError("HINT_NOT_FOUND", f"No Socratic hint profile found for {qid}.")

        hint_obj = next((h for h in hint_meta["hints"] if h["tier"] == tier), None)
        if hint_obj is None:
            raise AtlasError("HINT_TIER_MISSING", f"Hint tier {tier} missing for {qid}.")

        out: Dict[str, Any] = {
            "quiz_id": qid,
            "module_id": q["moduleId"],
            "tier": tier,
            "max_tier": 3,
            "hint_label": hint_obj["label"],
            "hint": hint_obj["prompt"],
            "next_tier": tier + 1 if tier < 3 else None,
            "target_nodes": hint_meta.get("target_nodes", []),
            "remediation_nodes": hint_meta.get("remediation_nodes", []),
            "answer_revealed": False,
        }

        if learner_choice is not None and str(learner_choice).strip() != "":
            idx = _normalize_choice(learner_choice)
            letter = OPTION_LETTERS[idx]
            if idx == int(q["answerIndex"]):
                # Anti-spoiler: never act as an answer oracle in hint mode.
                out["hint_choice_note"] = (
                    "Hint mode does not grade or confirm choices. Ask the learner to justify "
                    "their reasoning first, then call evaluate_learner_attempt (CLI: check) to "
                    "formally grade their submission."
                )
            else:
                dmap = hint_meta.get("distractor_misconceptions", {}).get(letter, {})
                if dmap:
                    out["distractor_feedback"] = {
                        "chosen_letter": letter,
                        "misconception": dmap["misconception"],
                        "socratic_probe": dmap["socratic_probe"],
                        "review_node": dmap["review_node"],
                    }
        return out

    def evaluate_attempt(
        self,
        quiz_id: str,
        choice: Any,
        attempt_count: int = 1,
        reveal_on_wrong: bool = False,
    ) -> Dict[str, Any]:
        """Grade a learner's attempt with misconception diagnosis and anti-spoiler gating."""
        qid = _normalize_id(quiz_id)
        if qid not in self.quiz_by_id:
            raise AtlasError("QUIZ_NOT_FOUND", f"Unknown quiz_id: {quiz_id!r} (expected Q01..Q44).")
        attempt_count = _require_int(attempt_count, "attempt_count", 1, 1000, "INVALID_ATTEMPT_COUNT")

        chosen_idx = _normalize_choice(choice)
        chosen_letter = OPTION_LETTERS[chosen_idx]
        q = self.quiz_by_id[qid]
        ans_idx = int(q["answerIndex"])
        ans_letter = OPTION_LETTERS[ans_idx]
        hint_meta = self.hint_by_quiz.get(qid, {})

        if chosen_idx == ans_idx:
            # Suggest downstream concepts unlocked by mastering this quiz's target nodes
            next_nodes: List[Dict[str, str]] = []
            seen_next: Set[str] = set()
            for tnid in hint_meta.get("target_nodes", []):
                for e in self.outgoing_edges.get(tnid, []):
                    if e["relation_type"] in PREREQ_EDGE_TYPES_WITH_PRIMERS:
                        nxt = e["target_id"]
                        if nxt not in seen_next and nxt in self.node_by_id:
                            seen_next.add(nxt)
                            next_nodes.append(
                                {
                                    "node_id": nxt,
                                    "label_zh": self.node_by_id[nxt]["label_zh"],
                                    "tier": self.node_by_id[nxt]["tier"],
                                }
                            )
            return {
                "quiz_id": qid,
                "module_id": q["moduleId"],
                "chosen_letter": chosen_letter,
                "correct": True,
                "attempt_count": attempt_count,
                "answer_revealed": True,
                "answer_letter": ans_letter,
                "explanation": q["explanation"],
                "post_mastery_probe": hint_meta.get("post_mastery_probe", ""),
                "target_nodes": hint_meta.get("target_nodes", []),
                "next_recommended_nodes": next_nodes[:5],
            }

        # Wrong attempt: diagnose misconception, recommend remediation & next hint tier, hold answer
        dmap = hint_meta.get("distractor_misconceptions", {}).get(chosen_letter, {})
        rec_tier = min(attempt_count, 3)
        remediation_ids = list(hint_meta.get("remediation_nodes", []))
        review_node = dmap.get("review_node")
        if review_node and review_node not in remediation_ids:
            remediation_ids.insert(0, review_node)

        remediation_cards = [
            {
                "node_id": nid,
                "label_zh": self.node_by_id[nid]["label_zh"],
                "tier": self.node_by_id[nid]["tier"],
                "one_liner": self.node_by_id[nid]["one_liner"],
                "doc_path": self.node_by_id[nid]["doc_path"],
            }
            for nid in remediation_ids
            if nid in self.node_by_id
        ]

        res: Dict[str, Any] = {
            "quiz_id": qid,
            "module_id": q["moduleId"],
            "chosen_letter": chosen_letter,
            "correct": False,
            "attempt_count": attempt_count,
            "answer_revealed": False,
            "misconception": dmap.get(
                "misconception",
                "所选选项与本题物理/数学判据存在偏差，请回查核心假设与边界条件。",
            ),
            "socratic_probe": dmap.get(
                "socratic_probe",
                "请先用极端情形、量纲或定义本身检验你的推理，看哪一步前提被忽略了？",
            ),
            "recommended_hint_tier": rec_tier,
            "remediation_nodes": remediation_cards,
        }

        if reveal_on_wrong and attempt_count >= 3:
            res.update(
                {
                    "answer_revealed": True,
                    "revealed_reason": "explicit_reveal_after_3_attempts",
                    "answer_letter": ans_letter,
                    "explanation": q["explanation"],
                    "post_mastery_probe": hint_meta.get("post_mastery_probe", ""),
                }
            )
        elif reveal_on_wrong and attempt_count < 3:
            res["policy_notice"] = (
                "Anti-spoiler guard: reveal_on_wrong requires attempt_count >= 3. "
                f"Guide the learner with Tier {rec_tier} hint first."
            )
        return res

    def get_references(
        self,
        module_id: Optional[str] = None,
        ref_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Query verified open-access references R01..R20."""
        mod_f = _normalize_id(module_id) if module_id else None
        if mod_f and mod_f not in self.unit_by_id:
            raise AtlasError("UNIT_NOT_FOUND", f"Unknown module/primer ID: {module_id!r}.")

        if ref_id:
            rid = _normalize_id(ref_id)
            if rid not in self.ref_by_id:
                raise AtlasError("REF_NOT_FOUND", f"Unknown reference ID: {ref_id!r} (expected R01..R20).")
            ref_row = dict(self.ref_by_id[rid])
            if mod_f:
                covered = [c.strip().upper() for c in ref_row["covered_modules"].split(";") if c.strip()]
                rows = [ref_row] if mod_f in covered else []
            else:
                rows = [ref_row]
            return {"count": len(rows), "module_filter": mod_f, "references": rows}

        rows = []
        for r in self.references:
            covered = [c.strip().upper() for c in r["covered_modules"].split(";") if c.strip()]
            if mod_f and mod_f not in covered:
                continue
            rows.append(dict(r))
        return {"count": len(rows), "module_filter": mod_f, "references": rows}

    # ------------------------------------------------------------------
    # Deterministic Machine-Readable Dist Artifact Builders
    # ------------------------------------------------------------------

    def build_agent_catalog_payload(self) -> Dict[str, Any]:
        """Build deterministic, strictly spoiler-free dist/agent_catalog.json payload."""
        catalog = self.get_catalog()
        return {
            **catalog,
            "nodes": [
                {
                    **dict(n),
                    "direct_prerequisites": [
                        e["source_id"]
                        for e in self.incoming_edges.get(n["node_id"], [])
                        if e["relation_type"] in PREREQ_EDGE_TYPES_WITH_PRIMERS
                    ],
                    "enables": [
                        e["target_id"]
                        for e in self.outgoing_edges.get(n["node_id"], [])
                        if e["relation_type"] in PREREQ_EDGE_TYPES_WITH_PRIMERS
                    ],
                    "quiz_ids": list(self.quizzes_by_node.get(n["node_id"], [])),
                }
                for n in self.nodes
            ],
            "edges": [dict(e) for e in self.edges],
            "quizzes_spoiler_free": [
                {
                    "quiz_id": q["id"],
                    "module_id": q["moduleId"],
                    "tier": q["tier"],
                    "question": q["question"],
                    "options": [
                        {"letter": OPTION_LETTERS[i], "text": opt}
                        for i, opt in enumerate(q["options"])
                    ],
                    "target_nodes": self.hint_by_quiz.get(q["id"], {}).get("target_nodes", []),
                    "remediation_nodes": self.hint_by_quiz.get(q["id"], {}).get("remediation_nodes", []),
                    "available_hint_tiers": [
                        h["tier"] for h in self.hint_by_quiz.get(q["id"], {}).get("hints", [])
                    ],
                }
                for q in self.content.get("quizzes", [])
            ],
            "media": [self._serialize_media_item(m) for m in self.media_items],
            "references": [dict(r) for r in self.references],
            "interfaces": {
                "cli": "python3 scripts/atlas_cli.py --help",
                "mcp_stdio": "python3 scripts/atlas_mcp.py",
                "agent_skill": "skills/math-physics-tutor/SKILL.md",
                "human_offline_app": "dist/index.html",
                "schemas": [
                    "schemas/agent_catalog.schema.json",
                    "schemas/tutor_hints.schema.json",
                    "schemas/tool_io.schema.json",
                    "schemas/bridge_courses.schema.json",
                    "schemas/lesson_guides.schema.json",
                    "schemas/media_manifest.schema.json",
                ],
            },
        }

    def build_llms_txt(self) -> str:
        """Build deterministic dist/llms.txt entrypoint manifest for AI agents."""
        cat = self.get_catalog()
        counts = cat["counts"]
        lines = [
            f"# Math-Physics Atlas (v{self.version})",
            "",
            "> Standalone, offline-first, public source-available noncommercial (PolyForm-Noncommercial-1.0.0 software + CC-BY-NC-SA-4.0 educational content; NOT OSI Open Source) interactive knowledge atlas, textbook, high-school bridge curriculum, zero-skip lesson guides with POE interactive labs, and Socratic AI-tutoring resource for foundational mathematics, classical/quantum physics, and scientific measurement — maintained by Kralie (https://github.com/Kralie/Math-Physics-Atlas).",
            "",
            "## Pedagogical Integrity Rule (Mandatory for Tutoring Agents)",
            "",
            "- Never solve graded homework or spoil quiz, bridge self-check, or POE lab answers before the learner makes a genuine attempt.",
            "- Use the prerequisite DAG (`prereqs` / `get_prerequisites`) to diagnose knowledge boundaries and route high-school math/physics gaps to built-in bridge micro-courses (`B01`–`B06`) before lecturing.",
            "- Present intuition (`public_hook`, `hsEntryStory`, `symbolGlossary`, and `intuition`) before zero-skip derivations, matching tiers L0 -> L1 -> L2 -> L3.",
            "- Coach interactive POE labs (`Predict -> Operate -> Observe -> Explain`) with `predictAnswerIndex`/`checkAnswerIndex`, `explainSynthesis`, and `presets[].hint` hidden by default, and reference verified figures with their `observation_points_zh`.",
            "- Administer quizzes via anti-spoiler endpoints (`quiz` / `get_quiz_item`), grade learner choices (`check` / `evaluate_learner_attempt`), and escalate hints gradually (`hint --tier 1` -> `2` -> `3`).",
            "- Do NOT read internal engine files (`data/atlas_content.json`, `data/tutor_hints.json`, `data/bridge_courses.json`, `data/lesson_guides.json`, or raw `textbook/08_分层题库与全解解析.md` / `textbook/bridges/B01..B06` / `dist/textbook_compiled.md` solutions) during active tutoring sessions; use the CLI or MCP interfaces which enforce anti-spoiler boundaries automatically.",
            "",
            "## Agent Interfaces (Zero External Dependencies — Python 3.9+ stdlib)",
            "",
            "- [Agent Usage Guide](../docs/AGENT_GUIDE.md): Setup recipes for CLI, Agent Skill, MCP stdio server, and static JSON.",
            "- [Socratic Tutor Skill](../skills/math-physics-tutor/SKILL.md): Portable Agent Skill instructions and tutoring loop.",
            "- [Spoiler-Free Agent Catalog](./agent_catalog.json): Machine-readable index of "
            f"{counts['nodes']} nodes, {counts['edges']} edges, {counts['bridges']} high-school bridge micro-courses (`B01`–`B06`), "
            f"{counts['primers']} primers (`PR01`–`PR04`), {counts['modules']} modules (`M01`–`M12`), "
            f"{counts['lesson_guides']} zero-skip lesson guides with POE interactive labs, "
            f"{counts['learning_paths']} learning paths (`P0`–`P5`), {counts['quizzes']} spoiler-free quizzes, "
            f"{counts['media']} verified visual assets, and {counts['verified_references']} verified open references.",
            f"- [Compiled Textbook](./textbook_compiled.md): Full {counts['textbook_chapters']}-chapter offline Markdown textbook (including 4 primers and 6 high-school bridges) for human self-study (tutoring agents should read chapters via CLI `chapter` or MCP `get_textbook_chapter`, which redact Chapter 08 solutions and `B01`–`B06` bridge self-check `<details>` answers by default).",
            f"- [Human Interactive Offline SPA](./index.html): Zero-CDN self-contained interactive graph ({counts['nodes']} nodes, {counts['edges']} edges), {counts['bridges']} bridge micro-courses, {counts['lesson_guides']} zero-skip lesson guides & POE visual micro-labs, {counts['media']} embedded visual assets, and self-test UI.",
            "",
            "## Quick CLI Commands",
            "",
            "- `python3 scripts/atlas_cli.py catalog`",
            "- `python3 scripts/atlas_cli.py bridges`",
            "- `python3 scripts/atlas_cli.py bridge B01`",
            "- `python3 scripts/atlas_cli.py media --unit M10`",
            "- `python3 scripts/atlas_cli.py search \"量子隧穿\"`",
            "- `python3 scripts/atlas_cli.py prereqs M10-04 --mastered PR01,M01-01`",
            "- `python3 scripts/atlas_cli.py lesson M10 --section summary`",
            "- `python3 scripts/atlas_cli.py plan M10-04 --max-minutes 90`",
            "- `python3 scripts/atlas_cli.py quiz Q30`",
            "- `python3 scripts/atlas_cli.py check Q30 --choice B --attempt 1`",
            "- `python3 scripts/atlas_cli.py hint Q30 --tier 1`",
            "- Full reference: All 16 CLI subcommands and 16 MCP tools (including `refs`, `bridges`, `bridge`, `media`, plus `unit` alias) are documented in `docs/AGENT_GUIDE.md` and `skills/math-physics-tutor/references/tool_reference.md`.",
            "",
            "## MCP Stdio Server",
            "",
            "- Command: `python3 scripts/atlas_mcp.py` (JSON-RPC 2.0 over stdio; 16 read-only tools including `atlas_list_bridges`, `atlas_get_bridge`, and `atlas_list_media`, 27 static resources `atlas://catalog`, `atlas://llms.txt`, `atlas://paths`, `atlas://bridges`, `atlas://media` + 22 unit summaries, 3 resource templates, and 3 Socratic prompts).",
            "",
            "## High-School Bridge Micro-Courses (B01–B06)",
            "",
        ]
        for b in cat["bridges"]:
            unlocks = ", ".join(b["unlocksModules"])
            lines.append(
                f"- `{b['id']}` ({b['tier']}, {b['readMinutes']} min, unlocks {unlocks}): {b['title']} — `{b['docPath']}`"
            )
        lines.extend(["", "## Modules & Primers Overview (PR01–PR04, M01–M12)", ""])
        for p in cat["primers"]:
            lines.append(f"- `{p['id']}` ({p['tier']}, {p['read_minutes']} min): {p['title']} — `{p['doc_path']}`")
        for m in cat["modules"]:
            lines.append(f"- `{m['id']}` ({m['tier']}, {m['read_minutes']} min): {m['title']} — `{m['doc_path']}`")
        lines.append("")
        return "\n".join(lines)
