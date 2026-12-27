#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Zero-dependency local HTTP server for Math-Physics Atlas (Python 3.9+ stdlib only).

Serves dist/ (defaulting `/` to dist/index.html) with strict allowlisted read-only
fallback to public repository documentation/data directories so linked files in
textbook/, data/, docs/, LICENSES/, and examples/ open cleanly with UTF-8 charsets.

Usage:
  python3 scripts/serve.py
  python3 scripts/serve.py --host 127.0.0.1 --port 8080 --open
"""

from __future__ import annotations

import argparse
import http.server
import socketserver
import sys
import urllib.parse
import webbrowser
from pathlib import Path
from typing import List, Optional, Tuple

ALLOWED_REPO_DIRS = frozenset({"dist", "textbook", "data", "docs", "LICENSES", "examples", "schemas", "skills"})
ALLOWED_REPO_FILES = frozenset({
    "README.md",
    "README.en.md",
    "SOURCES_AND_LICENSES.md",
    "LICENSE",
    "NOTICE",
})

UTF8_MIME_OVERRIDES = {
    ".md": "text/plain; charset=utf-8",
    ".csv": "text/plain; charset=utf-8",
    ".txt": "text/plain; charset=utf-8",
    ".cff": "text/plain; charset=utf-8",
    ".py": "text/plain; charset=utf-8",
    ".json": "application/json; charset=utf-8",
    ".html": "text/html; charset=utf-8",
    ".htm": "text/html; charset=utf-8",
    ".css": "text/css; charset=utf-8",
    ".js": "application/javascript; charset=utf-8",
    ".mjs": "application/javascript; charset=utf-8",
    ".svg": "image/svg+xml; charset=utf-8",
}

EXTENSIONLESS_UTF8_FILES = frozenset({"LICENSE", "NOTICE"})


class AtlasHTTPRequestHandler(http.server.SimpleHTTPRequestHandler):
    """Serve dist/ first, with strict allowlisted read-only fallback inside repo_root."""

    dist_dir: Path
    repo_root: Path
    _resolved_target: Optional[Path] = None

    def _validate_and_resolve(self, raw_path: str) -> Tuple[Optional[Path], int, str]:
        """Validate request URL and resolve to a safe path inside repo_root or return an HTTP error."""
        parsed = urllib.parse.urlsplit(raw_path)
        if parsed.scheme or parsed.netloc or raw_path.startswith("//"):
            return None, 403, "External or protocol-relative URL paths are forbidden"
        raw_url_path = parsed.path

        # Reject raw backslashes or NUL bytes before decoding
        if "\\" in raw_url_path or "\x00" in raw_url_path:
            return None, 403, "Forbidden path characters"

        decoded = urllib.parse.unquote(raw_url_path)
        double_decoded = urllib.parse.unquote(decoded)
        for candidate in (decoded, double_decoded):
            if "\\" in candidate or "\x00" in candidate:
                return None, 403, "Forbidden path characters"

        raw_segments = [seg for seg in decoded.split("/") if seg != ""]
        for seg in raw_segments:
            if seg in (".", "..") or seg.startswith(".") or "\\" in seg or "\x00" in seg:
                return None, 403, "Path traversal or hidden path access is forbidden"

        # Also check double-decoded segments for encoded traversal/hidden tricks
        for seg in (s for s in double_decoded.split("/") if s != ""):
            if seg in (".", "..") or seg.startswith("."):
                return None, 403, "Encoded path traversal or hidden path access is forbidden"

        root_resolved = self.repo_root.resolve()
        dist_resolved_root = self.dist_dir.resolve()

        def _is_safe_resolved(p: Path) -> bool:
            try:
                rp = p.resolve()
            except OSError:
                return False
            if not rp.is_relative_to(root_resolved):
                return False
            rel = rp.relative_to(root_resolved)
            if any(part.startswith(".") for part in rel.parts):
                return False
            if not rel.parts:
                return True
            top = rel.parts[0]
            if len(rel.parts) == 1 and rp.is_file():
                return top in ALLOWED_REPO_FILES
            return top in ALLOWED_REPO_DIRS

        # Root request -> serve primary dist/ (index.html)
        if not raw_segments:
            if not _is_safe_resolved(dist_resolved_root):
                return None, 403, "Forbidden root target"
            return dist_resolved_root, 200, "OK"

        # 1) Check inside primary dist_dir first (e.g. /index.html, /atlas_data_bundle.json)
        dist_candidate = self.dist_dir.joinpath(*raw_segments)
        try:
            dist_resolved = dist_candidate.resolve()
        except OSError:
            return None, 403, "Invalid path"

        if dist_resolved.exists():
            if not dist_resolved.is_relative_to(dist_resolved_root) or not _is_safe_resolved(dist_resolved):
                return None, 403, "Forbidden path outside dist root"
            return dist_resolved, 200, "OK"

        # 2) Fallback to strictly allowlisted repository paths
        top_seg = raw_segments[0]
        if top_seg not in ALLOWED_REPO_DIRS and not (len(raw_segments) == 1 and top_seg in ALLOWED_REPO_FILES):
            return None, 403, "Path is outside the public read-only allowlist"

        repo_candidate = self.repo_root.joinpath(*raw_segments)
        try:
            repo_resolved = repo_candidate.resolve()
        except OSError:
            return None, 403, "Invalid path"

        if not _is_safe_resolved(repo_resolved):
            return None, 403, "Symlink or path escapes allowlisted repository root"

        if not repo_resolved.exists():
            return None, 404, "File not found"

        return repo_resolved, 200, "OK"

    def send_head(self):  # type: ignore[override]
        target, status, msg = self._validate_and_resolve(self.path)
        if target is None or status != 200:
            self._resolved_target = None
            self.send_error(status, msg)
            return None
        self._resolved_target = target
        return super().send_head()

    def translate_path(self, path: str) -> str:
        if self._resolved_target is not None:
            return str(self._resolved_target)
        target, status, _msg = self._validate_and_resolve(path)
        if target is not None and status == 200:
            return str(target)
        # Never fall back to an existing file on invalid paths
        return str(self.repo_root / "__forbidden_nonexistent_target__")

    def guess_type(self, path: str) -> str:
        p = Path(path)
        ext = p.suffix.lower()
        if ext in UTF8_MIME_OVERRIDES:
            return UTF8_MIME_OVERRIDES[ext]
        if not ext and p.name in EXTENSIONLESS_UTF8_FILES:
            return "text/plain; charset=utf-8"
        return super().guess_type(path)

    def list_directory(self, path: str):  # type: ignore[override]
        self.send_error(403, "Directory listings are disabled")
        return None

    def end_headers(self) -> None:
        self.send_header("Cache-Control", "no-cache")
        self.send_header("X-Content-Type-Options", "nosniff")
        super().end_headers()


class ReusableThreadingHTTPServer(socketserver.ThreadingMixIn, http.server.HTTPServer):
    daemon_threads = True
    allow_reuse_address = True


def format_browser_host(host: str) -> str:
    if host in ("0.0.0.0", ""):
        return "127.0.0.1"
    if host == "::":
        return "[::1]"
    if ":" in host and not host.startswith("["):
        return f"[{host}]"
    return host


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Serve Math-Physics Atlas locally from dist/ (with strict allowlisted repo fallback)."
    )
    parser.add_argument(
        "--host",
        default="127.0.0.1",
        help="Bind host interface (default: 127.0.0.1).",
    )
    parser.add_argument(
        "--port",
        type=int,
        default=8000,
        help="Bind TCP port (default: 8000; pass 0 for ephemeral port).",
    )
    parser.add_argument(
        "--open",
        action="store_true",
        dest="open_browser",
        help="Automatically open the local URL in the default web browser.",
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
    dist_dir = (repo_root / "dist").resolve()

    if not (dist_dir / "index.html").is_file():
        print(
            "[WARN] dist/index.html not found; serving repository root fallback. "
            "Run `python3 scripts/build.py` first to build the standalone SPA.",
            file=sys.stderr,
        )
        serve_primary = repo_root
    else:
        serve_primary = dist_dir

    class BoundHandler(AtlasHTTPRequestHandler):
        pass

    BoundHandler.dist_dir = serve_primary
    BoundHandler.repo_root = repo_root

    try:
        server = ReusableThreadingHTTPServer((args.host, args.port), BoundHandler)
    except OSError as exc:
        print(f"[ERROR] Failed to bind {args.host}:{args.port}: {exc}", file=sys.stderr)
        return 1

    bound_host, bound_port = server.server_address[0], server.server_address[1]
    display_host = format_browser_host(str(bound_host))
    url = f"http://{display_host}:{bound_port}/"

    print(f"Serving Math-Physics Atlas at {url}")
    print(f"Primary directory : {serve_primary}")
    print(f"Fallback root     : {repo_root}")
    print("Press Ctrl+C to stop.")

    if args.open_browser:
        try:
            webbrowser.open(url)
        except Exception as exc:
            print(f"[WARN] Could not launch browser automatically: {exc}", file=sys.stderr)

    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down local server cleanly...")
    finally:
        server.server_close()

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
