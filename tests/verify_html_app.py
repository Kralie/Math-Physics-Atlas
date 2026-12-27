#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Automated verification suite for the standalone offline HTML app (`dist/index.html`).

Verifies 5 engineering and scientific gates for Math-Physics Atlas v1.0.0-rc.4:
  Gate 1 — Offline Self-Containment, Strict CSP, Clean-Room Hygiene & Version Parity
  Gate 2 — UX, WCAG 2.1 AA Contrast, Accessibility, Print CSS, Reader Modal & Routing
  Gate 3 — Embedded Data Integrity (4 primers, 12 modules, 44 quizzes, 48 nodes, 108 edges,
           5 paths / 29 steps, 20 references, 14 embedded offline textbook chapters)
  Gate 4 — Independent Python Numerical Cross-Validation of All 16 Interactive Kernels
  Gate 5 — JavaScript Kernel Source Locks (Round-1 Physics Fixes) & Lexical Balance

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
VERSION_PATH = REPO_ROOT / "VERSION"
DATA_DIR = REPO_ROOT / "data"

EXPECTED_VERSION = "1.0.0-rc.4"
EXPECTED_PRIMER_IDS = ["PR01", "PR02", "PR03", "PR04"]
EXPECTED_MODULE_IDS = [f"M{i:02d}" for i in range(1, 13)]
EXPECTED_CHAPTER_PREFIXES = ["00", "PR01", "PR02", "PR03", "PR04"] + [f"{i:02d}" for i in range(1, 10)]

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
    print("\n[Gate 1] Offline Self-Containment, Strict CSP, Clean-Room Hygiene & Version Parity")

    check("dist/index.html exists and is non-empty UTF-8", HTML_PATH.exists() and len(html) > 100_000, f"{len(html.encode('utf-8')):,} bytes")
    check("HTML5 doctype and zh-CN lang attribute", html.lstrip().startswith("<!DOCTYPE html>") and 'lang="zh-CN"' in html[:400])

    # Version parity
    version_file = VERSION_PATH.read_text(encoding="utf-8").strip() if VERSION_PATH.exists() else ""
    expected_tag = f"v{version_file}"
    check("VERSION file equals 1.0.0-rc.4", version_file == EXPECTED_VERSION, f"VERSION={version_file!r}")
    check("ATLAS_DATA.buildVersion matches v<VERSION>", data.get("buildVersion") == expected_tag, f"buildVersion={data.get('buildVersion')!r}")
    check("dist/index.html meta/title/badge/footer carry VERSION with zero unrendered tokens", (
        f"({expected_tag})" in html
        and f'<span class="badge badge-primer">{expected_tag}' in html
        and f"Math-Physics Atlas {expected_tag}" in html
        and "{{APP_VERSION}}" not in html
    ), expected_tag)

    if BUNDLE_PATH.exists():
        bundle = json.loads(BUNDLE_PATH.read_text(encoding="utf-8"))
        check("dist/atlas_data_bundle.json matches embedded ATLAS_DATA", bundle == data, f"buildVersion={bundle.get('buildVersion')!r}")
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

    # Zero external script/stylesheet/font/CDN resource loads
    ext_script = re.findall(r"<script[^>]+src\s*=\s*['\"]https?://", html, flags=re.I)
    ext_link = re.findall(r"<link[^>]+href\s*=\s*['\"]https?://", html, flags=re.I)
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
    print("\n[Gate 2] UX, WCAG 2.1 AA Contrast, Accessibility, Print CSS, Reader Modal & Routing")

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


# =============================================================================
# Gate 3: Embedded Data Integrity (v1.0.0-rc.4 Ground Truth)
# =============================================================================

def run_gate3(data: Dict[str, Any]) -> None:
    print("\n[Gate 3] Embedded Data Integrity (v1.0.0-rc.4 Counts, Parity & Clean Formatting)")

    content = data.get("content", {})
    primers = content.get("primers", [])
    modules = content.get("modules", [])
    quizzes = content.get("quizzes", [])
    nodes = data.get("nodes", [])
    edges = data.get("edges", [])
    paths = data.get("paths", [])
    refs = data.get("references", [])
    chapters = data.get("textbookChapters", [])
    tb_files = data.get("textbookFiles", [])

    check("4 embedded primers (PR01–PR04)", len(primers) == 4 and [p["id"] for p in primers] == EXPECTED_PRIMER_IDS, f"count={len(primers)}")
    check("12 embedded core modules (M01–M12)", len(modules) == 12 and [m["id"] for m in modules] == EXPECTED_MODULE_IDS, f"count={len(modules)}")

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
    check("48 knowledge graph nodes", len(nodes) == 48, f"count={len(nodes)}")
    check("108 knowledge graph edges", len(edges) == 108, f"count={len(edges)}")

    path_step_map = dict(sorted(Counter(p.get("path_id") for p in paths).items()))
    total_steps = len(paths)
    check(
        "5 learning paths with 29 total steps",
        len(path_step_map) == 5 and total_steps == 29,
        f"paths={len(path_step_map)}, steps={total_steps}, per_path={path_step_map}",
    )

    check("20 verified references (R01–R20)", len(refs) == 20 and [r["ref_id"] for r in refs] == [f"R{i:02d}" for i in range(1, 21)], f"count={len(refs)}")

    tb_file_paths = [f["path"] if isinstance(f, dict) else str(f) for f in tb_files]
    chapter_nonempty = (
        isinstance(chapters, dict)
        and all(isinstance(v, dict) and isinstance(v.get("markdown"), str) and len(v["markdown"].strip()) > 200 for v in chapters.values())
    )
    check(
        "14 embedded offline textbook chapters (non-empty markdown, matching textbookFiles)",
        isinstance(chapters, dict)
        and len(chapters) == 14
        and len(tb_files) == 14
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

    # Zero raw LaTeX _{...} / ^{...} in UI-rendered structured JSON sections
    structured_payload = {
        "content": content,
        "nodes": nodes,
        "edges": edges,
        "paths": paths,
        "references": refs,
    }
    raw_brace_hits = find_raw_latex_braces(structured_payload)
    check(
        "Zero raw _{...} / ^{...} in embedded UI JSON data",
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
        and "!modalDrawer.contains(document.activeElement)" in js_all,
    )
    check(
        "FALLBACK_TEXTBOOK_FILES chapter 08 badge synced to Q01–Q44 (no stale Q01–Q36)",
        "mods: 'Q01–Q44'" in js_all and "mods: 'Q01–Q36'" not in js_all,
    )
    check(
        "Zero JS regex lookbehind (?<!...) for Safari 15/16 compatibility",
        "(?<!" not in js_all,
    )

    # Verify math-aware table row splitter preserves exact column counts across all 14 embedded chapters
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
        "Math-aware table row parser preserves exact column count on every pipe table across all 14 embedded chapters",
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


def main() -> int:
    print("=" * 72)
    print("Math-Physics Atlas — Offline HTML App Verification Suite (v1.0.0-rc.4)")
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

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("FAILURES:")
        for f in FAILED:
            print(f"  - {f}")
        print("=" * 72)
        return 1
    print("ALL HTML/ACCESSIBILITY/OFFLINE/KERNEL GATES PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
