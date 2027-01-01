#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Clean-room public noncommercial release hygiene, governance, media provenance, link integrity, serve security & archive audit.

Zero third-party dependencies (Python 3.9+ standard library only) and cross-platform safe
(Windows, macOS, Linux). Verifies:
  Check 1 — Clean-Room Public Noncommercial Hygiene (no OS home paths, secrets, private emails,
            placeholder repository slugs, CDNs, light-dark, draft Lab/screen labels,
            __pycache__ / *.pyc artifacts, or data-layer script tags; SPDX code headers)
  Check 2 — Legal, Packaging, Version & Governance Integrity (complete official verbatim
            PolyForm-Noncommercial-1.0.0.txt and CC-BY-NC-SA-4.0.txt legal texts, absence of
            superseded MIT.txt/CC-BY-4.0.txt, LICENSE, NOTICE, CITATION.cff, VERSION == 3.0.0-rc.1,
            CHANGELOG.md, .gitattributes, PEP 639 pyproject.toml 3.0.0rc1 without OSI classifiers,
            Kralie/Math-Physics-Atlas maintainer metadata, Contributor Covenant v2.1 CC-BY-4.0
            preservation in CODE_OF_CONDUCT.md, ARCHITECTURE.md, READMEs, dist/index.html version parity,
            SOURCES_AND_LICENSES.md <-> data/verified_references.csv parity, and STRICT 51-asset
            data/media_manifest.json disk/size/SHA-256/third-party license/provenance verification)
  Check 3 — Markdown Link Integrity & Compiled Textbook Hygiene (0 broken internal links
            in source docs and dist/textbook_compiled.md; 0 duplicate TOC prefixes)
  Check 4 — Deterministic Build Check (`scripts/build.py --check`)
  Check 5 — Live Local Preview Server Security & UTF-8 Charset Audit (`scripts/serve.py`)
  Check 6 — Byte-for-Byte Release Archive & Permission Verification (when archives exist
            in `./releases/` or `../releases/`, or enforced via `--require-archives`)

Usage:
  python3 -u tests/verify_release_hygiene.py
  python3 -u tests/verify_release_hygiene.py --require-archives
"""

from __future__ import annotations

import argparse
import csv
import hashlib
import http.client
import json
import os
import re
import subprocess
import sys
import tarfile
import tempfile
import time
import urllib.parse
import zipfile
from pathlib import Path
from typing import Dict, List, Optional, Set, Tuple

REPO_ROOT = Path(__file__).resolve().parent.parent
EXPECTED_VERSION = "3.0.0-rc.1"
EXPECTED_REPO_SLUG = "Kralie/Math-Physics-Atlas"
EXPECTED_REPO_URL = f"https://github.com/{EXPECTED_REPO_SLUG}"
EXPECTED_MAINTAINER = "Kralie"

# Text extensions scanned by generic clean-room hygiene rules
TEXT_EXTENSIONS = {
    ".md", ".txt", ".py", ".html", ".htm", ".css", ".js", ".mjs",
    ".json", ".csv", ".yml", ".yaml", ".toml", ".cff", ".svg",
    ".tmpl", ".ini", ".cfg",
}
TEXT_FILENAMES = {
    "LICENSE", "NOTICE", "VERSION", "Makefile",
    ".gitattributes", ".gitignore", ".editorconfig",
}

# Directories/files excluded from repository working tree scans and deterministic archives
EXCLUDED_DIRS = {
    ".git", "__pycache__", ".pytest_cache", ".mypy_cache", ".ruff_cache",
    ".venv", "venv", "node_modules", "releases", ".tox", "dist_tmp",
}
EXCLUDED_FILES = {".DS_Store", "Thumbs.db"}
EXCLUDED_SUFFIXES = {".pyc", ".pyo", ".swp", ".tmp"}

PASSED: List[str] = []
FAILED: List[str] = []


def check(name: str, condition: bool, detail: str = "") -> None:
    if condition:
        PASSED.append(name)
        print(f"  [PASS] {name}" + (f" ({detail})" if detail else ""))
    else:
        FAILED.append(f"{name}: {detail}")
        print(f"  [FAIL] {name}" + (f" -> {detail}" if detail else ""))


def sha256_bytes(payload: bytes) -> str:
    return hashlib.sha256(payload).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def semver_to_pep440(ver: str) -> str:
    """Convert SemVer pre-release (e.g. 1.0.0-rc.4) into canonical PEP 440 (1.0.0rc4)."""
    m = re.match(r"^(\d+\.\d+\.\d+)-rc\.(\d+)$", ver)
    if m:
        return f"{m.group(1)}rc{m.group(2)}"
    m_a = re.match(r"^(\d+\.\d+\.\d+)-alpha\.(\d+)$", ver)
    if m_a:
        return f"{m_a.group(1)}a{m_a.group(2)}"
    m_b = re.match(r"^(\d+\.\d+\.\d+)-beta\.(\d+)$", ver)
    if m_b:
        return f"{m_b.group(1)}b{m_b.group(2)}"
    return ver


def iter_repo_files(root: Path) -> List[Path]:
    """Deterministic list of repository files matching clean-room release scope."""
    files: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = sorted(d for d in dirnames if d not in EXCLUDED_DIRS)
        for fname in sorted(filenames):
            if fname in EXCLUDED_FILES:
                continue
            p = Path(dirpath) / fname
            if p.suffix.lower() in EXCLUDED_SUFFIXES:
                continue
            files.append(p)
    files.sort(key=lambda p: p.relative_to(root).as_posix())
    return files


def is_text_file(path: Path) -> bool:
    return path.suffix.lower() in TEXT_EXTENSIONS or path.name in TEXT_FILENAMES


def strip_fenced_code_blocks(md_text: str) -> str:
    """Remove fenced ```...``` blocks while preserving line structure for link scanning."""
    out_lines: List[str] = []
    in_fence = False
    fence_char = ""
    for line in md_text.splitlines():
        m = re.match(r"^\s*(`{3,}|~{3,})", line)
        if m:
            tok = m.group(1)[0]
            if not in_fence:
                in_fence = True
                fence_char = tok
                out_lines.append("")
                continue
            if tok == fence_char:
                in_fence = False
                fence_char = ""
                out_lines.append("")
                continue
        out_lines.append("" if in_fence else line)
    return "\n".join(out_lines)


def slugify_heading_github(heading: str) -> str:
    """Approximate GitHub Markdown heading anchor slug (supports CJK & ASCII)."""
    s = heading.strip().lower()
    s = re.sub(r"`([^`]*)`", r"\1", s)
    s = re.sub(r"[^\w\u4e00-\u9fff\s-]", "", s)
    s = re.sub(r"\s+", "-", s)
    return s


def extract_markdown_anchors(md_text: str) -> Set[str]:
    anchors: Set[str] = set()
    for m in re.finditer(r'<a\s+[^>]*id=["\']([^"\']+)["\']', md_text, flags=re.I):
        anchors.add(m.group(1).strip())
    counts: Dict[str, int] = {}
    cleaned = strip_fenced_code_blocks(md_text)
    for line in cleaned.splitlines():
        hm = re.match(r"^\s*#{1,6}\s+(.+?)\s*#*$", line)
        if hm:
            base = slugify_heading_github(hm.group(1))
            if not base:
                continue
            idx = counts.get(base, 0)
            counts[base] = idx + 1
            anchors.add(base if idx == 0 else f"{base}-{idx}")
    return anchors


# =============================================================================
# Check 1: Clean-Room Public Noncommercial Hygiene
# =============================================================================

def run_check1(repo_files: List[Path]) -> None:
    print("\n[Check 1] Clean-Room Public Noncommercial Hygiene & Artifact Cleanliness")

    # Zero __pycache__, *.pyc, *.pyo, .DS_Store in repository tree
    cache_junk: List[str] = []
    for dirpath, dirnames, filenames in os.walk(REPO_ROOT):
        if ".git" in dirnames:
            dirnames.remove(".git")
        if "releases" in dirnames:
            dirnames.remove("releases")
        for d in dirnames:
            if d == "__pycache__":
                cache_junk.append((Path(dirpath) / d).relative_to(REPO_ROOT).as_posix())
        for fn in filenames:
            if fn.endswith((".pyc", ".pyo")) or fn in (".DS_Store", "Thumbs.db"):
                cache_junk.append((Path(dirpath) / fn).relative_to(REPO_ROOT).as_posix())
    check(
        "Zero __pycache__, *.pyc, *.pyo, or OS junk files in repo tree",
        len(cache_junk) == 0,
        f"found={cache_junk[:5]}" if cache_junk else "clean",
    )

    # Generic secret / personal path / email / placeholder / CDN / CSS compat / draft-label scan
    re_posix_home = re.compile(r"(?<![A-Za-z0-9_])/(?:home|Users)/[A-Za-z0-9._-]+/")
    re_win_home = re.compile(r"[A-Za-z]:\\Users\\[A-Za-z0-9._-]+\\")
    re_secret = re.compile(
        r"-----BEGIN (?:RSA |EC |OPENSSH |DSA )?PRIVATE KEY-----"
        r"|ghp_[A-Za-z0-9]{20,}"
        r"|github_pat_[A-Za-z0-9_]{20,}"
        r"|AKIA[0-9A-Z]{16}"
        r"|AIza[0-9A-Za-z_-]{35}"
        r"|sk-[A-Za-z0-9]{24,}"
    )
    re_email = re.compile(r"(?<![A-Za-z0-9._%+-])[A-Za-z0-9._%+-]{1,64}@[A-Za-z0-9.-]{1,253}\.[A-Za-z]{2,}")
    re_placeholder_slug = re.compile(
        r"math-physics-atlas/math-physics-atlas|<owner>/<repo>|your-org/math-physics-atlas",
        flags=re.I,
    )
    re_cdn = re.compile(
        r"(?:fonts\.googleapis\.com|fonts\.gstatic\.com|cdn\.jsdelivr\.net|"
        r"unpkg\.com|cdnjs\.cloudflare\.com|googletagmanager\.com|google-analytics\.com)",
        flags=re.I,
    )
    re_draft_label = re.compile(r"\bLab\s*0\d\b|屏\s*0\d")
    re_data_script = re.compile(r"<\s*(?:script|iframe)\b", flags=re.I)

    posix_hits: List[str] = []
    win_hits: List[str] = []
    secret_hits: List[str] = []
    email_hits: List[str] = []
    placeholder_hits: List[str] = []
    cdn_hits: List[str] = []
    light_dark_hits: List[str] = []
    draft_hits: List[str] = []
    data_injection_hits: List[str] = []
    missing_spdx_code: List[str] = []

    for path in repo_files:
        if not is_text_file(path):
            continue
        rel = path.relative_to(REPO_ROOT).as_posix()
        try:
            text = path.read_text(encoding="utf-8")
        except UnicodeDecodeError as exc:
            check(f"Valid UTF-8 encoding ({rel})", False, str(exc))
            continue

        if re_posix_home.search(text):
            posix_hits.append(rel)
        if re_win_home.search(text):
            win_hits.append(rel)
        if re_secret.search(text):
            secret_hits.append(rel)

        # Zero private/placeholder email addresses anywhere in the repository
        if not rel.startswith("LICENSES/") and re_email.search(text):
            email_hits.append(rel)

        # Zero placeholder GitHub owner/repo slugs anywhere outside test regex definitions
        if rel != "tests/verify_release_hygiene.py" and re_placeholder_slug.search(text):
            placeholder_hits.append(rel)

        # Offline web assets (src/ and dist/) must have zero external CDNs or light-dark()
        if rel.startswith(("src/", "dist/")):
            if re_cdn.search(text):
                cdn_hits.append(rel)
            if "light-dark(" in text:
                light_dark_hits.append(rel)

        # Draft Lab/screen labels must not appear anywhere in content/code/docs
        if not rel.startswith("tests/") and re_draft_label.search(text):
            draft_hits.append(rel)

        # Data layer must not contain raw <script> or <iframe> tags
        if rel.startswith("data/") and re_data_script.search(text):
            data_injection_hits.append(rel)

        # Original code files must carry the PolyForm-Noncommercial-1.0.0 SPDX header
        if (
            rel.startswith(("scripts/", "examples/", "tests/", "src/js/", "src/styles/"))
            and path.suffix.lower() in {".py", ".js", ".css"}
        ):
            head = "\n".join(text.splitlines()[:8])
            if "SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0" not in head:
                missing_spdx_code.append(rel)

    check("Zero hardcoded POSIX home paths across repo", not posix_hits, f"hits={posix_hits[:5]}")
    check("Zero hardcoded Windows user paths across repo", not win_hits, f"hits={win_hits[:5]}")
    check("Zero API keys, tokens, or private keys across repo", not secret_hits, f"hits={secret_hits[:5]}")
    check("Zero private or placeholder email addresses across repo", not email_hits, f"hits={email_hits[:5]}")
    check("Zero placeholder GitHub repository slugs across repo", not placeholder_hits, f"hits={placeholder_hits[:5]}")
    check("Zero external CDN/font/tracker URLs in src/ and dist/", not cdn_hits, f"hits={cdn_hits[:5]}")
    check("Zero light-dark() CSS function in src/ and dist/", not light_dark_hits, f"hits={light_dark_hits[:5]}")
    check("Zero leftover draft Lab 0x / 屏 0x labels", not draft_hits, f"hits={draft_hits[:5]}")
    check("Zero raw <script>/<iframe> tags in data/", not data_injection_hits, f"hits={data_injection_hits[:5]}")
    check(
        "All original code files carry SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0",
        not missing_spdx_code,
        f"missing={missing_spdx_code[:5]}" if missing_spdx_code else "all code files tagged",
    )


# =============================================================================
# Check 2: Legal, Packaging, Version & Governance Integrity
# =============================================================================

def run_check2() -> str:
    print("\n[Check 2] Legal, Packaging, Version, Media Provenance & Governance Integrity")

    required_files = [
        "VERSION",
        ".gitattributes",
        "LICENSE",
        "NOTICE",
        "LICENSES/PolyForm-Noncommercial-1.0.0.txt",
        "LICENSES/CC-BY-NC-SA-4.0.txt",
        "SOURCES_AND_LICENSES.md",
        "CITATION.cff",
        "pyproject.toml",
        "README.md",
        "README.en.md",
        "CHANGELOG.md",
        "CONTRIBUTING.md",
        "CODE_OF_CONDUCT.md",
        "SECURITY.md",
        "Makefile",
        "requirements-dev.txt",
        "data/atlas_content.json",
        "data/bridge_courses.json",
        "data/lesson_guides.json",
        "data/media_manifest.json",
        "data/tutor_hints.json",
        "textbook/bridges/B01_向量点积与矩阵乘法入门.md",
        "textbook/bridges/B02_极限导数定积分与偏导数入门.md",
        "textbook/bridges/B03_虚数复平面与欧拉公式入门.md",
        "textbook/bridges/B04_随机变量期望方差与贝叶斯入门.md",
        "textbook/bridges/B05_常微分方程与解曲线入门.md",
        "textbook/bridges/B06_简谐波相量势能与场入门.md",
        "schemas/tutor_hints.schema.json",
        "schemas/agent_catalog.schema.json",
        "schemas/tool_io.schema.json",
        "skills/math-physics-tutor/SKILL.md",
        "skills/math-physics-tutor/references/tool_reference.md",
        "template_manifest.json",
        "data/curriculum_architecture.json",
        "schemas/template_manifest.schema.json",
        "schemas/curriculum_architecture.schema.json",
        "docs/ARCHITECTURE.md",
        "docs/TEMPLATE_ARCHITECTURE.md",
        "docs/VERIFICATION.md",
        "docs/AUDIT_REPORT.md",
        "docs/DEEP_REVIEW_V3_REPORT.md",
        "docs/AGENT_GUIDE.md",
        "scripts/build.py",
        "scripts/serve.py",
        "scripts/export_release.py",
        "scripts/atlas_core.py",
        "scripts/atlas_cli.py",
        "scripts/atlas_mcp.py",
        "examples/05_agent_socratic_tutoring_demo.py",
        "tests/verify_agent_interfaces.py",
        "tests/verify_template_contract.py",
        "dist/index.html",
        "dist/atlas_data_bundle.json",
        "dist/textbook_compiled.md",
        "dist/agent_catalog.json",
        "dist/llms.txt",
    ]
    missing_req = [f for f in required_files if not (REPO_ROOT / f).exists()]
    check("All required governance, legal, v2/v3 bridge/media/template, agent, script, and dist files exist", not missing_req, f"missing={missing_req}" if missing_req else f"{len(required_files)} files present")

    # Superseded OSI/permissive license texts must be absent from LICENSES/
    superseded_present = [
        f for f in ("LICENSES/MIT.txt", "LICENSES/CC-BY-4.0.txt")
        if (REPO_ROOT / f).exists()
    ]
    check(
        "Superseded LICENSES/MIT.txt and LICENSES/CC-BY-4.0.txt are absent",
        not superseded_present,
        f"found={superseded_present}" if superseded_present else "removed cleanly",
    )

    # VERSION
    ver = (REPO_ROOT / "VERSION").read_text(encoding="utf-8").strip()
    check(f"VERSION is valid SemVer and matches {EXPECTED_VERSION}", ver == EXPECTED_VERSION, f"VERSION={ver!r}")

    # LICENSES/PolyForm-Noncommercial-1.0.0.txt — complete verbatim official legal text
    pf_path = REPO_ROOT / "LICENSES" / "PolyForm-Noncommercial-1.0.0.txt"
    pf_bytes = pf_path.stat().st_size
    pf_text = pf_path.read_text(encoding="utf-8")
    check(
        "LICENSES/PolyForm-Noncommercial-1.0.0.txt is complete verbatim official legal text (>= 4,000 bytes)",
        pf_bytes >= 4_000
        and "PolyForm Noncommercial License 1.0.0" in pf_text
        and "https://polyformproject.org/licenses/noncommercial/1.0.0" in pf_text
        and "Noncommercial Purposes" in pf_text,
        f"{pf_bytes:,} bytes",
    )

    # LICENSES/CC-BY-NC-SA-4.0.txt — complete verbatim official legal text
    cc_path = REPO_ROOT / "LICENSES" / "CC-BY-NC-SA-4.0.txt"
    cc_bytes = cc_path.stat().st_size
    cc_text = cc_path.read_text(encoding="utf-8")
    check(
        "LICENSES/CC-BY-NC-SA-4.0.txt is complete verbatim official legal text (>= 19,000 bytes)",
        cc_bytes >= 19_000
        and "Attribution-NonCommercial-ShareAlike 4.0 International" in cc_text
        and "Creative Commons Corporation" in cc_text
        and "NonCommercial" in cc_text
        and "ShareAlike" in cc_text
        and "Not a substitute" not in cc_text,
        f"{cc_bytes:,} bytes",
    )

    # LICENSE & NOTICE
    lic_text = (REPO_ROOT / "LICENSE").read_text(encoding="utf-8")
    check(
        "LICENSE documents PolyForm-Noncommercial-1.0.0 + CC-BY-NC-SA-4.0, non-OSI status, Kralie, and CC-BY-4.0 boundary",
        "LICENSES/PolyForm-Noncommercial-1.0.0.txt" in lic_text
        and "LICENSES/CC-BY-NC-SA-4.0.txt" in lic_text
        and EXPECTED_MAINTAINER in lic_text
        and "OSI" in lic_text
        and "CC-BY-4.0" in lic_text,
    )
    check(
        "LICENSE explicitly documents v2 original content paths (textbook/bridges/, assets/diagrams/) and assets/media/* third-party Wikimedia Commons assets (never relicensed)",
        "textbook/bridges/" in lic_text
        and "assets/diagrams/" in lic_text
        and "assets/media/" in lic_text
        and "Wikimedia Commons" in lic_text
        and "never relicensed" in lic_text.lower()
        and "data/bridge_courses.json" in lic_text
        and "data/lesson_guides.json" in lic_text
        and "data/media_manifest.json" in lic_text,
    )
    notice_text = (REPO_ROOT / "NOTICE").read_text(encoding="utf-8")
    check(
        "NOTICE documents clean-room provenance, non-OSI notice, Kralie/Math-Physics-Atlas, Wikimedia Commons third-party assets, external ref boundary, and VERSION",
        "External bibliographic link only (not redistributed)" in notice_text
        and EXPECTED_REPO_URL in notice_text
        and EXPECTED_MAINTAINER in notice_text
        and "PolyForm-Noncommercial-1.0.0" in notice_text
        and "CC-BY-NC-SA-4.0" in notice_text
        and "Wikimedia Commons" in notice_text
        and ver in notice_text,
    )

    # CITATION.cff
    cff_text = (REPO_ROOT / "CITATION.cff").read_text(encoding="utf-8")
    check(
        "CITATION.cff matches VERSION, Kralie/Math-Physics-Atlas, and dual noncommercial SPDX licenses",
        "cff-version: 1.2.0" in cff_text
        and f'version: "{ver}"' in cff_text
        and EXPECTED_REPO_URL in cff_text
        and EXPECTED_MAINTAINER in cff_text
        and "PolyForm-Noncommercial-1.0.0" in cff_text
        and "CC-BY-NC-SA-4.0" in cff_text,
    )

    # CHANGELOG.md & dist/index.html version parity
    changelog_text = (REPO_ROOT / "CHANGELOG.md").read_text(encoding="utf-8")
    check(
        f"CHANGELOG.md contains release entry for {ver}",
        f"[{ver}]" in changelog_text or f"v{ver}" in changelog_text,
        f"version={ver}",
    )
    dist_html_path = REPO_ROOT / "dist" / "index.html"
    dist_html_text = dist_html_path.read_text(encoding="utf-8") if dist_html_path.exists() else ""
    check(
        f"dist/index.html carries v{ver} build version",
        f"v{ver}" in dist_html_text and "{{APP_VERSION}}" not in dist_html_text,
        f"expected=v{ver}",
    )

    # .gitattributes
    ga_text = (REPO_ROOT / ".gitattributes").read_text(encoding="utf-8")
    check(
        ".gitattributes enforces LF line endings and binary archive attributes",
        "eol=lf" in ga_text and "*.tar.gz binary" in ga_text and "*.zip binary" in ga_text,
    )

    # pyproject.toml (PEP 639 noncommercial license, no broken [build-system], no OSI classifier, PEP 440 version parity)
    pyp_text = (REPO_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    expected_pep440 = semver_to_pep440(ver)
    has_pep639_lic = bool(
        re.search(
            r'^\s*license\s*=\s*"PolyForm-Noncommercial-1\.0\.0 AND CC-BY-NC-SA-4\.0"\s*(?:#.*)?$',
            pyp_text,
            flags=re.M,
        )
    )
    has_build_sys = bool(re.search(r"^\s*\[build-system\]", pyp_text, flags=re.M))
    has_pep440_ver = bool(re.search(rf'^\s*version\s*=\s*"{re.escape(expected_pep440)}"\s*(?:#.*)?$', pyp_text, flags=re.M))
    has_zero_deps = bool(re.search(r"^\s*dependencies\s*=\s*\[\s*\]\s*(?:#.*)?$", pyp_text, flags=re.M))
    has_osi_classifier = "OSI Approved" in pyp_text
    has_kralie_url = EXPECTED_REPO_URL in pyp_text and EXPECTED_MAINTAINER in pyp_text
    check(
        "pyproject.toml uses PEP 639 noncommercial license, zero [build-system], zero OSI classifiers, Kralie URL, and PEP 440 parity",
        has_pep639_lic and (not has_build_sys) and has_pep440_ver and has_zero_deps and (not has_osi_classifier) and has_kralie_url,
        f"expected_pep440={expected_pep440!r}, pep639={has_pep639_lic}, build_system={has_build_sys}, osi_classifier={has_osi_classifier}",
    )

    # Governance & third-party license preservation
    coc_text = (REPO_ROOT / "CODE_OF_CONDUCT.md").read_text(encoding="utf-8")
    check(
        "CODE_OF_CONDUCT.md preserves Contributor Covenant v2.1 CC-BY-4.0 attribution and avoids 'marked confidential'",
        "marked confidential" not in coc_text.lower()
        and "Contributor Covenant" in coc_text
        and "Coraline Ada Ehmke" in coc_text
        and "CC-BY-4.0" in coc_text
        and EXPECTED_REPO_URL in coc_text,
    )

    sec_text = (REPO_ROOT / "SECURITY.md").read_text(encoding="utf-8")
    check(
        "SECURITY.md points confidential reports to Kralie/Math-Physics-Atlas GitHub Security Advisories",
        f"{EXPECTED_REPO_URL}/security/advisories/new" in sec_text,
    )

    arch_text = (REPO_ROOT / "docs" / "ARCHITECTURE.md").read_text(encoding="utf-8")
    check(
        'docs/ARCHITECTURE.md does NOT contain bare "%% caption:"',
        "%% caption:" not in arch_text,
    )

    readme_zh = (REPO_ROOT / "README.md").read_text(encoding="utf-8")
    readme_en = (REPO_ROOT / "README.en.md").read_text(encoding="utf-8")
    osi_misclaim_re = re.compile(
        r"(?:is\s+an?\s+OSI[\s-]approved|OSI[\s-]Open[\s-]Source\s+project|本项目(?:为|属于|是)\s*OSI\s*开源)",
        flags=re.I,
    )
    check(
        f"README.md and README.en.md match VERSION {ver}, Kralie/Math-Physics-Atlas, PolyForm-Noncommercial-1.0.0, CC-BY-NC-SA-4.0, and non-OSI notice",
        all(tok in readme_zh for tok in (ver, EXPECTED_REPO_URL, "PolyForm-Noncommercial-1.0.0", "PolyForm Noncommercial License 1.0.0", "CC BY-NC-SA 4.0", "OSI"))
        and all(tok in readme_en for tok in (ver, EXPECTED_REPO_URL, "PolyForm-Noncommercial-1.0.0", "PolyForm Noncommercial License 1.0.0", "CC BY-NC-SA 4.0", "OSI", "Language Notice"))
        and not osi_misclaim_re.search(readme_zh)
        and not osi_misclaim_re.search(readme_en),
    )

    # Neither README.md nor README.en.md lists ISO 13528 inside R01-R20 open-reference parentheses
    r_iso_zh = re.search(r"R01[–-]R20[^\n]*ISO\s*13528", readme_zh, flags=re.I)
    r_iso_en = re.search(r"R01[–-]R20[^\n]*ISO\s*13528", readme_en, flags=re.I)
    check(
        "Neither README.md nor README.en.md lists ISO 13528 inside R01–R20 open-reference parentheses",
        r_iso_zh is None and r_iso_en is None,
    )

    # SOURCES_AND_LICENSES.md parity with data/verified_references.csv + path-level noncommercial & third-party inventory
    sal_text = (REPO_ROOT / "SOURCES_AND_LICENSES.md").read_text(encoding="utf-8")
    with (REPO_ROOT / "data" / "verified_references.csv").open(encoding="utf-8-sig", newline="") as f:
        ref_rows = list(csv.DictReader(f))
    missing_ref_ids = [r["ref_id"] for r in ref_rows if r["ref_id"] not in sal_text]
    missing_ref_urls = [r["ref_id"] for r in ref_rows if r["url_or_doi"] not in sal_text]
    check(
        "SOURCES_AND_LICENSES.md matches all 20 refs (IDs and URLs) in data/verified_references.csv",
        len(ref_rows) == 20 and not missing_ref_ids and not missing_ref_urls,
        f"refs={len(ref_rows)}, missing_ids={missing_ref_ids}, missing_urls={missing_ref_urls}",
    )
    check(
        "SOURCES_AND_LICENSES.md inventories path-level PolyForm/CC-BY-NC-SA/third-party licenses, v2 bridges/media, agent assets, VERSION, and .gitattributes",
        all(
            tok in sal_text
            for tok in (
                ver,
                "PolyForm-Noncommercial-1.0.0",
                "CC-BY-NC-SA-4.0",
                "CODE_OF_CONDUCT.md",
                "Coraline Ada Ehmke",
                "data/bridge_courses.json",
                "data/lesson_guides.json",
                "data/media_manifest.json",
                "assets/media/",
                "assets/diagrams/",
                "docs/AUDIT_REPORT.md",
                "docs/AGENT_GUIDE.md",
                "data/tutor_hints.json",
                "schemas/",
                "skills/math-physics-tutor/",
                "atlas_core.py",
                "atlas_cli.py",
                "atlas_mcp.py",
                "dist/agent_catalog.json",
                "dist/llms.txt",
                "VERSION",
                ".gitattributes",
            )
        ),
    )

    # Strict 51-asset data/media_manifest.json disk, size, SHA-256, third-party license, and provenance verification
    manifest_path = REPO_ROOT / "data" / "media_manifest.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    media_items = manifest.get("items", [])
    check(
        "data/media_manifest.json lists exactly 51 visual assets (38 Wikimedia Commons + 13 original SVGs)",
        manifest.get("count") == 51 and len(media_items) == 51,
        f"manifest_count={manifest.get('count')}, items={len(media_items)}",
    )

    missing_media_files: List[str] = []
    size_mismatches: List[str] = []
    sha_mismatches: List[str] = []
    tp_items: List[dict] = []
    orig_items: List[dict] = []
    forbidden_lic_hits: List[str] = []
    unallowed_lic_hits: List[str] = []
    incomplete_tp_meta: List[str] = []
    undocumented_in_sal: List[str] = []

    forbidden_lic_re = re.compile(
        r"(?:^|[\s\-_/])(?:SA|NC|ND|GFDL|GPL|LGPL|AGPL|Fair|Copyrighted)(?:$|[\s\-_/\d.])|All\s+rights\s+reserved",
        flags=re.I,
    )
    allowed_tp_lic_re = re.compile(
        r"^(?:Public domain|CC0(?:\s*1\.0)?|CC[\s\-]BY[\s\-](?:2\.0|2\.5|3\.0|4\.0))$",
        flags=re.I,
    )

    for it in media_items:
        mid = str(it.get("id", "")).strip()
        rel_p = str(it.get("local_path", "")).strip()
        abs_p = REPO_ROOT / rel_p
        if not rel_p or not abs_p.is_file():
            missing_media_files.append(f"{mid}:{rel_p}")
        else:
            actual_size = abs_p.stat().st_size
            if actual_size != it.get("bytes"):
                size_mismatches.append(f"{mid}: disk={actual_size} != manifest={it.get('bytes')}")
            actual_sha = sha256_file(abs_p)
            if actual_sha.lower() != str(it.get("sha256", "")).lower():
                sha_mismatches.append(f"{mid}: disk={actual_sha[:12]} != manifest={str(it.get('sha256', ''))[:12]}")

        if mid not in sal_text or rel_p not in sal_text:
            undocumented_in_sal.append(f"{mid} ({rel_p})")

        if rel_p.startswith("assets/media/") or it.get("source_type") == "wikimedia_commons":
            tp_items.append(it)
            lic = str(it.get("license", "")).strip()
            author = str(it.get("author", "")).strip()
            src_url = str(it.get("source_url", "")).strip()
            if not (author and lic and src_url.startswith(("http://", "https://"))):
                incomplete_tp_meta.append(f"{mid}: author={bool(author)}, lic={bool(lic)}, url={src_url[:30]}")
            if forbidden_lic_re.search(lic):
                forbidden_lic_hits.append(f"{mid}: {lic!r}")
            if not allowed_tp_lic_re.match(lic):
                unallowed_lic_hits.append(f"{mid}: {lic!r}")
        elif rel_p.startswith("assets/diagrams/") or it.get("source_type") == "original_svg":
            orig_items.append(it)

    check(
        "All 51 visual assets in data/media_manifest.json exist on disk with exact byte length and SHA-256 checksum",
        len(media_items) == 51 and not missing_media_files and not size_mismatches and not sha_mismatches,
        f"missing={missing_media_files[:3]}, size_err={size_mismatches[:3]}, sha_err={sha_mismatches[:3]}",
    )
    check(
        "All 38 third-party Wikimedia Commons assets (assets/media/*) satisfy strict PD/CC0/CC-BY license compliance (ZERO SA/NC/ND/GFDL/Fair/GPL/Copyrighted) with complete author/license/source_url",
        len(tp_items) == 38
        and len(orig_items) == 13
        and not forbidden_lic_hits
        and not unallowed_lic_hits
        and not incomplete_tp_meta,
        f"tp={len(tp_items)}, orig={len(orig_items)}, forbidden={forbidden_lic_hits[:3]}, unallowed={unallowed_lic_hits[:3]}, meta={incomplete_tp_meta[:3]}",
    )
    check(
        "All 51 visual assets (assets/media/* and assets/diagrams/*) are explicitly documented in SOURCES_AND_LICENSES.md",
        len(media_items) == 51 and not undocumented_in_sal,
        f"undocumented={undocumented_in_sal[:5]}" if undocumented_in_sal else "51/51 documented",
    )

    return ver


# =============================================================================
# Check 3: Markdown Link Integrity & Compiled Textbook Hygiene
# =============================================================================

def strip_inline_code_and_math(md_text: str) -> str:
    """Strip inline code spans and LaTeX math spans so expressions like F[h*x](ω) are not parsed as links."""
    s = re.sub(r"`[^`\n]+`", "", md_text)
    s = re.sub(r"\$\$.*?\$\$", "", s, flags=re.S)
    s = re.sub(r"(?<!\\)\$[^$\n]+?(?<!\\)\$", "", s)
    return s


def check_markdown_links_in_file(md_path: Path, anchor_cache: Dict[Path, Set[str]]) -> List[str]:
    text = md_path.read_text(encoding="utf-8")
    cleaned = strip_inline_code_and_math(strip_fenced_code_blocks(text))
    broken: List[str] = []

    # Match inline Markdown links [label](target) (excluding images ![...])
    for m in re.finditer(r"(?<!!)\[[^\]]*\]\(([^)\s]+)(?:\s+\"[^\"]*\")?\)", cleaned):
        raw_target = m.group(1).strip()
        if not raw_target or raw_target.startswith(("http://", "https://", "mailto:", "javascript:", "tel:", "data:")):
            continue
        # Ignore mathematical functional notation such as 1_[−4, 4](ω) that lacks path/extension/anchor delimiters
        if (
            not any(ch in raw_target for ch in ("/", ".", "#"))
            and raw_target not in {"LICENSE", "NOTICE", "VERSION", "Makefile"}
        ):
            continue
        if raw_target.startswith("#"):
            anchor = urllib.parse.unquote(raw_target[1:])
            if md_path not in anchor_cache:
                anchor_cache[md_path] = extract_markdown_anchors(text)
            if anchor not in anchor_cache[md_path]:
                broken.append(f"{md_path.relative_to(REPO_ROOT).as_posix()} -> {raw_target} (missing anchor)")
            continue

        file_part, _, frag_part = raw_target.partition("#")
        decoded_file = urllib.parse.unquote(file_part)
        target_path = (md_path.parent / decoded_file).resolve()
        if not target_path.exists():
            broken.append(f"{md_path.relative_to(REPO_ROOT).as_posix()} -> {raw_target} (file not found)")
            continue
        if frag_part and target_path.is_file() and target_path.suffix.lower() == ".md":
            anchor = urllib.parse.unquote(frag_part)
            if target_path not in anchor_cache:
                anchor_cache[target_path] = extract_markdown_anchors(target_path.read_text(encoding="utf-8"))
            if anchor not in anchor_cache[target_path]:
                broken.append(f"{md_path.relative_to(REPO_ROOT).as_posix()} -> {raw_target} (missing target anchor)")
    return broken


def run_check3(repo_files: List[Path]) -> None:
    print("\n[Check 3] Markdown Link Integrity & Compiled Textbook Hygiene")

    anchor_cache: Dict[Path, Set[str]] = {}
    source_md_files = [
        p for p in repo_files
        if p.suffix.lower() == ".md" and p.relative_to(REPO_ROOT).as_posix() != "dist/textbook_compiled.md"
    ]
    source_broken: List[str] = []
    for md in source_md_files:
        source_broken.extend(check_markdown_links_in_file(md, anchor_cache))
    check(
        f"All {len(source_md_files)} source Markdown files have 0 broken internal links",
        len(source_broken) == 0,
        f"broken={source_broken[:5]}" if source_broken else f"0 broken across {len(source_md_files)} files",
    )

    compiled_path = REPO_ROOT / "dist" / "textbook_compiled.md"
    compiled_broken = check_markdown_links_in_file(compiled_path, anchor_cache)
    check(
        "dist/textbook_compiled.md has 0 broken internal links",
        len(compiled_broken) == 0,
        f"broken={compiled_broken[:5]}" if compiled_broken else "0 broken",
    )

    compiled_text = compiled_path.read_text(encoding="utf-8")
    dup_toc = re.findall(r"\[([A-Za-z0-9]+)｜\1(?:\b|｜)", compiled_text)
    check(
        "dist/textbook_compiled.md has 0 duplicate TOC prefixes (e.g. 00｜00, PR01｜PR01)",
        len(dup_toc) == 0,
        f"duplicates={dup_toc[:5]}" if dup_toc else "0 duplicates",
    )


# =============================================================================
# Check 4: Deterministic Build Parity (`scripts/build.py --check`)
# =============================================================================

def run_check4() -> None:
    print("\n[Check 4] Deterministic Build Parity (`scripts/build.py --check`)")

    res = subprocess.run(
        [sys.executable, "-B", str(REPO_ROOT / "scripts" / "build.py"), "--check"],
        cwd=str(REPO_ROOT),
        capture_output=True,
        text=True,
        timeout=60,
    )
    check(
        "scripts/build.py --check exits 0 (byte-for-byte dist/ parity)",
        res.returncode == 0,
        (res.stdout.strip().splitlines()[-1] if res.stdout.strip() else res.stderr.strip()[:160]),
    )


# =============================================================================
# Check 5: Live Local Preview Server Security & UTF-8 Charset (`scripts/serve.py`)
# =============================================================================

def run_check5() -> None:
    print("\n[Check 5] Live Preview Server Security & UTF-8 Audit (`scripts/serve.py --port 0`)")

    proc = subprocess.Popen(
        [sys.executable, "-B", "-u", str(REPO_ROOT / "scripts" / "serve.py"), "--host", "127.0.0.1", "--port", "0"],
        cwd=str(REPO_ROOT),
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
    )
    bound_port: Optional[int] = None
    try:
        deadline = time.monotonic() + 10.0
        assert proc.stdout is not None
        while time.monotonic() < deadline:
            line = proc.stdout.readline()
            if not line:
                if proc.poll() is not None:
                    break
                time.sleep(0.05)
                continue
            m = re.search(r"http://127\.0\.0\.1:(\d+)/", line)
            if m:
                bound_port = int(m.group(1))
                break

        check("serve.py started on ephemeral loopback port (--port 0)", bound_port is not None and bound_port > 0, f"port={bound_port}")
        if bound_port is None:
            return

        def raw_get(raw_path: str) -> Tuple[int, Dict[str, str], int]:
            conn = http.client.HTTPConnection("127.0.0.1", bound_port, timeout=5)
            try:
                conn.request("GET", raw_path)
                resp = conn.getresponse()
                body = resp.read()
                hdrs = {k.lower(): v for k, v in resp.getheaders()}
                return resp.status, hdrs, len(body)
            finally:
                conn.close()

        # Allowed endpoints -> HTTP 200 with charset=utf-8
        tb_url = urllib.parse.quote("/textbook/00_前言与全书符号约定.md", safe="/")
        allowed_cases = [
            ("/", "text/html"),
            (tb_url, "text/plain"),
            ("/data/atlas_content.json", "application/json"),
            ("/dist/agent_catalog.json", "application/json"),
            ("/dist/llms.txt", "text/plain"),
            ("/schemas/agent_catalog.schema.json", "application/json"),
            ("/skills/math-physics-tutor/SKILL.md", "text/plain"),
            ("/examples/01_svd_coupled_oscillator.py", "text/plain"),
            ("/LICENSE", "text/plain"),
            ("/LICENSES/PolyForm-Noncommercial-1.0.0.txt", "text/plain"),
            ("/LICENSES/CC-BY-NC-SA-4.0.txt", "text/plain"),
        ]
        for url_path, expected_mime_prefix in allowed_cases:
            status, hdrs, size = raw_get(url_path)
            ctype = hdrs.get("content-type", "")
            nosniff = hdrs.get("x-content-type-options", "").lower() == "nosniff"
            ok = status == 200 and expected_mime_prefix in ctype.lower() and "charset=utf-8" in ctype.lower() and size > 0 and nosniff
            check(
                f"GET {urllib.parse.unquote(url_path)} -> 200 with charset=utf-8",
                ok,
                f"status={status}, content-type={ctype!r}, bytes={size}",
            )

        # Forbidden traversal / dotfile / protocol-relative / non-allowlisted / directory-listing paths -> HTTP 403
        # Using http.client sends raw un-normalized paths verbatim (unlike urllib)
        forbidden_cases = [
            "/../VERSION",
            "/%2e%2e/VERSION",
            "/.git/config",
            "/scripts/build.py",
            "/scripts/atlas_mcp.py",
            "//evil.example/payload",
            "/textbook/",
            "/data/",
            "/schemas/",
        ]
        for bad_path in forbidden_cases:
            status, _hdrs, _size = raw_get(bad_path)
            check(
                f"GET {bad_path} -> 403 Forbidden",
                status == 403,
                f"status={status}",
            )
    finally:
        # Cross-platform graceful subprocess shutdown (Windows/macOS/Linux)
        if proc.poll() is None:
            proc.terminate()
            try:
                proc.wait(timeout=5)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.wait(timeout=5)


# =============================================================================
# Check 6: Byte-for-Byte Release Archive & Permission Verification
# =============================================================================

def expected_archive_mode(rel_posix: str) -> int:
    return 0o755 if (rel_posix.startswith("scripts/") and rel_posix.endswith(".py")) else 0o644


def find_release_dir(ver: str) -> Optional[Path]:
    tag = f"v{ver}"
    tar_name = f"math-physics-atlas-{tag}.tar.gz"
    for cand in (REPO_ROOT / "releases", REPO_ROOT.parent / "releases"):
        if cand.is_dir() and (cand / tar_name).exists():
            return cand
    return None


def run_check6(ver: str, repo_files: List[Path], require_archives: bool) -> None:
    print("\n[Check 6] Byte-for-Byte Release Archive, SHA256 & Permission Verification")

    rel_dir = find_release_dir(ver)
    if rel_dir is None:
        if require_archives:
            check("Release archives found in ./releases/ or ../releases/", False, f"missing math-physics-atlas-v{ver}.tar.gz")
        else:
            print(f"  [SKIP] No v{ver} release archives found in ./releases/ or ../releases/ yet; run `python3 scripts/export_release.py` to enable archive parity check.")
        return

    tag = f"v{ver}"
    prefix = f"math-physics-atlas-{tag}"
    tar_path = rel_dir / f"{prefix}.tar.gz"
    zip_path = rel_dir / f"{prefix}.zip"
    sums_path = rel_dir / "SHA256SUMS.txt"

    check(
        "Release archive triad exists (.tar.gz, .zip, SHA256SUMS.txt)",
        tar_path.exists() and zip_path.exists() and sums_path.exists(),
        f"dir={rel_dir.name}",
    )
    if not (tar_path.exists() and zip_path.exists() and sums_path.exists()):
        return

    # 1. Verify SHA256SUMS.txt matches .tar.gz and .zip
    recorded_sums: Dict[str, str] = {}
    for line in sums_path.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line:
            continue
        parts = re.split(r"\s+", line, maxsplit=1)
        if len(parts) == 2:
            recorded_sums[parts[1].lstrip("*")] = parts[0].lower()

    tar_sha = sha256_file(tar_path)
    zip_sha = sha256_file(zip_path)
    check(
        "SHA256SUMS.txt matches .tar.gz and .zip digests",
        recorded_sums.get(tar_path.name) == tar_sha and recorded_sums.get(zip_path.name) == zip_sha,
        f"tar={tar_sha[:12]}..., zip={zip_sha[:12]}...",
    )

    # Expected working repo SHA-256 map
    expected_map: Dict[str, str] = {
        p.relative_to(REPO_ROOT).as_posix(): sha256_file(p) for p in repo_files
    }
    expected_set = set(expected_map.keys())

    # 2. Verify .tar.gz member parity, byte-for-byte SHA-256 parity, and deterministic mode bits
    tar_members_map: Dict[str, str] = {}
    tar_bad_modes: List[str] = []
    tar_bad_prefix: List[str] = []
    with tarfile.open(tar_path, "r:gz") as tf:
        for m in tf.getmembers():
            if not m.isfile():
                continue
            if not m.name.startswith(f"{prefix}/"):
                tar_bad_prefix.append(m.name)
                continue
            rel = m.name[len(prefix) + 1 :]
            fobj = tf.extractfile(m)
            assert fobj is not None
            tar_members_map[rel] = sha256_bytes(fobj.read())
            actual_mode = m.mode & 0o777
            exp_mode = expected_archive_mode(rel)
            if actual_mode != exp_mode:
                tar_bad_modes.append(f"{rel}:{oct(actual_mode)}!={oct(exp_mode)}")

    tar_set = set(tar_members_map.keys())
    tar_missing = sorted(expected_set - tar_set)
    tar_extra = sorted(tar_set - expected_set)
    tar_sha_diffs = sorted(k for k in (expected_set & tar_set) if expected_map[k] != tar_members_map[k])
    check(
        f".tar.gz exact member parity ({len(expected_set)} files, 0 missing, 0 extra)",
        not tar_bad_prefix and not tar_missing and not tar_extra,
        f"missing={tar_missing[:3]}, extra={tar_extra[:3]}, bad_prefix={tar_bad_prefix[:3]}",
    )
    check(
        ".tar.gz byte-for-byte SHA-256 parity against working repo tree",
        len(tar_sha_diffs) == 0 and len(tar_members_map) == len(expected_set),
        f"diffs={tar_sha_diffs[:5]}" if tar_sha_diffs else f"{len(tar_members_map)}/{len(expected_set)} matched",
    )
    check(
        ".tar.gz deterministic permission bits (0o755 scripts/*.py, 0o644 elsewhere)",
        len(tar_bad_modes) == 0,
        f"mismatches={tar_bad_modes[:5]}" if tar_bad_modes else "all exact",
    )

    # 3. Verify .zip member parity, byte-for-byte SHA-256 parity, and deterministic mode bits
    zip_members_map: Dict[str, str] = {}
    zip_bad_modes: List[str] = []
    zip_bad_prefix: List[str] = []
    with zipfile.ZipFile(zip_path, "r") as zf:
        for info in zf.infolist():
            if info.is_dir():
                continue
            if not info.filename.startswith(f"{prefix}/"):
                zip_bad_prefix.append(info.filename)
                continue
            rel = info.filename[len(prefix) + 1 :]
            zip_members_map[rel] = sha256_bytes(zf.read(info))
            actual_mode = (info.external_attr >> 16) & 0o777
            exp_mode = expected_archive_mode(rel)
            if actual_mode != exp_mode:
                zip_bad_modes.append(f"{rel}:{oct(actual_mode)}!={oct(exp_mode)}")

    zip_set = set(zip_members_map.keys())
    zip_missing = sorted(expected_set - zip_set)
    zip_extra = sorted(zip_set - expected_set)
    zip_sha_diffs = sorted(k for k in (expected_set & zip_set) if expected_map[k] != zip_members_map[k])
    check(
        f".zip exact member parity ({len(expected_set)} files, 0 missing, 0 extra)",
        not zip_bad_prefix and not zip_missing and not zip_extra,
        f"missing={zip_missing[:3]}, extra={zip_extra[:3]}, bad_prefix={zip_bad_prefix[:3]}",
    )
    check(
        ".zip byte-for-byte SHA-256 parity against working repo tree",
        len(zip_sha_diffs) == 0 and len(zip_members_map) == len(expected_set),
        f"diffs={zip_sha_diffs[:5]}" if zip_sha_diffs else f"{len(zip_members_map)}/{len(expected_set)} matched",
    )
    check(
        ".zip deterministic permission bits (0o755 scripts/*.py, 0o644 elsewhere)",
        len(zip_bad_modes) == 0,
        f"mismatches={zip_bad_modes[:5]}" if zip_bad_modes else "all exact",
    )

    # 4. Unpack .tar.gz into cross-platform TemporaryDirectory and run scripts/build.py --check
    with tempfile.TemporaryDirectory(prefix="mpa_rc_unpack_") as tmpdir:
        tmp_path = Path(tmpdir).resolve()
        with tarfile.open(tar_path, "r:gz") as tf:
            for member in tf.getmembers():
                dest = (tmp_path / member.name).resolve()
                if not dest.is_relative_to(tmp_path):
                    raise RuntimeError(f"Unsafe tar member path: {member.name}")
            if sys.version_info >= (3, 12):
                tf.extractall(tmp_path, filter="data")
            else:
                tf.extractall(tmp_path)

        unpacked_repo = tmp_path / prefix
        res = subprocess.run(
            [sys.executable, "-B", str(unpacked_repo / "scripts" / "build.py"), "--check"],
            cwd=str(unpacked_repo),
            capture_output=True,
            text=True,
            timeout=60,
        )
        check(
            "Unpacked .tar.gz passes `scripts/build.py --check` in clean TemporaryDirectory",
            res.returncode == 0,
            (res.stdout.strip().splitlines()[-1] if res.stdout.strip() else res.stderr.strip()[:160]),
        )


def main() -> int:
    parser = argparse.ArgumentParser(description="Clean-room public noncommercial release hygiene verification suite.")
    parser.add_argument(
        "--require-archives",
        action="store_true",
        help="Fail if v<VERSION> release archives are not present in ./releases/ or ../releases/.",
    )
    args = parser.parse_args()

    print("=" * 72)
    print(f"Math-Physics Atlas — Clean-Room Public Noncommercial Hygiene Suite (v{EXPECTED_VERSION})")
    print("=" * 72)

    repo_files = iter_repo_files(REPO_ROOT)
    print(f"Scanning {len(repo_files)} repository files...")

    run_check1(repo_files)
    ver = run_check2()
    run_check3(repo_files)
    run_check4()
    run_check5()
    run_check6(ver, repo_files, require_archives=args.require_archives)

    print("\n" + "=" * 72)
    print(f"SUMMARY: {len(PASSED)} passed, {len(FAILED)} failed")
    if FAILED:
        print("FAILURES:")
        for f in FAILED:
            print(f"  - {f}")
        print("=" * 72)
        return 1
    print("ALL CLEAN-ROOM RELEASE HYGIENE CHECKS PASSED!")
    print("=" * 72)
    return 0


if __name__ == "__main__":
    sys.exit(main())
