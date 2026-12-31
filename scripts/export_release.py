#!/usr/bin/env python3
# -*- coding: utf-8 -*-
# SPDX-License-Identifier: PolyForm-Noncommercial-1.0.0
"""Deterministic release archive packager for Math-Physics Atlas (Python 3.9+ stdlib only).

Produces reproducible release archives under <repo-root>/releases/ (or --out-dir):
  - math-physics-atlas-<version>.tar.gz  (normalized mtime, uid/gid=0, allowlisted modes, sorted entries)
  - math-physics-atlas-<version>.zip     (normalized timestamp, allowlisted modes, sorted entries)
  - SHA256SUMS.txt                       (standard sha256sum format)

Features:
  - Reads canonical version directly from REPO_ROOT/VERSION (Single Source of Truth).
  - Runs `scripts/build.py --check` automatically before packaging (disable with --skip-build-check)
    so stale dist/ artifacts can never be silently archived.
  - Uses a strict deterministic UNIX permission allowlist (0755 for scripts/*.py, 0644 for all other
    files) and never reads host filesystem st_mode.
  - Supports the SOURCE_DATE_EPOCH environment variable (defaulting to 2026-12-26 00:00:00 UTC).
  - Mirrors all .gitignore exclusions so VCS metadata, caches, editor swap files, and previous
    release archives are never bundled.

Usage:
  python3 scripts/export_release.py
  python3 scripts/export_release.py --out-dir ../releases
  SOURCE_DATE_EPOCH=1798243200 python3 scripts/export_release.py --out-dir ./releases
"""

from __future__ import annotations

import argparse
import datetime
import gzip
import hashlib
import io
import os
import stat
import subprocess
import sys
import tarfile
import zipfile
from pathlib import Path
from typing import List, Optional, Tuple

FALLBACK_VERSION = "2.0.0-rc.4"
# Default fixed deterministic timestamp: 2026-12-29 00:00:00 UTC
DEFAULT_SOURCE_DATE_EPOCH = 1798502400

EXCLUDED_DIR_NAMES = {
    ".git",
    "__pycache__",
    ".pytest_cache",
    ".mypy_cache",
    ".ruff_cache",
    ".venv",
    "venv",
    "ENV",
    "node_modules",
    "build",
    "release",
    "releases",
    ".vscode",
    ".idea",
    "htmlcov",
}

EXCLUDED_DIR_SUFFIXES = (
    ".egg-info",
)

EXCLUDED_FILE_NAMES = {
    ".DS_Store",
    "Thumbs.db",
    ".coverage",
    "SHA256SUMS.txt",
}

EXCLUDED_FILE_SUFFIXES = (
    ".pyc",
    ".pyo",
    ".pyd",
    "$py.class",
    ".tar.gz",
    ".zip",
    ".swp",
    ".swo",
    "~",
)


def read_repo_version(repo_root: Path) -> str:
    """Read canonical SemVer string from REPO_ROOT/VERSION and format as tag `v<version>`."""
    version_file = repo_root / "VERSION"
    if version_file.is_file():
        raw = version_file.read_text(encoding="utf-8").strip()
        if raw:
            return raw if raw.startswith("v") else f"v{raw}"
    return f"v{FALLBACK_VERSION}"


def resolve_deterministic_timestamps() -> Tuple[int, Tuple[int, int, int, int, int, int]]:
    """Resolve deterministic tar mtime and ZIP UTC date_time tuple from SOURCE_DATE_EPOCH."""
    raw_epoch = os.environ.get("SOURCE_DATE_EPOCH", "").strip()
    if raw_epoch:
        try:
            epoch = int(raw_epoch)
        except ValueError as exc:
            raise ValueError(f"Invalid SOURCE_DATE_EPOCH value: {raw_epoch!r}") from exc
    else:
        epoch = DEFAULT_SOURCE_DATE_EPOCH

    dt = datetime.datetime.fromtimestamp(epoch, tz=datetime.timezone.utc)
    # ZIP format supports timestamps starting 1980-01-01 00:00:00
    if dt.year < 1980:
        zip_time = (1980, 1, 1, 0, 0, 0)
    else:
        zip_time = (dt.year, dt.month, dt.day, dt.hour, dt.minute, dt.second)
    return epoch, zip_time


def _is_excluded_dir(name: str) -> bool:
    return name in EXCLUDED_DIR_NAMES or name.endswith(EXCLUDED_DIR_SUFFIXES)


def is_excluded(rel_parts: Tuple[str, ...], is_dir: bool) -> bool:
    for part in rel_parts[:-1]:
        if _is_excluded_dir(part):
            return True
    name = rel_parts[-1]
    if is_dir and _is_excluded_dir(name):
        return True
    if not is_dir:
        if name in EXCLUDED_FILE_NAMES:
            return True
        if name.endswith(EXCLUDED_FILE_SUFFIXES):
            return True
    return False


def collect_release_files(repo_root: Path, out_dir: Optional[Path] = None) -> List[Path]:
    """Deterministically collect all release files sorted by POSIX relative path."""
    resolved_out = out_dir.resolve() if out_dir is not None else None
    collected: List[Path] = []
    for dirpath, dirnames, filenames in os.walk(repo_root):
        cur = Path(dirpath)
        rel_dir = cur.relative_to(repo_root)
        kept_dirs: List[str] = []
        for d in sorted(dirnames):
            cand = (cur / d).resolve()
            if resolved_out is not None and cand == resolved_out:
                continue
            if is_excluded((*rel_dir.parts, d), is_dir=True):
                continue
            kept_dirs.append(d)
        dirnames[:] = kept_dirs

        for fname in sorted(filenames):
            rel_parts = (*rel_dir.parts, fname)
            if is_excluded(rel_parts, is_dir=False):
                continue
            full_path = cur / fname
            if full_path.is_file() and not full_path.is_symlink():
                collected.append(full_path)

    collected.sort(key=lambda p: p.relative_to(repo_root).as_posix())
    return collected


def normalized_mode(rel_posix: str) -> int:
    """Return strictly allowlisted UNIX permissions (0755 for scripts/*.py, 0644 otherwise).

    Host filesystem st_mode bits are intentionally never consulted so archives are
    identical across Windows, macOS, and Linux checkouts.
    """
    if rel_posix.startswith("scripts/") and rel_posix.endswith(".py"):
        return 0o755
    return 0o644


def run_build_check(repo_root: Path) -> None:
    """Verify dist/ build outputs are up-to-date before archiving."""
    build_script = repo_root / "scripts" / "build.py"
    if not build_script.is_file():
        raise FileNotFoundError(f"Build script not found: {build_script}")
    res = subprocess.run(
        [sys.executable, "-B", str(build_script), "--check"],
        cwd=str(repo_root),
        capture_output=True,
        text=True,
    )
    if res.returncode != 0:
        detail = (res.stdout + "\n" + res.stderr).strip()
        raise RuntimeError(
            "Pre-release build parity check failed (`scripts/build.py --check`). "
            "Run `python3 scripts/build.py` before exporting release archives.\n"
            f"{detail}"
        )


def build_tar_gz(
    repo_root: Path,
    files: List[Path],
    prefix: str,
    out_path: Path,
    tar_mtime: int,
) -> None:
    """Write a deterministic gzip-compressed tar archive (mtime=0 in gzip header)."""
    with out_path.open("wb") as raw_f:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw_f, mtime=0, compresslevel=9) as gz_f:
            with tarfile.open(fileobj=gz_f, mode="w", format=tarfile.GNU_FORMAT) as tf:
                seen_dirs = set()
                for fpath in files:
                    rel = fpath.relative_to(repo_root)
                    parents = list(rel.parents)[::-1]
                    for parent in parents:
                        dir_arc = prefix if str(parent) == "." else f"{prefix}/{parent.as_posix()}"
                        if dir_arc not in seen_dirs:
                            seen_dirs.add(dir_arc)
                            dinfo = tarfile.TarInfo(name=dir_arc)
                            dinfo.type = tarfile.DIRTYPE
                            dinfo.mode = 0o755
                            dinfo.mtime = tar_mtime
                            dinfo.uid = 0
                            dinfo.gid = 0
                            dinfo.uname = ""
                            dinfo.gname = ""
                            tf.addfile(dinfo)

                    rel_posix = rel.as_posix()
                    data = fpath.read_bytes()
                    info = tarfile.TarInfo(name=f"{prefix}/{rel_posix}")
                    info.size = len(data)
                    info.mode = normalized_mode(rel_posix)
                    info.mtime = tar_mtime
                    info.uid = 0
                    info.gid = 0
                    info.uname = ""
                    info.gname = ""
                    tf.addfile(info, io.BytesIO(data))


def build_zip(
    repo_root: Path,
    files: List[Path],
    prefix: str,
    out_path: Path,
    zip_time: Tuple[int, int, int, int, int, int],
) -> None:
    """Write a deterministic ZIP archive with normalized timestamps and allowlisted permissions."""
    with zipfile.ZipFile(out_path, mode="w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fpath in files:
            rel_posix = fpath.relative_to(repo_root).as_posix()
            zinfo = zipfile.ZipInfo(filename=f"{prefix}/{rel_posix}", date_time=zip_time)
            zinfo.compress_type = zipfile.ZIP_DEFLATED
            zinfo.create_system = 3  # UNIX
            perm = normalized_mode(rel_posix)
            zinfo.external_attr = (stat.S_IFREG | perm) << 16
            zf.writestr(zinfo, fpath.read_bytes())


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_args(argv: List[str]) -> argparse.Namespace:
    repo_default = Path(__file__).resolve().parent.parent
    parser = argparse.ArgumentParser(
        description="Package deterministic Math-Physics Atlas release archives and SHA256SUMS.txt."
    )
    parser.add_argument(
        "--version",
        default=None,
        help="Release version tag (default: read from REPO_ROOT/VERSION as v<semver>).",
    )
    parser.add_argument(
        "--repo-root",
        type=Path,
        default=repo_default,
        help="Repository root directory (default: parent of scripts/).",
    )
    parser.add_argument(
        "--out-dir",
        type=Path,
        default=None,
        help="Output directory for release archives (default: <repo-root>/releases; also supports ../releases).",
    )
    parser.add_argument(
        "--skip-build-check",
        action="store_true",
        help="Skip automatic `scripts/build.py --check` before archiving (not recommended for releases).",
    )
    return parser.parse_args(argv)


def main(argv: Optional[List[str]] = None) -> int:
    args = parse_args(sys.argv[1:] if argv is None else argv)
    repo_root = args.repo_root.resolve()
    out_dir = (args.out_dir if args.out_dir is not None else repo_root / "releases").resolve()

    if not repo_root.is_dir():
        print(f"[ERROR] Repository root does not exist: {repo_root}", file=sys.stderr)
        return 1

    try:
        tar_mtime, zip_time = resolve_deterministic_timestamps()
    except ValueError as exc:
        print(f"[ERROR] {exc}", file=sys.stderr)
        return 1

    if not args.skip_build_check:
        try:
            run_build_check(repo_root)
        except (FileNotFoundError, RuntimeError) as exc:
            print(f"[ERROR] {exc}", file=sys.stderr)
            return 1

    version_tag = args.version if args.version else read_repo_version(repo_root)
    if not version_tag.startswith("v"):
        version_tag = f"v{version_tag}"

    files = collect_release_files(repo_root, out_dir=out_dir)
    if not files:
        print(f"[ERROR] No files found to package under {repo_root}", file=sys.stderr)
        return 1

    out_dir.mkdir(parents=True, exist_ok=True)
    prefix = f"math-physics-atlas-{version_tag}"
    tar_path = out_dir / f"{prefix}.tar.gz"
    zip_path = out_dir / f"{prefix}.zip"
    sums_path = out_dir / "SHA256SUMS.txt"

    build_tar_gz(repo_root, files, prefix, tar_path, tar_mtime=tar_mtime)
    build_zip(repo_root, files, prefix, zip_path, zip_time=zip_time)

    artifacts = sorted([tar_path, zip_path], key=lambda p: p.name)
    checksum_lines = [f"{sha256_file(p)}  {p.name}" for p in artifacts]
    sums_path.write_text("\n".join(checksum_lines) + "\n", encoding="utf-8")

    print(f"Packaged {len(files)} files ({version_tag}, epoch={tar_mtime}) from {repo_root} -> {out_dir}")
    for p, line in zip(artifacts, checksum_lines):
        print(f"  {line} ({p.stat().st_size:,} bytes)")
    print(f"  Wrote {sums_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
