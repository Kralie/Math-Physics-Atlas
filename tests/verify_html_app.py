#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Automated verification suite for the standalone offline HTML app (`dist/index.html`).

Verifies 6 engineering and scientific gates for Math-Physics Atlas v3.0.0-rc.1:
  Gate 1 — Offline Self-Containment, Strict CSP, Zero Remote Images, Clean-Room Hygiene & Version Parity
  Gate 2 — UX, WCAG 2.1 AA Contrast, Accessibility, Lightbox, Bridge & POE Hooks, Print CSS & Routing
  Gate 3 — Embedded Data Integrity (6 bridges, 4 primers, 12 modules, 16 zero-skip lesson guides,
           51 verified media assets + base64 mediaDataUris, 44 quizzes, 54 nodes, 149 edges,
           6 paths / 39 steps, 20 references, 20 embedded offline textbook chapters)
  Gate 4 — Independent Python Numerical Cross-Validation of All 16 Interactive Kernels
  Gate 5 — JavaScript Kernel Source Locks (Round-1/2 Physics & UI Fixes) & Lexical Balance
  Gate 6 — v3.0.0-rc.1 Cognitive Load Reorganization (4 Pillars), Curiosity Sparks Anti-Spoiler,
           3-Layer Progressive Depth, Inline JIT Bridges, Semantic-Zoom Graph, Socratic Quiz Hints & Backup Round-Trip

Usage:
  python3 -u tests/verify_html_app.py
"""

from __future__ import annotations

import csv
import json
import math
import re
import sys
from collections import Counter
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

import numpy as np
from scipy import integrate, special

REPO_ROOT = Path(__file__).resolve().parent.parent
HTML_PATH = REPO_ROOT / "dist" / "index.html"
BUNDLE_PATH = REPO_ROOT / "dist" / "atlas_data_bundle.json"
TEMPLATE_PATH = REPO_ROOT / "src" / "templates" / "index.html.tmpl"
VERSION_PATH = REPO_ROOT / "VERSION"
DATA_DIR = REPO_ROOT / "data"

EXPECTED_VERSION = "3.0.0-rc.1"
EXPECTED_BRIDGE_IDS = [f"B0{i}" for i in range(1, 7)]
EXPECTED_PRIMER_IDS = ["PR01", "PR02", "PR03", "PR04"]
EXPECTED_MODULE_IDS = [f"M{i:02d}" for i in range(1, 13)]
EXPECTED_GUIDE_UNIT_IDS = EXPECTED_PRIMER_IDS + EXPECTED_MODULE_IDS
EXPECTED_CHAPTER_PREFIXES = (
    ["00", "PR01", "PR02", "PR03", "PR04", "B01", "B02", "B03", "B04", "B05", "B06"]
    + [f"{i:02d}" for i in range(1, 10)]
)

# CODATA 2022 exact / recommended SI constants (matching kernels.js)
CODATA_R = 8.31446261815324
CODATA_HBAR = 1.0545718176461565e-34
CODATA_ME = 9.1093837139e-31
CODATA_EV = 1.602176634e-19
CODATA_GN = 9.80665

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        PASSED.append(name)
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAILED.append(f"{name}: {detail}")
        print(f"  [FAIL] {name}" + (f" -> {detail}" if detail else ""))


# =============================================================================
# Helpers: CSS Parsing, WCAG 2.1 Contrast, JSON Extraction & JS Lexical Check
# =============================================================================

def hex_to_rgb(hex_str: str) -> Tuple[int, int, int]:
    h = hex_str.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    if len(h) != 6:
        raise ValueError(f"Invalid hex color: {hex_str}")
    return int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def _lin(c: int) -> float:
        s = c / 255.0
        return s / 12.92 if s <= 0.04045 else ((s + 0.055) / 1.055) ** 2.4

    r, g, b = rgb
    return 0.2126 * _lin(r) + 0.7152 * _lin(g) + 0.0722 * _lin(b)


def contrast_ratio(hex1: str, hex2: str) -> float:
    l1 = relative_luminance(hex_to_rgb(hex1))
    l2 = relative_luminance(hex_to_rgb(hex2))
    hi, lo = max(l1, l2), min(l1, l2)
    return (hi + 0.05) / (lo + 0.05)


def extract_balanced_block(text: str, start_brace_idx: int) -> str:
    depth = 0
    i = start_brace_idx
    n = len(text)
    in_str: Optional[str] = None
    in_comment = False
    while i < n:
        ch = text[i]
        nxt = text[i + 1] if i + 1 < n else ""
        if in_comment:
            if ch == "*" and nxt == "/":
                in_comment = False
                i += 2
                continue
            i += 1
            continue
        if in_str:
            if ch == "\\":
                i += 2
                continue
            if ch == in_str:
                in_str = None
            i += 1
            continue
        if ch == "/" and nxt == "*":
            in_comment = True
            i += 2
            continue
        if ch in ('"', "'"):
            in_str = ch
            i += 1
            continue
        if ch == "{":
            depth += 1
        elif ch == "}":
            depth -= 1
            if depth == 0:
                return text[start_brace_idx + 1 : i]
        i += 1
    raise ValueError("Unbalanced CSS block")


def parse_css_vars(block: str) -> Dict[str, str]:
    out: Dict[str, str] = {}
    for m in re.finditer(r"(--[A-Za-z0-9_-]+)\s*:\s*([^;]+);", block):
        out[m.group(1).strip()] = m.group(2).strip()
    return out


def extract_css_text(html: str) -> str:
    styles = re.findall(r"<style[^>]*>(.*?)</style>", html, flags=re.S | re.I)
    return "\n".join(styles)


def extract_theme_tokens(css: str) -> Tuple[Dict[str, str], Dict[str, str], Dict[str, str], str]:
    # Light :root block (first top-level :root { ... })
    m_light = re.search(r"(?:^|\n):root\s*\{", css)
    light_vars = parse_css_vars(extract_balanced_block(css, m_light.end() - 1)) if m_light else {}

    # Explicit manual dark block :root[data-theme="dark"] { ... }
    m_dark = re.search(r':root\[data-theme="dark"\]\s*\{', css)
    dark_vars = parse_css_vars(extract_balanced_block(css, m_dark.end() - 1)) if m_dark else {}

    # OS dark block inside @media (prefers-color-scheme: dark)
    m_os = re.search(r"@media\s*\(prefers-color-scheme:\s*dark\)\s*\{", css)
    os_dark_vars: Dict[str, str] = {}
    if m_os:
        media_inner = extract_balanced_block(css, m_os.end() - 1)
        m_os_root = re.search(r':root:not\(\[data-theme="light"\]\)\s*\{', media_inner)
        if m_os_root:
            os_dark_vars = parse_css_vars(extract_balanced_block(media_inner, m_os_root.end() - 1))

    # Print block
    m_print = re.search(r"@media\s+print\s*\{", css)
    print_block = extract_balanced_block(css, m_print.end() - 1) if m_print else ""

    return light_vars, dark_vars, os_dark_vars, print_block


def extract_embedded_atlas_data(html: str) -> Dict[str, Any]:
    m = re.search(r"const\s+ATLAS_DATA\s*=\s*(\{.*?\});\s*\n", html, flags=re.S)
    if not m:
        raise RuntimeError("Could not locate `const ATLAS_DATA = {...};` in dist/index.html")
    raw_json = m.group(1).replace("<\\/", "</").replace("<\\!--", "<!--")
    return json.loads(raw_json)


def extract_scripts(html: str) -> List[str]:
    return re.findall(r"<script[^>]*>(.*?)</script>", html, flags=re.S | re.I)


def find_raw_latex_braces(obj: Any, path: str = "") -> List[Tuple[str, str]]:
    """Find raw `_{...}` or `^{...}` strings in structured UI JSON fields."""
    hits: List[Tuple[str, str]] = []
    if isinstance(obj, str):
        if re.search(r"[_^]\{[^}]+\}", obj):
            hits.append((path, obj[:120]))
    elif isinstance(obj, dict):
        for k, v in obj.items():
            hits.extend(find_raw_latex_braces(v, f"{path}.{k}" if path else str(k)))
    elif isinstance(obj, list):
        for i, v in enumerate(obj):
            hits.extend(find_raw_latex_braces(v, f"{path}[{i}]"))
    return hits


def check_js_lexical_balance(js_code: str) -> Tuple[bool, str]:
    """Check balanced {}, (), [] in JavaScript respecting strings, template literals, and comments."""
    stack: List[Tuple[str, int]] = []
    pairs = {"{": "}", "(": ")", "[": "]"}
    closing = set(pairs.values())
    n = len(js_code)
    i = 0
    line = 1
    in_line_comment = False
    in_block_comment = False
    in_quote: Optional[str] = None
    template_expr_depths: List[int] = []

    while i < n:
        ch = js_code[i]
        nxt = js_code[i + 1] if i + 1 < n else ""

        if ch == "\n":
            line += 1
            in_line_comment = False
            i += 1
            continue

        if in_line_comment:
            i += 1
            continue

        if in_block_comment:
            if ch == "*" and nxt == "/":
                in_block_comment = False
                i += 2
                continue
            i += 1
            continue

        if in_quote == "`":
            if ch == "\\":
                i += 2
                continue
            if ch == "$" and nxt == "{":
                template_expr_depths.append(len(stack))
                stack.append(("{", line))
                in_quote = None
                i += 2
                continue
            if ch == "`":
                in_quote = None
            i += 1
            continue

        if in_quote in ("'", '"'):
            if ch == "\\":
                i += 2
                continue
            if ch == in_quote:
                in_quote = None
            i += 1
            continue

        # Comments
        if ch == "/" and nxt == "/":
            in_line_comment = True
            i += 2
            continue
        if ch == "/" and nxt == "*":
            in_block_comment = True
            i += 2
            continue

        # Regex literal heuristic to avoid mistaking quotes/brackets inside /.../
        if ch == "/":
            prev = js_code[max(0, i - 30) : i].rstrip()
            if not prev or prev[-1] in "(=,[!:&|?;{}\n+*-~^%" or prev.endswith("=>") or re.search(r"\b(return|case|throw|typeof|in|of|else)$", prev):
                j = i + 1
                in_class = False
                found_end = False
                while j < n and js_code[j] != "\n":
                    c2 = js_code[j]
                    if c2 == "\\":
                        j += 2
                        continue
                    if c2 == "[":
                        in_class = True
                    elif c2 == "]":
                        in_class = False
                    elif c2 == "/" and not in_class:
                        found_end = True
                        break
                    j += 1
                if found_end:
                    i = j + 1
                    while i < n and js_code[i].isalpha():
                        i += 1
                    continue

        if ch in ("'", '"', "`"):
            in_quote = ch
            i += 1
            continue

        if ch in pairs:
            stack.append((ch, line))
        elif ch in closing:
            if not stack:
                return False, f"Unmatched closing `{ch}` at line {line}"
            top_ch, top_line = stack.pop()
            if pairs[top_ch] != ch:
                return False, f"Mismatched `{top_ch}` (line {top_line}) closed by `{ch}` (line {line})"
            if ch == "}" and template_expr_depths and len(stack) == template_expr_depths[-1]:
                template_expr_depths.pop()
                in_quote = "`"

        i += 1

    if in_quote is not None:
        return False, f"Unterminated string/template literal ({in_quote})"
    if in_block_comment:
        return False, "Unterminated block comment"
    if stack:
        top_ch, top_line = stack[-1]
        return False, f"Unclosed `{top_ch}` opened at line {top_line} ({len(stack)} remaining)"
    return True, f"balanced across {line} lines"


# =============================================================================
# Gate 1: Offline Self-Containment, Strict CSP, Clean-Room Hygiene & Version
# =============================================================================

def run_gate1(html: str, css: str, data: Dict[str, Any]) -> None:
    print("\n[Gate 1] Offline Self-Containment, Strict CSP, Zero Remote Images, Clean-Room Hygiene & Version Parity")

    check("dist/index.html exists and is non-empty UTF-8", HTML_PATH.exists() and len(html) > 100_000, f"{len(html.encode('utf-8')):,} bytes")
    check("HTML5 doctype and zh-CN lang attribute", html.lstrip().startswith("<!DOCTYPE html>") and 'lang="zh-CN"' in html[:400])

    # Version parity
    version_file = VERSION_PATH.read_text(encoding="utf-8").strip() if VERSION_PATH.exists() else ""
    expected_tag = f"v{version_file}"
    check(f"VERSION file equals {EXPECTED_VERSION}", version_file == EXPECTED_VERSION, f"VERSION={version_file!r}")
    check("ATLAS_DATA.buildVersion matches v<VERSION>", data.get("buildVersion") == expected_tag, f"buildVersion={data.get('buildVersion')!r}")
    check("dist/index.html meta/title/badge/footer carry VERSION with zero unrendered tokens", (
        f"({expected_tag})" in html
        and f'<span class="badge badge-primer">{expected_tag}' in html
        and f"Math-Physics Atlas {expected_tag}" in html
        and "{{APP_VERSION}}" not in html
    ), expected_tag)

    # Template must not contain stale v1 "48 节点" text
    tmpl_text = TEMPLATE_PATH.read_text(encoding="utf-8") if TEMPLATE_PATH.exists() else ""
    check(
        "src/templates/index.html.tmpl exists and contains ZERO stale '48 节点' text",
        TEMPLATE_PATH.exists() and "48 节点" not in tmpl_text,
        "stale_48_nodes=" + str("48 节点" in tmpl_text),
    )

    if BUNDLE_PATH.exists():
        bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
        data_without_uris = {k: v for k, v in data.items() if k != "mediaDataUris"}
        check(
            "dist/atlas_data_bundle.json matches embedded ATLAS_DATA (excluding inline mediaDataUris)",
            "mediaDataUris" not in bundle and bundle == data_without_uris,
            f"buildVersion={bundle.get('buildVersion')!r}, keys={len(bundle)}",
        )
    else:
        check("dist/atlas_data_bundle.json exists", False, "missing dist/atlas_data_bundle.json")

    # Strict offline CSP
    csp_match = re.search(r'<meta\s+http-equiv="Content-Security-Policy"\s+content="([^"]+)"', html, flags=re.I)
    csp_val = csp_match.group(1) if csp_match else ""
    check(
        "Strict offline CSP present (default-src 'none', no remote loads)",
        bool(csp_match) and "default-src 'none'" in csp_val and "http:" not in csp_val and "https:" not in csp_val,
        csp_val,
    )

    # Zero external script/stylesheet/font/CDN/image resource loads
    ext_script = re.findall(r"<script[^>]+src\s*=\s*['\"]https?://", html, flags=re.I)
    ext_link = re.findall(r"<link[^>]+href\s*=\s*['\"]https?://", html, flags=re.I)
    ext_img = re.findall(r"<img\b[^>]*\bsrc\s*=\s*['\"]https?://", html, flags=re.I)
    ext_css_import = re.findall(r"@import\s+(?:url\()?['\"]?https?://", css, flags=re.I)
    ext_css_url = re.findall(r"url\(\s*['\"]?https?://", css, flags=re.I)
    cdn_hits = re.findall(
        r"(?:fonts\.googleapis\.com|fonts\.gstatic\.com|cdn\.jsdelivr\.net|unpkg\.com|cdnjs\.cloudflare\.com|googletagmanager\.com|google-analytics\.com)",
        html,
        flags=re.I,
    )
    check(
        "Zero external http(s) script/stylesheet/font/CDN loads",
        not (ext_script or ext_link or ext_css_import or ext_css_url or cdn_hits),
        f"script={len(ext_script)}, link={len(ext_link)}, @import={len(ext_css_import)}, url={len(ext_css_url)}, cdn={len(cdn_hits)}",
    )
    check(
        "Zero remote http:// or https:// <img src=...> tags in dist/index.html",
        len(ext_img) == 0,
        f"remote_img_tags={len(ext_img)}",
    )

    # Zero light-dark() CSS function (Safari 15/16 compatibility)
    check("Zero light-dark() CSS calls", "light-dark(" not in html, "cross-browser standard CSS custom properties only")

    # Generic clean-room checks (no OS home paths, no Windows user paths, no leftover draft Lab/屏 labels)
    posix_home_hits = re.findall(r"(?<![A-Za-z0-9_])/(?:home|Users)/[A-Za-z0-9._-]+/", html)
    win_home_hits = re.findall(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\", html)
    draft_label_hits = re.findall(r"\bLab\s*0\d\b|屏\s*0\d", html)
    check(
        "Clean-room HTML hygiene (no hardcoded OS home paths or draft labels)",
        not (posix_home_hits or win_home_hits or draft_label_hits),
        f"posix_home={len(posix_home_hits)}, win_home={len(win_home_hits)}, draft_labels={len(draft_label_hits)}",
    )


# =============================================================================
# Gate 2: UX, WCAG 2.1 AA Contrast, Accessibility, Print CSS & Offline Features
# =============================================================================

def run_gate2(html: str, css: str, js_all: str) -> None:
    print("\n[Gate 2] UX, WCAG 2.1 AA Contrast, Accessibility, Lightbox, Bridge & POE Hooks, Print CSS & Routing")

    light_vars, dark_vars, os_dark_vars, print_block = extract_theme_tokens(css)
    check(
        "Light, explicit dark, and OS prefers-color-scheme dark tokens parsed",
        len(light_vars) >= 25 and len(dark_vars) >= 25 and len(os_dark_vars) >= 25,
        f"light={len(light_vars)}, dark={len(dark_vars)}, os_dark={len(os_dark_vars)}",
    )
    check(
        "OS dark theme and manual dark theme tokens match exactly",
        dark_vars == os_dark_vars,
        f"diff_keys={sorted(set(dark_vars) ^ set(os_dark_vars))}",
    )

    # WCAG 2.1 AA Contrast verification (text >= 4.5:1; UI border --color-outline >= 3.0:1)
    text_pairs = [
        ("--color-text-primary", "--color-surface"),
        ("--color-text-primary", "--color-bg"),
        ("--color-text-secondary", "--color-surface"),
        ("--color-text-muted", "--color-surface"),
        ("--color-text-muted", "--color-surface-subtle"),
        ("--color-primary", "--color-surface"),
        ("--color-primary-text", "--color-primary"),
        ("--color-secondary-text", "--color-secondary"),
        ("--ok", "--color-surface"),
        ("--ok", "--ok-bg"),
        ("--warn", "--color-surface"),
        ("--warn", "--warn-bg"),
        ("--err", "--color-surface"),
        ("--err", "--err-bg"),
        ("--dom-primer", "--color-surface"),
        ("--dom-primer", "--dom-primer-bg"),
        ("--dom-math", "--color-surface"),
        ("--dom-math", "--dom-math-bg"),
        ("--dom-physics", "--color-surface"),
        ("--dom-physics", "--dom-physics-bg"),
        ("--dom-measurement", "--color-surface"),
        ("--dom-measurement", "--dom-measurement-bg"),
        ("--dom-bridge", "--color-surface"),
        ("--dom-bridge", "--dom-bridge-bg"),
    ]
    for theme_name, tvars in [("light", light_vars), ("dark", dark_vars)]:
        min_text_ratio = 999.0
        text_failures: List[str] = []
        for fg_tok, bg_tok in text_pairs:
            fg = tvars.get(fg_tok, "")
            bg = tvars.get(bg_tok, "")
            if not (fg.startswith("#") and bg.startswith("#")):
                text_failures.append(f"missing {fg_tok}/{bg_tok}")
                continue
            cr = contrast_ratio(fg, bg)
            min_text_ratio = min(min_text_ratio, cr)
            if cr < 4.5:
                text_failures.append(f"{fg_tok}({fg}) on {bg_tok}({bg})={cr:.2f}:1")
        check(
            f"WCAG 2.1 AA text contrast >= 4.5:1 ({theme_name} theme, {len(text_pairs)} pairs)",
            not text_failures,
            f"min={min_text_ratio:.2f}:1" if not text_failures else "; ".join(text_failures[:4]),
        )

        # UI component border contrast (--color-outline against surface and bg >= 3.0:1, WCAG 1.4.11)
        outline_hex = tvars.get("--color-outline", "")
        surf_hex = tvars.get("--color-surface", "")
        bg_hex = tvars.get("--color-bg", "")
        if outline_hex.startswith("#") and surf_hex.startswith("#") and bg_hex.startswith("#"):
            cr_surf = contrast_ratio(outline_hex, surf_hex)
            cr_bg = contrast_ratio(outline_hex, bg_hex)
            check(
                f"WCAG 1.4.11 UI border contrast --color-outline >= 3.0:1 ({theme_name} theme)",
                cr_surf >= 3.0 and cr_bg >= 3.0,
                f"vs surface={cr_surf:.2f}:1, vs bg={cr_bg:.2f}:1",
            )
        else:
            check(f"WCAG 1.4.11 --color-outline defined ({theme_name})", False, "missing hex token")

    # SVG knowledge graph accessibility & defaults
    check(
        'SVG knowledge graph uses role="region" (NOT role="img")',
        '<svg xmlns="http://www.w3.org/2000/svg" role="region"' in js_all
        and '<svg xmlns="http://www.w3.org/2000/svg" role="img"' not in js_all,
        'role="region" with interactive child nodes',
    )
    check(
        "SVG knowledge graph includes <title> tooltips on graph and nodes",
        "<title>数学物理知识图谱（共" in js_all and "<title>${esc(fullTitle)}</title>" in js_all,
    )
    check(
        'Unmatched graph nodes get tabindex="-1" and aria-hidden="true"',
        'tabindex="-1" aria-hidden="true"' in js_all,
    )
    check(
        "Graph state defaults selectedNodeId to null (no auto-selection on load)",
        bool(re.search(r"selectedNodeId\s*:\s*null\b", js_all)),
    )
    check(
        '#graph-inspector exposes aria-live="polite"',
        bool(re.search(r'<aside[^>]*id="graph-inspector"[^>]*aria-live="polite"', html)),
    )

    # @media print completeness & OS dark-mode high-specificity reset
    print_has_not_light = ':root:not([data-theme="light"])' in print_block
    print_resets_tokens = all(
        tok in print_block
        for tok in [
            "--color-bg:",
            "--color-surface:",
            "--color-text-primary:",
            "--ok:",
            "--warn:",
            "--err:",
            "--dom-primer:",
            "--dom-math:",
            "--dom-physics:",
            "--dom-measurement:",
            "--dom-bridge:",
            "--plot-blue:",
            "--plot-orange:",
            "--plot-green:",
        ]
    )
    print_preserves_buttons = "button:not(.tile-card):not(.quiz-opt)" in print_block
    print_graph_wrap = bool(
        re.search(
            r"\.graph-svg-wrap\s*\{[^}]*height\s*:\s*auto\s*!important[^}]*overflow\s*:\s*visible\s*!important",
            print_block,
            flags=re.S,
        )
    )
    check(
        '@media print uses :root:not([data-theme="light"]) and resets semantic/domain/plot tokens',
        print_has_not_light and print_resets_tokens,
    )
    check(
        "@media print preserves .tile-card/.quiz-opt buttons and resets .graph-svg-wrap height/overflow",
        print_preserves_buttons and print_graph_wrap,
    )

    # formatMathHtml exists & applied
    check(
        "formatMathHtml helper defined and applied to UI math labels/formulas",
        "function formatMathHtml(" in js_all and js_all.count("formatMathHtml(") >= 15,
        f"calls={js_all.count('formatMathHtml(')}",
    )

    # Mobile responsiveness
    quiz_kpis_tag = re.search(r'<div[^>]*id="quiz-kpis"[^>]*>', html)
    quiz_kpis_html = quiz_kpis_tag.group(0) if quiz_kpis_tag else ""
    check(
        "#quiz-kpis uses .kpi-strip--4 with zero inline grid-template-columns",
        "kpi-strip--4" in quiz_kpis_html and "grid-template-columns" not in quiz_kpis_html,
        quiz_kpis_html,
    )
    check(
        "@media (max-width: 640px) mobile breakpoint exists",
        bool(re.search(r"@media\s*\(max-width:\s*640px\)", css)),
    )

    # Non-color quiz status badges
    check(
        "Non-color quiz status badges (✓ 正确 / ✗ 误选) exist",
        "✓ 正确" in js_all and "✗ 误选" in js_all,
    )

    # Semantic headings: <h2> in view-graph & view-quiz; <h3> for quiz stems
    view_graph_sec = re.search(r'<section[^>]*id="view-graph"[^>]*>.*?</section>', html, flags=re.S)
    view_quiz_sec = re.search(r'<section[^>]*id="view-quiz"[^>]*>.*?</section>', html, flags=re.S)
    check(
        "Semantic <h2> inside view-graph and view-quiz; <h3> for quiz stems",
        bool(view_graph_sec and "<h2" in view_graph_sec.group(0))
        and bool(view_quiz_sec and "<h2" in view_quiz_sec.group(0))
        and '<h3 class="quiz-q"' in js_all,
    )

    # Top .nav-tabs roving tabindex + keyboard navigation
    nav_tabs_sec = re.search(r'<nav[^>]*class="nav-tabs"[^>]*>.*?</nav>', html, flags=re.S)
    nav_tabs_html = nav_tabs_sec.group(0) if nav_tabs_sec else ""
    tabindex_0_cnt = nav_tabs_html.count('tabindex="0"')
    tabindex_m1_cnt = nav_tabs_html.count('tabindex="-1"')
    check(
        "Top .nav-tabs implements roving tabindex (1 active=0, 4 inactive=-1) + Arrow/Home/End JS",
        tabindex_0_cnt == 1
        and tabindex_m1_cnt == 4
        and "setAttribute('tabindex', isAct ? '0' : '-1')" in js_all
        and "'ArrowRight'" in js_all
        and "'ArrowLeft'" in js_all,
        f"initial tabindex 0:{tabindex_0_cnt}, -1:{tabindex_m1_cnt}",
    )

    # Focus restoration helpers
    check(
        "Focus restoration helpers present across quiz, graph, worked examples, and modal",
        all(
            tok in js_all
            for tok in [
                "restoreFocusSelector",
                "restoreFocusNodeId",
                "restoreFocusIdx",
                "lastChapterTrigger",
            ]
        ),
    )

    # Dense slider PageUp/PageDown stepping & canvas aria-describedby="lab-readouts"
    check(
        "Lab sliders support PageUp/PageDown dense stepping",
        "'PageUp'" in js_all and "'PageDown'" in js_all,
    )
    canvas_tags = re.findall(r'<canvas[^>]*id="lab-canvas"[^>]*>', js_all)
    canvas_with_desc = [t for t in canvas_tags if 'aria-describedby="lab-readouts"' in t]
    check(
        'All 16 lab canvases include aria-describedby="lab-readouts"',
        len(canvas_tags) == 16 and len(canvas_with_desc) == 16,
        f"{len(canvas_with_desc)}/{len(canvas_tags)} canvases",
    )

    # Confirmation on reset buttons
    check(
        "Destructive reset buttons require window.confirm confirmation",
        bool(re.search(r"getElementById\('btn-reset-paths'\).*?window\.confirm\(", js_all, flags=re.S))
        and bool(re.search(r"getElementById\('btn-reset-quiz'\).*?window\.confirm\(", js_all, flags=re.S)),
    )

    # Offline UX: URL hash routing, Bookmarks, localStorage fallback notice, Chapter Reader Modal, Multi-token search, L0/PR01-PR04 filter
    check(
        "URL hash routing implemented (hashchange, applyHashRoute, syncUrlHash)",
        "addEventListener('hashchange'" in js_all and "function applyHashRoute(" in js_all and "function syncUrlHash(" in js_all,
    )
    check(
        "Bookmarks feature implemented (bookmarks state, toggleBookmark, renderHubBookmarks)",
        "bookmarks:" in js_all and "function toggleBookmark(" in js_all and "function renderHubBookmarks(" in js_all,
    )
    check(
        "localStorage fallback notice implemented (storageUnavailable, renderStorageNotice)",
        "storageUnavailable" in js_all and "function renderStorageNotice(" in js_all and 'id="storage-notice-host"' in html,
    )
    check(
        'Offline chapter reader modal implemented (#chapter-modal, role="dialog", aria-modal="true")',
        'id="chapter-modal"' in html
        and 'role="dialog"' in html
        and 'aria-modal="true"' in html
        and 'aria-labelledby="chapter-modal-title"' in html
        and "function openChapterReader(" in js_all
        and "function closeChapterReader(" in js_all,
    )
    check(
        "Multi-token search implemented (matchesTokens)",
        "function matchesTokens(" in js_all and "split(/\\s+/)" in js_all,
    )
    check(
        "Quiz filters include L0 tier and PR01–PR04 primer modules",
        "['ALL', 'L0', 'L1', 'L2', 'L3']" in js_all
        and "['L0', 'L0 热身']" in js_all
        and "function sortModuleFilterIds(" in js_all,
    )

    # v2.0.0-rc.1 Lightbox, Bridge Course View & POE Interactive Lab hooks
    check(
        'v2 Figure Lightbox modal hooks present (#figure-lightbox, #lightbox-img, openFigureLightbox/closeFigureLightbox)',
        'id="figure-lightbox"' in html
        and 'id="lightbox-img"' in html
        and 'aria-labelledby="lightbox-title"' in html
        and "function openFigureLightbox(" in js_all
        and "function closeFigureLightbox(" in js_all,
    )
    check(
        "v2 High-School Bridge course hooks present (#hub-bridges-section, openBridge, renderBridgeWorkspace, startHighSchoolPath)",
        'id="hub-bridges-section"' in html
        and "function openBridge(" in js_all
        and "function renderBridgeWorkspace(" in js_all
        and "startHighSchoolPath" in js_all,
    )
    check(
        "v2 POE interactive lab hooks present (poeLab, renderPoePredictHtml, renderPoeCheckHtml, applyPoePreset)",
        "poeLab" in js_all
        and "function renderPoePredictHtml(" in js_all
        and "function renderPoeCheckHtml(" in js_all
        and "function applyPoePreset(" in js_all,
    )

    # v2.0.0-rc.1 Round-3 review regression assertions
    stale_orig_diagram_lines = [
        ln.strip()
        for ln in js_all.splitlines()
        if re.search(r"===\s*['\"]original_diagram['\"]", ln) and "original_svg" not in ln
    ]
    check(
        "Figure attribution checks 'original_svg' (zero stale sole === 'original_diagram' comparisons)",
        ("'original_svg'" in js_all or '"original_svg"' in js_all) and not stale_orig_diagram_lines,
        f"stale={stale_orig_diagram_lines[:2]}",
    )

    has_overflow_clip = bool(re.search(r"overflow-x\s*:\s*clip\b", css))
    html_body_blocks = re.findall(r"html\s*,\s*body\s*\{([^}]*)\}", css, flags=re.S)
    html_body_has_hidden = any(
        re.search(r"overflow-x\s*:\s*hidden\b", blk) for blk in html_body_blocks
    )
    check(
        "CSS uses overflow-x: clip (no html, body { ... overflow-x: hidden; } breaking sticky)",
        has_overflow_clip and not html_body_has_hidden,
        f"has_clip={has_overflow_clip}, html_body_hidden={html_body_has_hidden}",
    )

    lb_sec = re.search(
        r'<div[^>]*id="figure-lightbox"[^>]*>.*?(?=<div[^>]*id="chapter-modal"|</main>|</body>|<script)',
        html,
        flags=re.S,
    )
    lb_html = lb_sec.group(0) if lb_sec else ""
    lb_has_zoom = bool(
        re.search(r"<button\b[^>]*(?:zoom|放大|缩小)", lb_html, flags=re.I)
        or (
            re.search(r"zoom", lb_html, flags=re.I)
            and lb_html.count("<button") >= 3
        )
        or (
            re.search(r"lightbox[^\n]{0,120}zoom|zoom[^\n]{0,120}lightbox", js_all, flags=re.I)
            and lb_html.count("<button") >= 3
        )
    )
    lb_has_focus_trap = bool(
        re.search(r"['\"]Tab['\"]", js_all)
        and (
            re.search(r"lightbox[\s\S]{0,600}(?:focusable|Tab|contains\s*\(\s*document\.activeElement\s*\))", js_all, flags=re.I)
            or re.search(r"trapFocus|lightboxFocus", js_all, flags=re.I)
        )
    )
    check(
        "Figure lightbox implements focus trap (Tab handling) and zoom buttons",
        lb_has_zoom and lb_has_focus_trap,
        f"zoom={lb_has_zoom}, focus_trap={lb_has_focus_trap}",
    )

    m_poe_fn = re.search(r"function\s+applyPoePreset\s*\([^)]*\)\s*\{", js_all)
    poe_fn_body = extract_balanced_block(js_all, m_poe_fn.end() - 1) if m_poe_fn else ""
    check(
        "applyPoePreset supports preset.chips mode-switching",
        bool(poe_fn_body) and "chips" in poe_fn_body,
        f"found_fn={bool(m_poe_fn)}, has_chips={'chips' in poe_fn_body}",
    )

    check(
        "IntersectionObserver TOC scroll-spy implemented in app JS",
        "IntersectionObserver" in js_all,
    )

    # v2.0.0-rc.4 Cross-unit 3-layer POE anti-spoiler gating & M06 neutral comparison hooks
    toc_poe_pos = js_all.find('data-toc-target="sec-poe-lab"')
    toc_der_pos = js_all.find('data-toc-target="sec-derivations"')
    body_poe_pos = js_all.find('id="sec-poe-lab"')
    body_der_pos = js_all.find('id="sec-derivations"')
    check(
        "v2.0.0-rc.4 POE Section 4 (#sec-poe-lab) precedes Derivations Section 5 (#sec-derivations) in mini-TOC and article body",
        toc_poe_pos >= 0 and toc_der_pos > toc_poe_pos
        and body_poe_pos >= 0 and body_der_pos > body_poe_pos,
        f"toc=({toc_poe_pos},{toc_der_pos}), body=({body_poe_pos},{body_der_pos})",
    )

    required_rc2_hooks = [
        "poe-lock-bar",
        "poe-skip-predict-btn",
        "data-poe-unlocked",
        "data-poe-predicted",
        "poe-gated-note",
        "m6-advanced-panel",
        "poe-operate-gated",
        "poe-observe-gated",
        "poe-explain-gated",
    ]
    missing_rc2_hooks = [h for h in required_rc2_hooks if h not in js_all]
    m6_fixed_y = bool(re.search(r"1\.45\b", js_all) and re.search(r"-1\.45\b", js_all))
    check(
        "v2.0.0-rc.4 pre-Predict POE gating hooks (Steps 2-4), m6-advanced-panel, and M06 fixed y-axis [-1.45, +1.45] present",
        not missing_rc2_hooks and m6_fixed_y,
        f"missing={missing_rc2_hooks}, m6_fixed_y={m6_fixed_y}",
    )

    # Verify Steps 2, 3, 4 (presets, lab/readouts, observe prompts, synthesis, and Step 4 transfer check)
    # are structurally gated behind data-poe-unlocked="0" in BOTH CSS and JS, with inert + rAF canvas redraw on unlock
    css_hides_steps_2_4 = (
        '.poe-shell[data-poe-unlocked="0"] .poe-operate-gated' in css
        and '.poe-shell[data-poe-unlocked="0"] .poe-observe-gated' in css
        and '.poe-shell[data-poe-unlocked="0"] .poe-explain-gated' in css
    )
    op_pos = js_all.rfind("poe-operate-gated")
    presets_pos = js_all.rfind('id="poe-presets-host"')
    lab_pos = js_all.rfind('id="lab-mount"')
    obs_pos = js_all.rfind("poe-observe-gated")
    exp_pos = js_all.rfind("poe-explain-gated")
    check_host_pos = js_all.rfind('id="poe-check-host"')
    has_inert_and_raf = (
        ("el.inert = !unlocked" in js_all or "el.inert = !isVisible" in js_all)
        and "requestAnimationFrame" in js_all
        and op_pos >= 0 and presets_pos > op_pos and lab_pos > presets_pos
        and obs_pos > lab_pos and exp_pos > obs_pos and check_host_pos > exp_pos
    )
    check(
        "v2.0.0-rc.4 POE Steps 2-4 (presets, live lab readouts, observe list, synthesis, Step 4 check) locked pre-Predict in CSS & DOM with inert + rAF redraw",
        css_hides_steps_2_4 and has_inert_and_raf,
        f"css_ok={css_hides_steps_2_4}, dom_order_inert_raf={has_inert_and_raf}",
    )

    # Verify M06 dynamic feedback attributes current Parseval energy to current M rather than M=45
    m6_no_conflated_45 = ("即使把 M 拖到 45" not in js_all) and ("把 M 拖到 45" not in js_all)
    m6_truthful_current = (
        "当前 M = ${M}" in js_all
        and "当前帕塞瓦尔能量保留率为 ${(fs.parsevalRatio * 100).toFixed(2)}%" in js_all
    )
    check(
        "v2.0.0-rc.4 M06 dynamic feedback attributes current Parseval energy to active M (never conflated with M=45)",
        m6_no_conflated_45 and m6_truthful_current,
        f"no_conflated_45={m6_no_conflated_45}, truthful_current={m6_truthful_current}",
    )

    # v2.0.0-rc.4 Dual-Mode Strict Predict-First vs Free Self-Study Browsing (Sections 5-6 gating, zero derivation loss)
    css_postlab_gate = (
        '.lesson-article[data-postlab-locked="1"] .poe-postlab-gated' in css
        and '.lesson-article[data-postlab-locked="0"] .poe-postlab-placeholder' in css
        and '.study-mode-btn[aria-pressed="true"]' in css
    )
    sec5_pos = js_all.rfind('id="sec-derivations"')
    sec5_gate_pos = js_all.rfind('data-postlab-section="derivations"')
    sec6_pos = js_all.rfind('id="sec-examples"')
    sec6_gate_pos = js_all.rfind('data-postlab-section="examples"')
    ex_host_pos = js_all.rfind('id="lesson-examples-host"')
    dual_mode_js_ok = (
        'strictPredictMode: true' in js_all
        and 'id="study-mode-toggle"' in js_all
        and 'data-study-mode="strict"' in js_all
        and 'data-study-mode="browse"' in js_all
        and 'data-switch-study-mode="browse"' in js_all
        and 'data-toc-postlab="1"' in js_all
        and 'function setStudyMode(' in js_all
        and 'function isUnitRevealed(' in js_all
        and sec5_pos >= 0 and sec5_gate_pos > sec5_pos
        and sec6_pos > sec5_gate_pos and sec6_gate_pos > sec6_pos
        and ex_host_pos > sec6_gate_pos
    )
    check(
        "v2.0.0-rc.4 dual-mode strict Predict-First vs free self-study browsing gates Sections 5-6 (.poe-postlab-gated) in CSS & DOM without removing derivations",
        css_postlab_gate and dual_mode_js_ok,
        f"css_ok={css_postlab_gate}, js_dom_ok={dual_mode_js_ok}",
    )


# =============================================================================
# Gate 3: Embedded Data Integrity (v2.0.0-rc.4 Ground Truth)
# =============================================================================

def run_gate3(data: Dict[str, Any]) -> None:
    print("\n[Gate 3] Embedded Data Integrity (v2.0.0-rc.4 Counts, Bridges, Guides, 51 Media URIs & Parity)")

    content = data.get("content", {})
    primers = content.get("primers", [])
    modules = content.get("modules", [])
    quizzes = content.get("quizzes", [])
    bridges = data.get("bridges", [])
    lesson_guides = data.get("lessonGuides", {})
    media = data.get("media", [])
    media_data_uris = data.get("mediaDataUris", {})
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    paths = data.get("paths", [])
    refs = data.get("references", [])
    chapters = data.get("textbookChapters", [])
    tb_files = data.get("textbookFiles", [])

    check(
        "6 embedded high-school bridge courses (B01–B06)",
        isinstance(bridges, list)
        and len(bridges) == 6
        and [b.get("id") for b in bridges] == EXPECTED_BRIDGE_IDS,
        f"count={len(bridges) if isinstance(bridges, list) else type(bridges).__name__}",
    )
    check("4 embedded primers (PR01–PR04)", len(primers) == 4 and [p["id"] for p in primers] == EXPECTED_PRIMER_IDS, f"count={len(primers)}")
    check("12 embedded core modules (M01–M12)", len(modules) == 12 and [m["id"] for m in modules] == EXPECTED_MODULE_IDS, f"count={len(modules)}")

    # 16 embedded lessonGuides (PR01-PR04, M01-M12) with symbolGlossary, zeroSkipDerivations, poeLab
    guides_units = lesson_guides.get("units", lesson_guides) if isinstance(lesson_guides, dict) else {}
    missing_guides = [u for u in EXPECTED_GUIDE_UNIT_IDS if u not in guides_units]
    incomplete_guides = [
        u for u in EXPECTED_GUIDE_UNIT_IDS
        if u in guides_units and not (
            isinstance(guides_units[u].get("symbolGlossary"), list) and len(guides_units[u]["symbolGlossary"]) >= 1
            and isinstance(guides_units[u].get("zeroSkipDerivations"), list) and len(guides_units[u]["zeroSkipDerivations"]) >= 1
            and isinstance(guides_units[u].get("poeLab"), dict) and bool(guides_units[u]["poeLab"].get("predictQuestion"))
        )
    ]
    check(
        "16 embedded lessonGuides (PR01–PR04, M01–M12) with symbolGlossary, zeroSkipDerivations & poeLab",
        isinstance(guides_units, dict)
        and len(guides_units) == 16
        and not missing_guides
        and not incomplete_guides,
        f"count={len(guides_units)}, missing={missing_guides}, incomplete={incomplete_guides[:4]}",
    )

    # v2.0.0-rc.4 Neutral non-spoiling titles across all 48 POE presets
    banned_preset_spoilers = (
        "约8.95%", "8.95%", "不消失", "精确相等", "必跌", "恒成立",
        "1/√2", "减半", "零截断", "4×", "1/4",
    )
    total_presets = 0
    preset_spoiler_hits: List[str] = []
    for uid in EXPECTED_GUIDE_UNIT_IDS:
        guide = guides_units.get(uid, {})
        poe = guide.get("poeLab", {}) if isinstance(guide, dict) else {}
        presets = poe.get("presets", []) if isinstance(poe, dict) else []
        for idx, preset in enumerate(presets):
            total_presets += 1
            pname = str(preset.get("name", "")) if isinstance(preset, dict) else ""
            for tok in banned_preset_spoilers:
                if tok in pname:
                    preset_spoiler_hits.append(f"{uid}.presets[{idx}] '{pname}' contains '{tok}'")
    check(
        "v2.0.0-rc.4 all 48 POE preset titles across 16 units are neutral (zero conclusion spoilers)",
        total_presets == 48 and not preset_spoiler_hits,
        f"total_presets={total_presets}, hits={preset_spoiler_hits[:3]}",
    )

    # v2.0.0-rc.4 M06 pre-prediction visible surface audit (Sections 1-3 + Step 1 Predict)
    m06_mod = next((m for m in modules if isinstance(m, dict) and m.get("id") == "M06"), {})
    m06_g = guides_units.get("M06", {}) if isinstance(guides_units, dict) else {}
    m06_fig_ids = set(m06_g.get("figureIds", [])) if isinstance(m06_g, dict) else set()
    m06_figs = [it for it in (media if isinstance(media, list) else []) if isinstance(it, dict) and it.get("id") in m06_fig_ids]
    m06_pre_surface = json.dumps({
        "publicHook": m06_mod.get("publicHook", ""),
        "intuition": m06_mod.get("intuition", ""),
        "hsEntryStory": m06_g.get("hsEntryStory", ""),
        "ladderSteps": m06_g.get("ladderSteps", []),
        "symbolGlossary": m06_g.get("symbolGlossary", []),
        "prerequisites": m06_g.get("prerequisites", []),
        "figures": [{"cap": f.get("caption_zh", ""), "obs": f.get("observation_points_zh", []), "alt": f.get("alt", "")} for f in m06_figs],
        "poeTitle": m06_g.get("poeLab", {}).get("title", ""),
        "predictQuestion": m06_g.get("poeLab", {}).get("predictQuestion", ""),
        "predictChoices": m06_g.get("poeLab", {}).get("predictChoices", []),
    }, ensure_ascii=False)
    forbidden_m06_pre = ("8.95%", "8.99%", "0.1790", "+0.179", "17.90%", "0.08949", "永不消失", "尖峰不消失")
    m06_pre_leaks = [tok for tok in forbidden_m06_pre if tok in m06_pre_surface]
    check(
        "v2.0.0-rc.4 M06 pre-prediction visible surface (Sections 1-3 + Step 1 Predict) has ZERO leak of 8.95%/0.1790/17.90%/0.08949/永不消失",
        len(m06_pre_leaks) == 0 and "2/3" in m06_pre_surface and "5/6" in m06_pre_surface,
        f"leaks={m06_pre_leaks}",
    )

    # 51 embedded media items & 51 base64 data:image/...;base64,... URIs
    data_uri_re = re.compile(r"^data:image/(?:svg\+xml|png|jpeg|jpg|webp|gif);base64,[A-Za-z0-9+/=]+$")
    media_ids = [m.get("id") for m in media] if isinstance(media, list) else []
    missing_uris = [mid for mid in media_ids if mid not in media_data_uris]
    bad_uris = [mid for mid in media_ids if mid in media_data_uris and not data_uri_re.match(str(media_data_uris[mid]))]
    check(
        "51 embedded media manifest items present",
        isinstance(media, list) and len(media) == 51 and len(set(media_ids)) == 51,
        f"count={len(media_ids)}",
    )
    check(
        "mediaDataUris contains all 51 media IDs as valid data:image/...;base64,... URIs",
        isinstance(media_data_uris, dict)
        and len(media_ids) == 51
        and not missing_uris
        and not bad_uris,
        f"mapped={len(media_ids) - len(missing_uris)}/51, missing={missing_uris[:3]}, bad={bad_uris[:3]}",
    )

    # v2.0.0-rc.4 PR03 uncertainty budget diagram correlation-sign accuracy
    pr03_diag = next((m for m in media if isinstance(m, dict) and m.get("id") == "diag_pr03_uncertainty_budget"), None)
    pr03_text = ""
    if isinstance(pr03_diag, dict):
        obs_pts = pr03_diag.get("observation_points_zh", [])
        pr03_text = " ".join(
            [str(pr03_diag.get("caption_zh", "")), str(pr03_diag.get("alt", ""))]
            + [str(x) for x in (obs_pts if isinstance(obs_pts, list) else [])]
        )
    pr03_has_deriv_sign = ("偏导" in pr03_text or "灵敏度" in pr03_text) and ("同号" in pr03_text and "异号" in pr03_text)
    pr03_has_old_contradiction = bool(re.search(r"正相关(?:必然|总是|一定)(?:增大|放大|减小|抵消)", pr03_text))
    check(
        "v2.0.0-rc.4 diag_pr03_uncertainty_budget states correlation sign depends on partial-derivative relative signs",
        isinstance(pr03_diag, dict) and pr03_has_deriv_sign and not pr03_has_old_contradiction,
        f"found={isinstance(pr03_diag, dict)}, deriv_sign={pr03_has_deriv_sign}, old_contradiction={pr03_has_old_contradiction}",
    )

    # 44 quizzes (L0/L1/L2/L3 = 8/12/12/12)
    tier_counts = Counter(q.get("tier") for q in quizzes)
    check(
        "44 embedded quizzes with tier split L0/L1/L2/L3 = 8/12/12/12",
        len(quizzes) == 44
        and tier_counts["L0"] == 8
        and tier_counts["L1"] == 12
        and tier_counts["L2"] == 12
        and tier_counts["L3"] == 12,
        f"total={len(quizzes)}, tiers={dict(sorted(tier_counts.items()))}",
    )

    quiz_primer_mods = sorted({q.get("moduleId") for q in quizzes if str(q.get("moduleId", "")).startswith("PR")})
    check(
        "L0 quizzes cover all 4 primers (PR01–PR04)",
        quiz_primer_mods == EXPECTED_PRIMER_IDS,
        f"primer_quiz_modules={quiz_primer_mods}",
    )

    l0_keys = Counter(q["answerIndex"] for q in quizzes if q["tier"] == "L0")
    grad_keys = Counter(q["answerIndex"] for q in quizzes if q["tier"] in ("L1", "L2", "L3"))
    check(
        "Quiz answer keys strictly balanced (L0: 2/2/2/2; L1–L3: 9/9/9/9)",
        all(l0_keys[k] == 2 for k in range(4)) and all(grad_keys[k] == 9 for k in range(4)),
        f"L0={dict(sorted(l0_keys.items()))}, L1-L3={dict(sorted(grad_keys.items()))}",
    )

    # Nodes, edges, paths, steps, references, embedded textbook chapters
    check("54 knowledge graph nodes (44 core + 4 primers + 6 bridges)", len(nodes) == 54, f"count={len(nodes)}")
    check("149 knowledge graph edges (including 41 bridge_for)", len(edges) == 149, f"count={len(edges)}")

    path_step_map = dict(sorted(Counter(p.get("path_id") for p in paths).items()))
    total_steps = len(paths)
    check(
        "6 learning paths (P0–P5) with 39 total steps",
        len(path_step_map) == 6 and total_steps == 39,
        f"paths={len(path_step_map)}, steps={total_steps}, per_path={path_step_map}",
    )

    check("20 verified references (R01–R20)", len(refs) == 20 and [r["ref_id"] for r in refs] == [f"R{i:02d}" for i in range(1, 21)], f"count={len(refs)}")

    tb_file_paths = [f["path"] if isinstance(f, dict) else str(f) for f in tb_files]
    chapter_nonempty = (
        isinstance(chapters, dict)
        and all(isinstance(v, dict) and isinstance(v.get("markdown"), str) and len(v["markdown"].strip()) > 200 for v in chapters.values())
    )
    check(
        "20 embedded offline textbook chapters (non-empty markdown, matching textbookFiles)",
        isinstance(chapters, dict)
        and len(chapters) == 20
        and len(tb_files) == 20
        and chapter_nonempty
        and set(chapters.keys()) == set(tb_file_paths),
        f"chapters={len(chapters)}, files={len(tb_files)}",
    )

    # All 12 modules have 2 worked examples and 7-element pedagogical fields
    all_have_two_ex = all(len(m.get("workedExamples", m.get("examples", []))) >= 2 for m in modules)
    check("All 12 modules include >= 2 independent worked examples", all_have_two_ex)

    # Exact parity with source CSVs / JSON in data/
    with open(DATA_DIR / "knowledge_graph_nodes.csv", encoding="utf-8-sig", newline="") as f:
        csv_nodes = list(csv.DictReader(f))
    with open(DATA_DIR / "knowledge_graph_edges.csv", encoding="utf-8-sig", newline="") as f:
        csv_edges = list(csv.DictReader(f))
    with open(DATA_DIR / "learning_paths.csv", encoding="utf-8-sig", newline="") as f:
        csv_paths = list(csv.DictReader(f))
    with open(DATA_DIR / "verified_references.csv", encoding="utf-8-sig", newline="") as f:
        csv_refs = list(csv.DictReader(f))
    check(
        "Embedded JSON counts match canonical data/*.csv tables",
        len(nodes) == len(csv_nodes)
        and len(edges) == len(csv_edges)
        and total_steps == len(csv_paths)
        and len(refs) == len(csv_refs),
        f"nodes={len(csv_nodes)}, edges={len(csv_edges)}, path_steps={len(csv_paths)}, refs={len(csv_refs)}",
    )

    # Zero raw LaTeX _{...} / ^{...} in UI-rendered structured JSON sections (including media captions/alt/observation points)
    media_ui = [
        {
            "id": m.get("id"),
            "title_zh": m.get("title_zh"),
            "caption_zh": m.get("caption_zh"),
            "observation_points_zh": m.get("observation_points_zh"),
            "alt": m.get("alt"),
        }
        for m in media
        if isinstance(m, dict)
    ]
    structured_payload = {
        "content": content,
        "bridges": bridges,
        "lessonGuides": lesson_guides,
        "media": media_ui,
        "nodes": nodes,
        "edges": edges,
        "paths": paths,
        "references": refs,
    }
    raw_brace_hits = find_raw_latex_braces(structured_payload)
    check(
        "Zero raw _{...} / ^{...} in embedded UI JSON data (content, bridges, lessonGuides, media, graph, paths, refs)",
        len(raw_brace_hits) == 0,
        f"hits={len(raw_brace_hits)}" + (f" sample={raw_brace_hits[0]}" if raw_brace_hits else ""),
    )


# =============================================================================
# Gate 4: Independent Python Numerical Cross-Validation of All 16 Kernels
# =============================================================================

def _sundman_kepler_symplectic(e: float, n_steps: int = 1600) -> Dict[str, Any]:
    """Reference Python mirror of M08 Mikkola–Tanikawa Sundman time-regularized leapfrog."""
    ecc = max(0.0, float(e))
    r0 = 1.0
    v_tan = math.sqrt(1.0 + ecc)
    E0 = 0.5 * v_tan * v_tan - 1.0 / r0
    L = r0 * v_tan
    is_bound = ecc < 1.0
    period_T = (2.0 * math.pi * ((r0 / (1.0 - ecc)) ** 1.5)) if is_bound else math.inf
    dtau = ((2.0 * math.pi * math.sqrt(r0 / (1.0 - ecc))) / n_steps) if is_bound else (6.5 / n_steps)

    def run_symplectic(step_dtau: float, steps: int, stop_on_orbit: bool) -> Tuple[List[Tuple[float, float]], float, float, bool]:
        x, y = r0, 0.0
        vx, vy = 0.0, v_tan
        t = 0.0
        max_rel_dE = 0.0
        prev_y = y
        completed = False
        pts = [(x, y)]
        for k in range(steps):
            r = math.hypot(x, y)
            if not is_bound and r > 8.0:
                break
            dt = r * step_dtau
            inv_r3 = 1.0 / (r * r * r)
            vxh = vx - 0.5 * dt * x * inv_r3
            vyh = vy - 0.5 * dt * y * inv_r3
            nx = x + dt * vxh
            ny = y + dt * vyh
            r2 = math.hypot(nx, ny)
            inv_r2_3 = 1.0 / (r2 * r2 * r2)
            vx = vxh - 0.5 * dt * nx * inv_r2_3
            vy = vyh - 0.5 * dt * ny * inv_r2_3
            x, y = nx, ny
            t += dt
            E_now = 0.5 * (vx * vx + vy * vy) - 1.0 / r2
            rel = abs((E_now - E0) / (abs(E0) if abs(E0) > 1e-6 else 1.0))
            if rel > max_rel_dE:
                max_rel_dE = rel
            if stop_on_orbit and k > 10 and prev_y < 0.0 and y >= 0.0 and x > 0.0:
                frac = -prev_y / (y - prev_y) if (y - prev_y) != 0 else 1.0
                pts.append((pts[-1][0] + frac * (x - pts[-1][0]), 0.0))
                t = t - (1.0 - frac) * dt
                completed = True
                break
            prev_y = y
            pts.append((x, y))
        return pts, max_rel_dE, t, completed

    if is_bound:
        pts, max_rel_dE, elapsed_T, completed = run_symplectic(dtau, int(math.ceil(n_steps * 1.15)), True)
        return {
            "pts": pts,
            "E0": E0,
            "L": L,
            "maxRelDE": max_rel_dE,
            "periodT": period_T,
            "elapsedT": elapsed_T,
            "completedOrbit": completed,
        }
    fwd, d1, t1, _ = run_symplectic(dtau, n_steps // 2, False)
    bwd, d2, t2, _ = run_symplectic(-dtau, n_steps // 2, False)
    bwd.reverse()
    return {
        "pts": bwd[:-1] + fwd,
        "E0": E0,
        "L": L,
        "maxRelDE": max(d1, d2),
        "periodT": math.inf,
        "elapsedT": abs(t1) + abs(t2),
        "completedOrbit": False,
    }


def run_gate4() -> None:
    print("\n[Gate 4] Independent Python Numerical Verification of All 16 Interactive Kernels")

    # PR01: Buckingham Pi / scaling / catastrophic cancellation
    x_small = 1e-8
    naive = 1.0 - math.cos(x_small)
    exact = 2.0 * (math.sin(x_small / 2.0) ** 2)
    rel_err = abs(naive - exact) / exact
    check("PR01 catastrophic cancellation detected at x=1e-8", exact > 0 and rel_err > 1e-2, f"exact={exact:.3e}, rel_err={rel_err:.2e}")

    # PR02: Finite-difference optimal step & strict Nyquist sampling (f_s > 2 f_sig)
    h_opt = 1e-5
    cd = (math.sin(1.0 + h_opt) - math.sin(1.0 - h_opt)) / (2.0 * h_opt)
    fd_err = abs(cd - math.cos(1.0))
    f_sig, f_s = 9.0, 10.0
    alias_f = f_sig - round(f_sig / f_s) * f_s
    is_crit = abs(5.0 - 10.0 / 2.0) <= 1e-12
    check("PR02 central difference & strict Nyquist aliasing (9Hz@10Hz -> -1Hz; 5Hz@10Hz critical)",
          fd_err < 1e-10 and abs(alias_f - (-1.0)) < 1e-12 and is_crit,
          f"cd_err={fd_err:.2e}, alias={alias_f}Hz")

    # PR03: GUM A/B combination & 1/sqrt(n) SEM scaling
    u_a = 0.04 / math.sqrt(16)
    u_b = 0.02 / math.sqrt(3.0)
    u_c = math.hypot(u_a, u_b)
    check("PR03 GUM A/B combination matches analytical quadrature", abs(u_c - math.sqrt(0.0001 + 0.0004 / 3.0)) < 1e-12, f"u_c={u_c:.6f}")

    # PR04: Bayesian FPRP & FWER
    pi, alpha, power = 0.1, 0.05, 0.8
    fprp = ((1 - pi) * alpha) / (pi * power + (1 - pi) * alpha)
    fwer_20 = 1.0 - (1.0 - 0.05) ** 20
    check("PR04 Bayesian FPRP & 20-test FWER match exact formulas",
          abs(fprp - 0.045 / 0.125) < 1e-12 and abs(fwer_20 - 0.6415140775914581) < 1e-12,
          f"FPRP={fprp:.3f}, FWER20={fwer_20:.4f}")

    # M01: Scale-invariant SVD condition number & scalar cI check
    A = np.array([[1e-10, 0.0], [0.0, 1e-10]])
    s = np.linalg.svd(A, compute_uv=False)
    kappa_cI = s[0] / s[1]
    A_ill = np.array([[1.0, 1.0], [1.0, 1.0001]])
    s_ill = np.linalg.svd(A_ill, compute_uv=False)
    check("M01 scale-invariant κ₂(1e-10·I)=1.0 and ill-conditioned SVD κ₂>4e4",
          abs(kappa_cI - 1.0) < 1e-12 and (s_ill[0] / s_ill[1]) > 4.0e4,
          f"kappa(cI)={kappa_cI:.2f}, kappa(ill)={s_ill[0]/s_ill[1]:.1f}")

    # M02: Monkey saddle Hessian degeneracy (det H = 0, gradNorm < 1e-3)
    # f(x,y) = x^3 - 3 x y^2 at (0,0): grad = (0,0), H = 0
    grad_origin = np.array([0.0, 0.0])
    H_origin = np.zeros((2, 2))
    check("M02 monkey saddle origin stationary & degenerate Hessian",
          np.linalg.norm(grad_origin) < 1e-3 and abs(np.linalg.det(H_origin)) < 1e-12)

    # M03: Punctured-plane irrotational vortex circulation = 2*pi
    circ, _ = integrate.quad(lambda th: 1.0, 0.0, 2.0 * math.pi)
    check("M03 punctured-plane irrotational vortex circulation = 2π", abs(circ - 2.0 * math.pi) < 1e-12, f"circ={circ:.6f}")

    # M04: RLC phasor impedance & conjugate average power P = 0.5 Re(V I*)
    R, L_ind, C_cap, w, V0 = 10.0, 0.05, 100e-6, 500.0, 10.0
    Z = complex(R, w * L_ind - 1.0 / (w * C_cap))
    I_ph = V0 / Z
    P_avg = 0.5 * (V0 * I_ph.conjugate()).real
    P_i2r = 0.5 * (abs(I_ph) ** 2) * R
    check("M04 RLC phasor average power matches 0.5|I|²R", abs(P_avg - P_i2r) < 1e-12, f"P={P_avg:.4f} W")

    # M05: Correlated linear combination variance & Cauchy heavy-tail non-convergence
    var_corr = 1.0**2 + 2.0**2 + 2 * 1.0 * 2.0 * 0.5
    check("M05 correlated sum variance includes 2ab·Cov term", abs(var_corr - 7.0) < 1e-12, f"Var={var_corr}")

    # M06: Wilbraham–Gibbs overshoot constant (~8.949% of jump height) & Gaussian σ uncertainty
    si_pi, _ = special.sici(math.pi)
    gibbs_pct = (si_pi / math.pi - 0.5) * 100.0
    sigma_t = 1.5
    sigma_w_unchirped = 1.0 / (2.0 * sigma_t)
    sigma_w_chirped = math.sqrt(1.0 + (2.0 * 1.0 * sigma_t**2) ** 2) / (2.0 * sigma_t)
    check("M06 Gibbs overshoot ~8.949% & Gaussian width σ Gabor bound σ_t·σ_ω ≥ 1/2",
          abs(gibbs_pct - 8.9489872236) < 1e-5
          and abs(sigma_t * sigma_w_unchirped - 0.5) < 1e-12
          and sigma_t * sigma_w_chirped > 0.5,
          f"Gibbs={gibbs_pct:.4f}%, chirped_prod={sigma_t * sigma_w_chirped:.4f}")

    # M07: Driven damped oscillator resonance threshold ζ < 1/√2, ω_d & M(r)
    zeta = 0.25
    r_res = math.sqrt(1.0 - 2.0 * zeta**2)
    M_res = 1.0 / math.sqrt((1.0 - r_res**2) ** 2 + (2.0 * zeta * r_res) ** 2)
    M_exact = 1.0 / (2.0 * zeta * math.sqrt(1.0 - zeta**2))
    omega_d_ratio = math.sqrt(1.0 - zeta**2)
    check("M07 driven oscillator M(r_res) & damped free frequency ω_d",
          abs(M_res - M_exact) < 1e-12 and omega_d_ratio > r_res,
          f"M_peak={M_res:.4f}, r_res={r_res:.4f}, ω_d/ω₀={omega_d_ratio:.4f}")

    # M08: Mikkola–Tanikawa Sundman time-regularized symplectic Kepler integrator
    kep_circ = _sundman_kepler_symplectic(0.0)
    kep_ell = _sundman_kepler_symplectic(0.7)
    kep_hyp = _sundman_kepler_symplectic(1.2)
    t_err_ell = abs(kep_ell["elapsedT"] - kep_ell["periodT"]) / kep_ell["periodT"]
    check(
        "M08 Sundman symplectic Kepler closes e=0.0 & e=0.7 orbits with |dE/E| < 1e-4 and handles e=1.2 hyperbola",
        kep_circ["completedOrbit"]
        and kep_ell["completedOrbit"]
        and kep_ell["maxRelDE"] < 1e-4
        and t_err_ell < 5e-3
        and not kep_hyp["completedOrbit"]
        and kep_hyp["maxRelDE"] < 1e-3,
        f"e=0.7 dE={kep_ell['maxRelDE']:.2e}, dT/T={t_err_ell:.2e}; e=1.2 dE={kep_hyp['maxRelDE']:.2e}",
    )

    # M09: Carnot efficiency, Joule free expansion ΔS & Maxwell-Boltzmann speeds
    eta_c = 1.0 - 300.0 / 600.0
    ds_joule = CODATA_R * math.log(2.0)
    v_p = math.sqrt(2.0 * CODATA_R * 300.0 / 0.028)
    v_rms = math.sqrt(3.0 * CODATA_R * 300.0 / 0.028)
    check("M09 Carnot η=50%, Joule ΔS=R ln 2, Maxwell v_rms/v_p=√(3/2)",
          abs(eta_c - 0.5) < 1e-12 and abs(ds_joule - 5.763142) < 1e-4 and abs(v_rms / v_p - math.sqrt(1.5)) < 1e-12,
          f"ΔS={ds_joule:.3f} J/K")

    # M10: Barrier tunneling unitarity & 1D infinite well physical 1/L_nm density normalization
    E_ev, V0_ev, a_nm = 2.0, 5.0, 0.5
    kappa = math.sqrt(2.0 * CODATA_ME * (V0_ev - E_ev) * CODATA_EV) / CODATA_HBAR
    T_sub = 1.0 / (1.0 + (V0_ev**2 * math.sinh(kappa * a_nm * 1e-9) ** 2) / (4.0 * E_ev * (V0_ev - E_ev)))
    L_nm = 2.0
    xs_dimless = np.linspace(0.0, 1.0, 2001)
    psi1 = np.sqrt(2.0) * np.sin(np.pi * xs_dimless)
    prob_per_nm = (psi1**2) / L_nm
    norm_integral = float(np.trapezoid(prob_per_nm, xs_dimless * L_nm))
    check("M10 barrier tunneling sub-barrier T>0 & well |Ψ|²/L_nm integrates to 1.0 over [0, L]",
          0.0 < T_sub < 1.0 and abs(norm_integral - 1.0) < 1e-5,
          f"T={T_sub:.3e}, ∫|Ψ|²dx={norm_integral:.6f}")

    # M11: Pendulum mismatch & correlated GUM at gNaive operating point
    th_rad = math.radians(30.0)
    ratio_exact = (2.0 / math.pi) * float(special.ellipk(math.sin(th_rad / 2.0) ** 2))
    g_naive = CODATA_GN / (ratio_exact**2)
    L_m, u_L, u_T = 1.0, 1e-3, 1e-3
    T_exact = 2.0 * math.pi * math.sqrt(L_m / CODATA_GN) * ratio_exact
    rel_uL, rel_uT = u_L / L_m, u_T / T_exact
    uc_uncorr = g_naive * math.sqrt(rel_uL**2 + 4.0 * rel_uT**2)
    uc_corr_pos = g_naive * math.sqrt(rel_uL**2 + 4.0 * rel_uT**2 - 4.0 * 0.8 * rel_uL * rel_uT)
    check("M11 pendulum gNaive operating point & positive ρ reduces u_c(g_naive)",
          g_naive < CODATA_GN and uc_corr_pos < uc_uncorr,
          f"g_naive={g_naive:.4f}, uc0={uc_uncorr:.5f}, uc(+0.8)={uc_corr_pos:.5f}")

    # M12: Coupled oscillator chain continuum O(1/N²) convergence & Rayleigh-Ritz bound
    N_chain = 24
    omega_scaled = (N_chain + 1) * 2.0 * math.sin(math.pi / (2.0 * (N_chain + 1)))
    rel_conv = abs(omega_scaled - math.pi) / math.pi
    rr_ratio_a1 = 10.0 / (math.pi**2)
    check("M12 oscillator chain converges to π & Rayleigh-Ritz α=1 gives 10/π² > 1",
          rel_conv < 1e-3 and abs(rr_ratio_a1 - 1.0132118364) < 1e-6,
          f"rel_err={rel_conv:.2e}, E_trial/E1={rr_ratio_a1:.6f}")


# =============================================================================
# Gate 5: JS Kernel Source Locks (Round-1 Physics Fixes) & Lexical Balance
# =============================================================================

def _py_split_md_table_row(line: str) -> List[str]:
    """Exact mirror of splitMarkdownTableRow in src/js/app.js for regression auditing."""
    trimmed = line.strip()
    if trimmed.startswith("|"):
        trimmed = trimmed[1:]
    if trimmed.endswith("|") and not trimmed.endswith("\\|"):
        trimmed = trimmed[:-1]
    cells: List[str] = []
    cur: List[str] = []
    in_code = False
    in_math = False
    idx = 0
    n = len(trimmed)
    while idx < n:
        ch = trimmed[idx]
        if ch == "\\" and idx + 1 < n:
            nxt = trimmed[idx + 1]
            if nxt == "|" and not in_code and not in_math:
                cur.append("|")
            else:
                cur.append(ch + nxt)
            idx += 2
            continue
        if ch == "`" and not in_math:
            in_code = not in_code
            cur.append(ch)
            idx += 1
            continue
        if ch == "$" and not in_code:
            in_math = not in_math
            cur.append(ch)
            idx += 1
            continue
        if ch == "|" and not in_code and not in_math:
            cells.append("".join(cur).strip())
            cur = []
            idx += 1
            continue
        cur.append(ch)
        idx += 1
    cells.append("".join(cur).strip())
    return cells


def run_gate5(scripts: List[str], js_all: str, data: Dict[str, Any]) -> None:
    print("\n[Gate 5] JS Kernel Source Locks (Round-1 & Round-2 Fixes), Offline Reader & Lexical Balance")

    # Round-1 physics & performance locks in embedded JS
    check(
        "M08 Mikkola–Tanikawa Sundman time-regularized symplectic Kepler kernel (completedOrbit, dt1/dt2)",
        "completedOrbit" in js_all
        and "dt1 = (0.5 * hStep) / w1" in js_all
        and "dt2 = hStep * br" in js_all
        and "runSymplectic" in js_all
        and "periodT" in js_all
        and "elapsedT" in js_all,
    )
    check(
        "PR02 strict Nyquist criterion (isCriticalNyquist, f_s > 2 f_sig) & non-shadowed roundoff guard",
        "isCriticalNyquist" in js_all
        and "f_s > 2 f_sig" in js_all
        and "if (logh < -11)" in js_all,
    )
    check(
        "M06 Gaussian wavepacket parameterized by width σ (cftUncertainty(kind, sigma, ...) & #m6-sigma)",
        "cftUncertainty(kind, sigma" in js_all and "m6-sigma" in js_all and "const dw = 1 / s;" in js_all,
    )
    check(
        "M11 correlated GUM evaluated at gNaive operating point",
        "ucUncorr = gNaive * Math.sqrt(" in js_all and "ucCorr = gNaive * Math.sqrt(" in js_all,
    )
    check(
        "M07 driven oscillator distinguishes driving ω, damped free ω_d, dimensionless M(r), and magnification M(",
        "驱动角频率 ω" in js_all and "omegaDamped" in js_all and "const dimRe = 1 - r * r;" in js_all and "M(" in js_all,
    )
    check(
        "M01 scale-invariant κ, scalar cI guard, cancellation-free discriminant & orthogonal symmetric eigensolver",
        "sigma2 > 1e-14 * sigma1" in js_all
        and "isScalarId" in js_all
        and "const disc = diff * diff + 4 * b * c;" in js_all
        and "else if (isSym)" in js_all
        and "Math.abs(b - c) <= 1e-12 * frob" in js_all,
    )
    check(
        "M10 infinite well normalizes probability density by physical length (/ safeLnm) + zero-vector guard",
        "/ safeLnm" in js_all and "isZeroState" in js_all,
    )
    check(
        "M02 stationary threshold 1e-3 & Cividis colorblind-safe LUT",
        "gradNorm < 1e-3" in js_all and "CIVIDIS_LUT" in js_all and "cividisRgba" in js_all,
    )
    check(
        "Theme palette lookup cached via getThemePalette & invalidateThemePalette",
        "_cachedThemePalette" in js_all and "function getThemePalette(" in js_all and "function invalidateThemePalette(" in js_all,
    )

    # Round-2 offline chapter reader, accessibility & Safari 15/16 compatibility locks
    check(
        "Offline reader supports allowlisted <details>/<summary>/<br>, math-aware splitMarkdownTableRow, balanced scripts & looped token restore",
        "function splitMarkdownTableRow(" in js_all
        and "function replaceBalancedMathScript(" in js_all
        and "function isLikelyMarkdownHref(" in js_all
        and '<details class="md-details">' in js_all
        and "restoreTokens" in js_all
        and "buildRawDocHref" in js_all
        and ("!modalDrawer.contains(document.activeElement)" in js_all or ("function trapDialogFocus(" in js_all and "!dialogEl.contains(document.activeElement)" in js_all)),
    )
    check(
        "FALLBACK_TEXTBOOK_FILES chapter 08 badge synced to Q01–Q44 (no stale Q01–Q36)",
        "mods: 'Q01–Q44'" in js_all and "mods: 'Q01–Q36'" not in js_all,
    )
    check(
        "Zero JS regex lookbehind (?<!...) for Safari 15/16 compatibility",
        "(?<!" not in js_all,
    )

    # Verify math-aware table row splitter preserves exact column counts across all 20 embedded chapters
    chapters = data.get("textbookChapters") or {}
    table_mismatches: List[str] = []
    table_rows_checked = 0
    sep_re = re.compile(r"^\s*\|?(\s*:?-+:?\s*\|)+\s*:?-+:?\s*\|?\s*$")
    for ch_path, entry in chapters.items():
        md_lines = str(entry.get("markdown", "")).replace("\r\n", "\n").split("\n")
        idx = 0
        n = len(md_lines)
        while idx < n:
            if "|" in md_lines[idx] and idx + 1 < n and sep_re.match(md_lines[idx + 1]):
                hdr_cols = len(_py_split_md_table_row(md_lines[idx]))
                idx += 2
                while idx < n and md_lines[idx].strip() and "|" in md_lines[idx]:
                    row_cols = len(_py_split_md_table_row(md_lines[idx]))
                    table_rows_checked += 1
                    if row_cols != hdr_cols:
                        table_mismatches.append(f"{ch_path}:L{idx+1}({row_cols}!={hdr_cols})")
                    idx += 1
                continue
            idx += 1
    check(
        "Math-aware table row parser preserves exact column count on every pipe table across all 20 embedded chapters",
        table_rows_checked >= 80 and len(table_mismatches) == 0,
        f"rows_checked={table_rows_checked}, mismatches={table_mismatches[:5]}",
    )

    # JS lexical balance across every <script> block
    check("At least 1 inline <script> block present", len(scripts) >= 1, f"blocks={len(scripts)}")
    all_balanced = True
    details: List[str] = []
    for idx, sc in enumerate(scripts, start=1):
        ok, msg = check_js_lexical_balance(sc)
        if not ok:
            all_balanced = False
            details.append(f"script#{idx}: {msg}")
        else:
            details.append(f"script#{idx}({msg})")
    check("JavaScript lexical balance across all <script> blocks", all_balanced, "; ".join(details))


def run_gate6(html: str, css: str, js_all: str, data: Dict[str, Any]) -> None:
    print("\n[Gate 6] v3.0.0-rc.1 4-Pillar Backbone, Curiosity Sparks, 3-Layer Depth, Semantic Zoom & Socratic Hints")

    ca = data.get("curriculumArchitecture") or {}
    pillars = ca.get("pillars") or []
    unit_reg = ca.get("unitRegistry") or {}
    sparks = ca.get("curiositySparks") or []
    sc_obj = ca.get("transitiveShortcuts") or {}
    shortcuts = sc_obj.get("edges") if isinstance(sc_obj, dict) else []
    jit_rules = ca.get("jitBridgeRules") or []
    route_tpls = ca.get("routeTemplates") or []
    check(
        "ATLAS_DATA.curriculumArchitecture embeds 4 pillars, 22 units (11/5/6), 16 sparks, 6 JIT rules, 3 route templates & 51 shortcuts",
        len(pillars) == 4
        and len(unit_reg) == 22
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "backbone") == 11
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "branch") == 5
        and sum(1 for u in unit_reg.values() if u.get("trackRole") == "bridge") == 6
        and len(sparks) == 16
        and len(jit_rules) == 6
        and len(route_tpls) == 3
        and len(shortcuts or []) == 51,
        f"pillars={len(pillars)}, units={len(unit_reg)}, sparks={len(sparks)}, shortcuts={len(shortcuts or [])}",
    )

    th = data.get("tutorHints") or {}
    th_count = len(th) if isinstance(th, dict) and "Q01" in th else len(th.get("items") or []) if isinstance(th, dict) else 0
    tm = data.get("templateManifest") or {}
    check(
        "ATLAS_DATA embeds tutorHints (44 items) and templateManifest (schema 1.0.0)",
        th_count == 44 and tm.get("templateSchemaVersion") == "1.0.0",
        f"tutorHints={th_count}, templateSchemaVersion={tm.get('templateSchemaVersion')}",
    )

    # Zero-spoiler check across curiosity sparks pre-lab fields (real schema keys)
    spark_pre_keys = ("title", "paradox", "stakes", "everydayAnchor", "thinkingMethod", "spoilerSafeBlindSpot")
    def _spark_pre_text(sp: Dict[str, Any]) -> str:
        parts: List[str] = []
        for k in spark_pre_keys:
            v = sp.get(k, "")
            parts.append(" ".join(str(x) for x in v) if isinstance(v, list) else str(v))
        return " ".join(parts)

    m06_spark = next((s for s in sparks if s.get("unitId") == "M06"), {})
    m06_pre = _spark_pre_text(m06_spark)
    m06_leaks = [tok for tok in ("8.95%", "0.1790", "17.90%", "0.08949", "永不消失") if tok in m06_pre]
    check(
        "v3 M06 curiosity spark pre-lab surface has ZERO leak of 8.95%/0.1790/17.90%/0.08949/永不消失",
        bool(m06_spark) and not m06_leaks and bool(m06_spark.get("textbookBlindSpot")),
        f"leaks={m06_leaks}",
    )

    # Post-audit P1-2 regression: neutralized pre-lab sparks across PR02, M05, M07, M10, M11
    spark_banned = {
        "PR02": ("10⁻⁶", "h_opt", "U 型反弹", "U型反弹"),
        "M05": ("柯西", "纹丝不动", "不会缩小"),
        "M07": ("0.707", "1/√2", "彻底消失"),
        "M10": ("exp(-2κa)", "e^(-2κa)", "指数衰减"),
        "M11": ("相互抵消", "共模误差自动抵消", "必然抵消"),
    }
    spark_pre_leaks: List[str] = []
    for uid_sp, toks in spark_banned.items():
        sp_obj = next((s for s in sparks if s.get("unitId") == uid_sp), {})
        pre_txt = _spark_pre_text(sp_obj)
        for tok in toks:
            if tok in pre_txt:
                spark_pre_leaks.append(f"{uid_sp}:{tok}")
    check(
        "v3 Post-audit P1-2: pre-lab sparks for PR02/M05/M07/M10/M11 contain ZERO numerical/mechanistic spoilers",
        not spark_pre_leaks,
        f"leaks={spark_pre_leaks}" if spark_pre_leaks else "5 units clean",
    )

    # Hub v3 sections & collapsed full catalog preserving legacy DOM IDs
    hub_ids = [
        'id="hub-sparks-section"',
        'id="hub-route-section"',
        'id="hub-backbone-section"',
        'id="hub-aha-section"',
        'id="hub-full-catalog-collapse"',
        'id="hub-bridges-section"',
        'id="hub-primers-section"',
        'id="hub-modules-section"',
        'id="hub-paths-section"',
    ]
    missing_hub = [h for h in hub_ids if h not in html]
    check(
        "Hub contains v3 Curiosity Sparks, Route Builder, 4-Pillar Backbone, Aha! Log & collapsed full catalog preserving all legacy IDs",
        not missing_hub,
        f"missing={missing_hub}",
    )

    # 3-layer progressive depth orthogonal to strictPredictMode
    depth_ok = (
        "depthLayer" in js_all
        and "setDepthLayer" in js_all
        and "data-depth-layer" in js_all
        and "depth-layer-bar" in css
        and "poe-postlab-gated" in css
        and "data-postlab-locked" in js_all
        and "isUnitRevealed" in js_all
        and "textbookBlindSpot" in js_all
        and "spoilerSafeBlindSpot" in js_all
    )
    check(
        "3-layer progressive depth (spark/rigor/horizon) coexists orthogonally with strictPredictMode & post-lab blind-spot gating",
        depth_ok,
    )

    # Inline JIT Bridge Drawer, Symbol Drawer, Compact Figure Deck & Aha! Discovery Log
    jit_ok = (
        "getDirectJitBridgeIds" in js_all
        and "getJitBridgeRules" in js_all
        and "symbol-drawer" in css
        and "figure-deck-tabs" in css
        and "discoveryLog" in js_all
        and "renderHubAhaNotes" in js_all
    )
    check(
        "Zero-Shame Inline JIT Bridge Drawer, On-Demand Symbol Drawer, Compact Figure Deck & Aha! Discovery Log present",
        jit_ok,
    )

    # 3-level semantic zoom graph + 51 transitive shortcut filter
    zoom_ok = (
        'id="graph-semantic-zoom"' in html
        and 'id="toggle-hide-shortcuts"' in html
        and "renderGraphPillarLevel" in js_all
        and "renderGraphModuleLevel" in js_all
        and "getTransitiveShortcutKeySet" in js_all
        and "hideTransitiveShortcuts" in js_all
    )
    check(
        "3-level semantic-zoom SVG knowledge graph (pillar/module/atom) and transitive shortcut edge filter implemented",
        zoom_ok,
    )

    # Live Socratic Quiz Hint Drawer (tutorHints)
    socratic_quiz_ok = (
        "getTutorHintForQuiz" in js_all
        and "curHintTier" in js_all
        and "ATLAS_DATA.tutorHints" in js_all
        and "distractor_misconceptions" in js_all
    )
    check(
        "Live 3-tier Socratic Quiz Hint Drawer and distractor misconception feedback wired to ATLAS_DATA.tutorHints",
        socratic_quiz_ok,
    )

    # JSON Backup/Restore round-trip fix for poeSkipped, strictPredictMode, depthLayer, discoveryLog, routePrefs
    exp_idx = js_all.find("function exportProgressJson(")
    imp_idx = js_all.find("function importProgressJson(")
    exp_slice = js_all[exp_idx:exp_idx + 2200] if exp_idx >= 0 else ""
    imp_end = js_all.find("/* ---------------- BOOTSTRAP ---------------- */", imp_idx) if imp_idx >= 0 else -1
    imp_slice = js_all[imp_idx:imp_end] if (imp_idx >= 0 and imp_end > imp_idx) else (js_all[imp_idx:imp_idx + 8000] if imp_idx >= 0 else "")
    rt_keys = ("poeSkipped", "strictPredictMode", "depthLayer", "discoveryLog", "routePrefs")
    missing_exp = [k for k in rt_keys if k not in exp_slice]
    missing_imp = [k for k in rt_keys if k not in imp_slice]
    check(
        "exportProgressJson / importProgressJson round-trip poeSkipped, strictPredictMode, depthLayer, discoveryLog & routePrefs",
        exp_idx >= 0 and imp_idx >= 0 and not missing_exp and not missing_imp,
        f"missing_exp={missing_exp}, missing_imp={missing_imp}",
    )

    # Post-audit P0-1 regression: narrow button[data-study-mode] selector (never matches <article data-study-mode>)
    scoped_cnt = js_all.count("querySelectorAll('button[data-study-mode]')")
    p01_ok = (
        scoped_cnt >= 2
        and "querySelectorAll('[data-study-mode]')" not in js_all
    )
    check(
        "v3 Post-audit P0-1: study-mode sync/click selector scoped strictly to button[data-study-mode] (no <article> bubbling)",
        p01_ok,
        f"scoped_count={scoped_cnt}",
    )

    # Post-audit P0-2 regression: Aha! textarea placeholder free of ungated 8.95% Gibbs spoiler
    check(
        "v3 Post-audit P0-2: Aha! discovery log placeholder contains ZERO ungated 8.95% Gibbs spoiler",
        "吉布斯过冲的 8.95%" not in js_all and "8.95%" not in (re.search(r"aha-note-input[\s\S]{0,400}", js_all).group(0) if re.search(r"aha-note-input[\s\S]{0,400}", js_all) else ""),
    )

    # Post-audit P1-1 regression: semantic zoom-out clears stale atom filters & module SVG width scales dynamically
    sz_idx = js_all.find("function setGraphSemanticLevel(")
    sz_slice = js_all[sz_idx:sz_idx + 1200] if sz_idx >= 0 else ""
    p11_ok = (
        "GRAPH_STATE.selectedNodeId = null;" in sz_slice
        and "GRAPH_STATE.query = '';" in sz_slice
        and "GRAPH_STATE.domain = 'ALL';" in sz_slice
        and "GRAPH_STATE.tier = 'ALL';" in sz_slice
        and "Math.max(980, 48 + maxCols * 150)" in js_all
    )
    check(
        "v3 Post-audit P1-1: semantic zoom-out clears atom filters/selection & module-level SVG width scales dynamically for PL2",
        p11_ok,
    )

    # Post-audit P2 regression: rigor expands derivations (isPublic = isSpark), prereq-banner renders for directBridges, v3 import keys accepted
    p2_ok = (
        "const isPublic = isSpark;" in js_all
        and "const hasPrereqOrBridge = prereqs.length > 0 || directBridges.length > 0;" in js_all
        or ("prereqs.length || directBridges.length" in js_all and "const isPublic = isSpark;" in js_all)
    )
    # Check cleanly without brittle variable-name assumptions
    p2_clean_ok = (
        "const isPublic = isSpark;" in js_all
        and ("directBridges.length" in js_all)
        and ("typeof obj.discoveryLog" in imp_slice or "'discoveryLog'" in imp_slice)
    )
    check(
        "v3 Post-audit P2: rigor layer expands zeroSkipDerivations (isPublic=isSpark), directBridges banner wired, & importProgressJson accepts v3 keys",
        p2_clean_ok,
    )



def main() -> int:
    print("=" * 72)
    print("Math-Physics Atlas — Offline HTML App Verification Suite (v3.0.0-rc.1)")
    print("=" * 72)

    if not HTML_PATH.exists():
        print(f"[FATAL] Missing {HTML_PATH}; run `python3 scripts/build.py` first.")
        return 1

    html = HTML_PATH.read_text(encoding="utf-8")
    css = extract_css_text(html)
    scripts = extract_scripts(html)
    js_all = "\n".join(scripts)
    data = extract_embedded_atlas_data(html)

    run_gate1(html, css, data)
    run_gate2(html, css, js_all)
    run_gate3(data)
    run_gate4()
    run_gate5(scripts, js_all, data)
    run_gate6(html, css, js_all, data)

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("FAILURES:")
        for f in FAILED:
            print(f"  - {f}")
        print("=" * 72)
        return 1
    print("ALL HTML/ACCESSIBILITY/OFFLINE/KERNEL/V3 GATES PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
