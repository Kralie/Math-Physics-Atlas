#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Deterministic offline builder for Math-Physics Atlas (Python 3.9+ stdlib only).

Compiles src/ + data/ + textbook/ into:
  - dist/index.html             (100% standalone zero-network SPA with offline chapter reader)
  - dist/atlas_data_bundle.json (sorted-keys deterministic JSON export)
  - dist/textbook_compiled.md   (single-file Markdown compilation with TOC)
  - dist/agent_catalog.json     (spoiler-free deterministic Agent curriculum catalog)
  - dist/llms.txt               (compact Agent-native directory manifest)

Usage:
  python3 scripts/build.py          # Build all dist/ artifacts
  python3 scripts/build.py --check  # Verify dist/ is up-to-date without writing
"""

from __future__ import annotations

import argparse
import base64
import csv
import hashlib
import json
import posixpath
import re
import sys
import urllib.parse
from pathlib import Path
from typing import Any, Dict, List, Tuple

sys.dont_write_bytecode = True

FORBIDDEN_HTML_SNIPPETS = (
    "fonts.googleapis.com",
    "fonts.gstatic.com",
    "cdn.jsdelivr.net",
    "unpkg.com",
    "cdnjs.cloudflare.com",
    "light-dark(",
)

TEMPLATE_MARKERS = (
    "{{CSS}}",
    "{{ATLAS_DATA_JSON}}",
    "{{KERNELS_JS}}",
    "{{APP_JS}}",
    "{{APP_VERSION}}",
)

TEMPLATE_TOKEN_RE = re.compile(
    r"\{\{(CSS|ATLAS_DATA_JSON|KERNELS_JS|APP_JS|APP_VERSION)\}\}"
)

CHAPTER_MODULE_HINTS = {
    "00": "全局约定",
    "01": "M01",
    "02": "M02, M03",
    "03": "M04, M06",
    "04": "M05, M07",
    "05": "M08, M09",
    "06": "M10, M12",
    "07": "M11, PR01–PR04",
    "08": "Q01–Q44",
    "09": "R01–R20",
}


def read_text_lf(path: Path) -> str:
    """Read UTF-8 text and normalize line endings to LF for cross-platform determinism."""
    return path.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


def read_version(repo_root: Path) -> str:
    """Read canonical version from VERSION (single source of truth) and return v-prefixed tag."""
    version_file = repo_root / "VERSION"
    if not version_file.is_file():
        raise FileNotFoundError("Missing required VERSION file at repository root.")
    raw = read_text_lf(version_file).strip()
    if not raw:
        raise ValueError("VERSION file is empty.")
    return raw if raw.startswith("v") else f"v{raw}"


def load_csv_rows(path: Path) -> List[Dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as f:
        return [dict(row) for row in csv.DictReader(f)]


def extract_markdown_title(md_text: str, fallback: str) -> str:
    for line in md_text.splitlines():
        m = re.match(r"^#\s+(.+?)\s*$", line)
        if m:
            return m.group(1).strip()
    return fallback


def format_toc_label(ch: str, title: str) -> str:
    """Format TOC chapter label without duplicating an already-present chapter prefix."""
    cleaned = re.sub(rf"^{re.escape(ch)}(?:[\s｜|:：\-—]+)", "", title.strip()).strip()
    return f"{ch}｜{cleaned or title.strip()}"


def collect_textbook_entries(
    repo_root: Path,
    quiz_count: int | None = None,
    ref_count: int | None = None,
    manifest: Dict[str, Any] | None = None,
) -> List[Tuple[Dict[str, str], str]]:
    """Collect textbook chapters deterministically using template_manifest.json textbookLayout when present."""
    tb_layout = (manifest or {}).get("textbookLayout", {}) if isinstance(manifest, dict) else {}
    tb_root_rel = str(tb_layout.get("rootDir") or "textbook").strip() or "textbook"
    tb_dir = repo_root / tb_root_rel
    entries: List[Tuple[Dict[str, str], str]] = []

    if not tb_dir.is_dir():
        return entries

    main_files = sorted(
        (p for p in tb_dir.glob("*.md") if p.is_file()),
        key=lambda p: p.name,
    )
    primers_dir = tb_dir / "primers"
    primer_files = (
        sorted((p for p in primers_dir.glob("*.md") if p.is_file()), key=lambda p: p.name)
        if primers_dir.is_dir()
        else []
    )
    bridges_dir = tb_dir / "bridges"
    bridge_files = (
        sorted((p for p in bridges_dir.glob("*.md") if p.is_file()), key=lambda p: p.name)
        if bridges_dir.is_dir()
        else []
    )

    hints = dict(CHAPTER_MODULE_HINTS)
    if quiz_count and quiz_count > 0:
        hints["08"] = f"Q01–Q{quiz_count:02d}"
    if ref_count and ref_count > 0:
        hints["09"] = f"R01–R{ref_count:02d}"

    def build_entry(path: Path) -> Tuple[Dict[str, str], str]:
        rel = path.relative_to(repo_root).as_posix()
        text = read_text_lf(path).strip()
        title = extract_markdown_title(text, path.stem)
        stem_prefix = path.stem.split("_")[0]
        if path.parent.name == "primers":
            ch = stem_prefix.upper()
            mods = ch
        elif path.parent.name == "bridges":
            ch = stem_prefix.upper()
            mods = f"{ch} 桥接短课"
        else:
            ch = stem_prefix
            mods = hints.get(ch, "教材章节")
        meta = {"ch": ch, "title": title, "path": rel, "mods": mods}
        return meta, text

    ordered_paths: List[Path] = []
    ch00 = [p for p in main_files if p.name.startswith("00")]
    other_main = [p for p in main_files if not p.name.startswith("00")]
    ordered_paths.extend(ch00)
    ordered_paths.extend(primer_files)
    ordered_paths.extend(bridge_files)
    ordered_paths.extend(other_main)

    for p in ordered_paths:
        entries.append(build_entry(p))
    return entries


def make_chapter_anchor(ch: str, fallback_idx: int) -> str:
    """Create an explicit deterministic HTML anchor ID for a compiled chapter."""
    slug = re.sub(r"[^a-z0-9_-]+", "-", ch.strip().lower()).strip("-")
    return f"chapter-{slug or fallback_idx}"


def _rewrite_links_outside_inline_code(
    line: str,
    link_re: re.Pattern[str],
    replace_fn: Any,
) -> str:
    """Apply link rewriting only outside inline backtick code spans."""
    parts: List[str] = []
    i = 0
    n = len(line)
    plain_start = 0
    while i < n:
        if line[i] == "`":
            ticks = 1
            while i + ticks < n and line[i + ticks] == "`":
                ticks += 1
            delim = "`" * ticks
            end = line.find(delim, i + ticks)
            if end != -1:
                if plain_start < i:
                    parts.append(link_re.sub(replace_fn, line[plain_start:i]))
                parts.append(line[i : end + ticks])
                i = end + ticks
                plain_start = i
                continue
            i += ticks
        else:
            i += 1
    if plain_start < n:
        parts.append(link_re.sub(replace_fn, line[plain_start:]))
    return "".join(parts)


def rewrite_compiled_links(
    md_text: str,
    source_rel: str,
    path_to_anchor: Dict[str, str],
    repo_root: Path | None = None,
) -> str:
    """Rewrite relative Markdown links and image embeds for dist/textbook_compiled.md.

    - Preserves fenced code blocks and inline backtick code spans verbatim.
    - Links to any compiled textbook/primer/bridge chapter -> #chapter-...
    - Links and image embeds to repository-root files (assets/, examples/, README.md, etc.) -> ../<encoded_path>
    """
    source_dir = posixpath.dirname(source_rel)
    root_prefixes = (
        "assets/",
        "examples/",
        "data/",
        "docs/",
        "LICENSES/",
        "scripts/",
        "src/",
        "tests/",
    )
    root_files = {
        "README.md",
        "README.en.md",
        "SOURCES_AND_LICENSES.md",
        "LICENSE",
        "NOTICE",
        "CONTRIBUTING.md",
        "CHANGELOG.md",
        "CITATION.cff",
        "VERSION",
    }

    link_re = re.compile(r"(!?)\[([^\]]*)\]\(([^)\s]+)\)")

    def replace_match(m: re.Match[str]) -> str:
        prefix, label, raw_target = m.group(1), m.group(2), m.group(3)
        if not prefix and not label:
            return m.group(0)
        if re.match(r"^(?:https?:|mailto:|data:|#)", raw_target, re.I):
            return m.group(0)

        if "#" in raw_target:
            target_path, frag = raw_target.split("#", 1)
            encoded_frag = urllib.parse.quote(urllib.parse.unquote(frag), safe="-_.~")
            frag_suffix = "#" + encoded_frag if encoded_frag else ""
        else:
            target_path, frag_suffix = raw_target, ""

        if not target_path:
            return m.group(0)

        unquoted = urllib.parse.unquote(target_path)
        norm_raw = posixpath.normpath(unquoted)
        resolved_rel = posixpath.normpath(posixpath.join(source_dir, unquoted))

        # 1) Non-image link points to another compiled textbook/primer/bridge chapter -> intra-doc anchor
        if not prefix:
            if resolved_rel in path_to_anchor:
                return f"[{label}](#{path_to_anchor[resolved_rel]})"
            if norm_raw in path_to_anchor:
                return f"[{label}](#{path_to_anchor[norm_raw]})"

        # 2) Link or image embed points to a repository-root file/directory -> ../<url_encoded_repo_rel>
        candidate_rel: str | None = None
        if not resolved_rel.startswith(".."):
            if (
                resolved_rel in root_files
                or resolved_rel.startswith(root_prefixes)
                or (repo_root is not None and (repo_root / resolved_rel).exists())
            ):
                candidate_rel = resolved_rel
        if candidate_rel is None and not norm_raw.startswith(".."):
            if (
                norm_raw in root_files
                or norm_raw.startswith(root_prefixes)
                or (repo_root is not None and (repo_root / norm_raw).exists())
            ):
                candidate_rel = norm_raw

        if candidate_rel is not None:
            encoded_rel = urllib.parse.quote(candidate_rel, safe="/-_.~")
            return f"{prefix}[{label}](../{encoded_rel}{frag_suffix})"

        return m.group(0)

    out_lines: List[str] = []
    in_fence = False
    for line in md_text.splitlines():
        if re.match(r"^\s*```", line):
            in_fence = not in_fence
            out_lines.append(line)
            continue
        if in_fence:
            out_lines.append(line)
        else:
            out_lines.append(_rewrite_links_outside_inline_code(line, link_re, replace_match))
    return "\n".join(out_lines)


def compile_textbook_markdown(
    entries: List[Tuple[Dict[str, str], str]],
    app_version: str,
    repo_root: Path | None = None,
    manifest: Dict[str, Any] | None = None,
) -> str:
    """Compile textbook chapters into a single deterministic Markdown file."""
    m = manifest if isinstance(manifest, dict) else {}
    slug = str(m.get("domainSlug") or "math-physics-atlas")
    if slug == "math-physics-atlas":
        doc_title = f"数学物理知识图谱与交互教材 · 全书合辑 ({app_version})"
        tb_notice = "> 本文件由 `scripts/build.py` 从仓库 `textbook/`、`textbook/primers/` 与 `textbook/bridges/` 源文件确定性自动编译生成，支持离线阅读、检索与打印（原创教材内容采用 CC BY-NC-SA 4.0 非商业许可）。"
    else:
        brand = str(m.get("title") or slug)
        lic = str((m.get("licenses") or {}).get("content") or "CC-BY-NC-SA-4.0")
        tb_root = str((m.get("textbookLayout") or {}).get("rootDir") or "textbook")
        doc_title = f"{brand} · Compiled Textbook ({app_version})"
        tb_notice = f"> Deterministically compiled by `scripts/build.py` from `{tb_root}/` (content license: {lic})."
    lines: List[str] = [
        f"# {doc_title}",
        "",
        tb_notice,
        "",
        "## 目录（Table of Contents）",
        "",
    ]
    if not entries:
        lines.append("_注：当前仓库 `textbook/` 目录为空，尚未发现 Markdown 章节源文件。_")
        lines.append("")
        return "\n".join(lines)

    chapter_anchors: List[str] = []
    path_to_anchor: Dict[str, str] = {}
    used_anchors: set[str] = set()
    for idx, (meta, _text) in enumerate(entries, start=1):
        base_anchor = make_chapter_anchor(meta["ch"], idx)
        anchor = base_anchor
        suffix = 2
        while anchor in used_anchors:
            anchor = f"{base_anchor}-{suffix}"
            suffix += 1
        used_anchors.add(anchor)
        chapter_anchors.append(anchor)
        path_to_anchor[meta["path"]] = anchor

    for idx, ((meta, _text), anchor) in enumerate(zip(entries, chapter_anchors), start=1):
        toc_label = format_toc_label(meta["ch"], meta["title"])
        lines.append(f"{idx}. [{toc_label}](#{anchor})  (`{meta['path']}`)")
    lines.append("")

    for (meta, text), anchor in zip(entries, chapter_anchors):
        rewritten = rewrite_compiled_links(text, meta["path"], path_to_anchor, repo_root=repo_root)
        lines.append("---")
        lines.append("")
        lines.append(f'<a id="{anchor}"></a>')
        lines.append(f"<!-- source: {meta['path']} -->")
        lines.append("")
        lines.append(rewritten)
        lines.append("")

    return "\n".join(lines).rstrip() + "\n"


def build_artifacts(repo_root: Path) -> Dict[Path, bytes]:
    """Build all dist/ output payloads in memory and return {path: utf8_bytes}."""
    app_version = read_version(repo_root)
    src_dir = repo_root / "src"
    manifest_path = repo_root / "template_manifest.json"
    template_manifest_doc: Dict[str, Any] = {}
    if manifest_path.is_file():
        with manifest_path.open("r", encoding="utf-8") as f:
            template_manifest_doc = json.load(f)
    data_files_cfg = template_manifest_doc.get("dataFiles", {}) if isinstance(template_manifest_doc, dict) else {}
    def _df(key: str, default_rel: str) -> Path:
        return repo_root / str(data_files_cfg.get(key) or default_rel)

    content_path = _df("content", "data/atlas_content.json")
    bridges_path = _df("bridges", "data/bridge_courses.json")
    lesson_guides_path = _df("lessonGuides", "data/lesson_guides.json")
    media_path = _df("mediaManifest", "data/media_manifest.json")
    hints_path = _df("hints", "data/tutor_hints.json")
    arch_path = _df("curriculumArchitecture", "data/curriculum_architecture.json")
    nodes_path = _df("nodes", "data/knowledge_graph_nodes.csv")
    edges_path = _df("edges", "data/knowledge_graph_edges.csv")
    paths_path = _df("paths", "data/learning_paths.csv")
    refs_path = _df("references", "data/verified_references.csv")

    required_files = [
        repo_root / "VERSION",
        src_dir / "templates/index.html.tmpl",
        src_dir / "styles/atlas.css",
        src_dir / "js/kernels.js",
        src_dir / "js/app.js",
        content_path,
        bridges_path,
        lesson_guides_path,
        media_path,
        hints_path,
        nodes_path,
        edges_path,
        paths_path,
        refs_path,
    ]
    missing = [str(p.relative_to(repo_root)) for p in required_files if not p.is_file()]
    if missing:
        raise FileNotFoundError(
            "Missing required build input file(s): " + ", ".join(missing)
        )

    tmpl = read_text_lf(src_dir / "templates/index.html.tmpl")
    css = read_text_lf(src_dir / "styles/atlas.css").rstrip()
    kernels_js = read_text_lf(src_dir / "js/kernels.js").rstrip()
    app_js = read_text_lf(src_dir / "js/app.js").rstrip()

    # Safety assertions against premature HTML tag breakout inside inlined CSS/JS
    if re.search(r"</style\b", css, re.IGNORECASE):
        raise ValueError("Forbidden '</style>' closing tag found inside src/styles/atlas.css")
    if re.search(r"</script\b", kernels_js, re.IGNORECASE):
        raise ValueError("Forbidden '</script>' closing tag found inside src/js/kernels.js")
    if re.search(r"</script\b", app_js, re.IGNORECASE):
        raise ValueError("Forbidden '</script>' closing tag found inside src/js/app.js")

    with content_path.open("r", encoding="utf-8") as f:
        content: Dict[str, Any] = json.load(f)
    with bridges_path.open("r", encoding="utf-8") as f:
        bridge_doc: Dict[str, Any] = json.load(f)
    with lesson_guides_path.open("r", encoding="utf-8") as f:
        lesson_guides_doc: Dict[str, Any] = json.load(f)
    with media_path.open("r", encoding="utf-8") as f:
        media_doc: Dict[str, Any] = json.load(f)
    with hints_path.open("r", encoding="utf-8") as f:
        tutor_hints_doc: Dict[str, Any] = json.load(f)

    if arch_path.is_file():
        with arch_path.open("r", encoding="utf-8") as f:
            curriculum_arch_doc: Dict[str, Any] = json.load(f)
    else:
        curriculum_arch_doc = {"schemaVersion": "3.0.0", "pillars": [], "unitRegistry": {}, "jitBridgeRules": [], "curiositySparks": [], "routeTemplates": [], "transitiveShortcuts": {"count": 0, "totalUniqueDirectedPairs": 0, "edges": []}}

    tutor_hints_by_quiz: Dict[str, Any] = {
        it["quiz_id"]: it for it in tutor_hints_doc.get("items", []) if isinstance(it, dict) and "quiz_id" in it
    }

    # Deterministically base64-encode every local asset into mediaDataUris (for offline index.html only)
    raw_media_uris: Dict[str, str] = {}
    for item in media_doc.get("items", []):
        asset_id = str(item["id"])
        local_rel = str(item["local_path"]).replace("\\", "/")
        mime = str(item["mime"])
        asset_path = repo_root / local_rel
        if not asset_path.is_file():
            raise FileNotFoundError(
                f"Missing media asset referenced in data/media_manifest.json: {local_rel}"
            )
        b64 = base64.b64encode(asset_path.read_bytes()).decode("ascii")
        data_uri = f"data:{mime};base64,{b64}"
        raw_media_uris[asset_id] = data_uri
    media_data_uris: Dict[str, str] = {k: raw_media_uris[k] for k in sorted(raw_media_uris.keys())}

    references = load_csv_rows(refs_path)
    quizzes_list = content.get("quizzes", []) if isinstance(content, dict) else []
    textbook_entries = collect_textbook_entries(
        repo_root,
        quiz_count=len(quizzes_list) if isinstance(quizzes_list, list) else None,
        ref_count=len(references),
        manifest=template_manifest_doc,
    )
    textbook_meta_list = [meta for meta, _ in textbook_entries]
    textbook_chapters = {
        meta["path"]: {
            "ch": meta["ch"],
            "title": meta["title"],
            "mods": meta["mods"],
            "markdown": text,
        }
        for meta, text in textbook_entries
    }

    bundle_payload: Dict[str, Any] = {
        "bridges": bridge_doc["bridges"],
        "buildVersion": app_version,
        "content": content,
        "curriculumArchitecture": curriculum_arch_doc,
        "edges": load_csv_rows(edges_path),
        "lessonGuides": lesson_guides_doc["units"],
        "media": media_doc["items"],
        "nodes": load_csv_rows(nodes_path),
        "paths": load_csv_rows(paths_path),
        "references": references,
        "templateManifest": template_manifest_doc,
        "textbookChapters": textbook_chapters,
        "textbookFiles": textbook_meta_list,
        "tutorHints": tutor_hints_by_quiz,
    }
    html_payload: Dict[str, Any] = {
        **bundle_payload,
        "mediaDataUris": media_data_uris,
    }

    # Compact deterministic JSON for inline <script>, escaping breakout sequences & JS line separators
    inline_json = (
        json.dumps(html_payload, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        .replace("</", "<\\/")
        .replace("<!--", "<\\!--")
        .replace("\u2028", "\\u2028")
        .replace("\u2029", "\\u2029")
    )

    for marker in TEMPLATE_MARKERS:
        if marker not in tmpl:
            raise ValueError(f"Template is missing required placeholder: {marker}")

    replacements = {
        "CSS": css,
        "ATLAS_DATA_JSON": inline_json,
        "KERNELS_JS": kernels_js,
        "APP_JS": app_js,
        "APP_VERSION": app_version,
    }
    html = TEMPLATE_TOKEN_RE.sub(lambda m: replacements[m.group(1)], tmpl)
    if not html.endswith("\n"):
        html += "\n"

    # Guard against leftover markers or offline/compatibility regressions
    for marker in TEMPLATE_MARKERS:
        if marker in html:
            raise RuntimeError(f"Unreplaced template marker remained in output: {marker}")
    for forbidden in FORBIDDEN_HTML_SNIPPETS:
        if forbidden in html:
            raise RuntimeError(f"Forbidden offline/compatibility token found in output: {forbidden}")

    bundle_json = json.dumps(bundle_payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    compiled_md = compile_textbook_markdown(
        textbook_entries,
        app_version=app_version,
        repo_root=repo_root,
        manifest=template_manifest_doc,
    )

    # Deterministic Agent-native artifacts (spoiler-free catalog + llms.txt)
    scripts_dir = Path(__file__).resolve().parent
    if str(scripts_dir) not in sys.path:
        sys.path.insert(0, str(scripts_dir))
    from atlas_core import AtlasEngine  # local zero-dependency engine

    engine = AtlasEngine(repo_root=repo_root)
    agent_catalog_payload = engine.build_agent_catalog_payload()
    agent_catalog_json = json.dumps(agent_catalog_payload, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
    llms_txt = engine.build_llms_txt()

    dist_dir = repo_root / "dist"
    return {
        dist_dir / "index.html": html.encode("utf-8"),
        dist_dir / "atlas_data_bundle.json": bundle_json.encode("utf-8"),
        dist_dir / "textbook_compiled.md": compiled_md.encode("utf-8"),
        dist_dir / "agent_catalog.json": agent_catalog_json.encode("utf-8"),
        dist_dir / "llms.txt": llms_txt.encode("utf-8"),
    }


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Build deterministic offline Math-Physics Atlas artifacts into dist/."
    )
    parser.add_argument(
        "--check",
        action="store_true",
        help="Verify dist/ artifacts are up-to-date without modifying any files (exits 1 if stale).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=Path(__file__).resolve().parent.parent,
        help="Repository root directory (default: parent of scripts/).",
    )
    return parser.parse_args(argv)


def main(argv: List[str] | None = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    repo_root = args.repo_root.resolve()

    try:
        outputs = build_artifacts(repo_root)
    except Exception as exc:
        print(f"[ERROR] Build failed: {exc}", file=sys.stderr)
        return 1

    if args.check:
        mismatches: List[str] = []
        for out_path, expected in outputs.items():
            rel = out_path.relative_to(repo_root).as_posix()
            if not out_path.is_file():
                mismatches.append(f"MISSING: {rel}")
                continue
            actual = out_path.read_bytes()
            if actual != expected:
                mismatches.append(
                    f"STALE: {rel} (disk={sha256_hex(actual)[:12]} != expected={sha256_hex(expected)[:12]})"
                )
            else:
                print(f"[OK] {rel} ({len(actual):,} bytes, sha256={sha256_hex(actual)[:12]})")
        if mismatches:
            print("[FAIL] dist/ is out of date:", file=sys.stderr)
            for m in mismatches:
                print(f"  - {m}", file=sys.stderr)
            print("Run `python3 scripts/build.py` to regenerate dist/.", file=sys.stderr)
            return 1
        print("[PASS] All dist/ artifacts are deterministically up-to-date.")
        return 0

    (repo_root / "dist").mkdir(parents=True, exist_ok=True)
    for out_path, data in outputs.items():
        out_path.write_bytes(data)
        rel = out_path.relative_to(repo_root).as_posix()
        print(f"[BUILT] {rel} ({len(data):,} bytes, sha256={sha256_hex(data)[:12]})")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
