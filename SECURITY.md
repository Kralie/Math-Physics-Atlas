# Security & Scientific Integrity Policy

## Architecture Security Posture

`Kralie/Math-Physics-Atlas` (`math-physics-atlas`) is a **100% static, offline-first public noncommercial educational application**:

- **Zero backend servers, zero databases, zero authentication tokens, and zero user accounts.**
- **Zero telemetry, analytics, external CDN scripts, or runtime network calls** — the compiled `dist/index.html` enforces a strict Content Security Policy (CSP) that blocks remote script/network execution and operates completely offline via `file://` or `scripts/serve.py` (`127.0.0.1` loopback only).
- **Hardened local preview server (`scripts/serve.py`)** — binds strictly to loopback (`127.0.0.1`), applies security response headers, disables directory listing (`403 Forbidden`), and enforces an explicit static-asset path allowlist (`dist/`, `textbook/`, `data/`, `docs/`, `LICENSES/`, `examples/`, `schemas/`, `skills/`, and root docs) with an **HTTP `403 Forbidden` guard** against directory traversal, hidden dotfiles, and non-public repository paths (`scripts/`, `tests/`, `.git/`, etc.).
- **Read-only local Agent interfaces (`scripts/atlas_cli.py`, `scripts/atlas_mcp.py`)** — operate strictly offline over local repository files (`data/`, `textbook/`) with zero network access, zero shell execution, zero file writes, strict schema argument validation, and strict path-confinement checks.
- **Local-only learner state** — study progress, bookmarks, and quiz records are stored exclusively in browser `localStorage` and can be exported/imported as plain JSON under user control, with strict schema validation and safe DOM rendering.
- **Zero third-party Python runtime dependencies** for building, serving, packaging, and running the Agent CLI/MCP server (`Python 3.9+` stdlib only).

## Supported Versions

| Version | Security & Errata Support |
| :--- | :--- |
| `2.0.0-rc.4` (current public noncommercial release candidate) | Actively supported |
| `2.0.0-rc.1` | Superseded by `2.0.0-rc.4` |
| `1.0.0-rc.4` | Superseded by `2.0.0-rc.4` |
| `1.0.0-rc.3` | Superseded by `2.0.0-rc.4` |
| `1.0.0-rc.2` | Superseded by `2.0.0-rc.4` |
| `1.0.0-rc.1` | Superseded by `2.0.0-rc.4` |

## Reporting a Security Vulnerability (XSS, CSP Bypass, Build/Server/MCP Issues)

Although `Math-Physics-Atlas` has no remote backend, client-side or local-tool vulnerabilities—such as DOM-based XSS via imported progress JSON or URL hash parameters, Content Security Policy (CSP) regressions, unsafe HTML interpolation in `src/js/`, path allowlist / `403` guard bypasses in `scripts/serve.py`, or unintended file access / spoiler leakage in `scripts/atlas_mcp.py`—are treated seriously.

Please **do not** disclose exploitable security vulnerabilities in public issues before maintainer **Kralie** has had a chance to patch them:

1. Submit a confidential report via GitHub **Private Vulnerability Reporting** on `Kralie/Math-Physics-Atlas`: <https://github.com/Kralie/Math-Physics-Atlas/security/advisories/new>.
2. Include:
   - Affected file(s) and commit hash or release tag (e.g., `v2.0.0-rc.4`).
   - Minimal reproduction steps or proof-of-concept payload.
   - Expected vs. actual behavior and potential impact.
3. Maintainer **Kralie** aims to acknowledge receipt within **72 hours** and publish a fix and advisory promptly upon confirmation.

## Reporting Mathematical, Physical, or Pedagogical Errata

Equation sign errors, broken unit conversions, numerical kernel inaccuracies, quiz key errors, or citation mismatches are **not** security vulnerabilities and should be reported publicly using the **[Mathematical / Physical Errata](.github/ISSUE_TEMPLATE/math-errata.md)** issue template at <https://github.com/Kralie/Math-Physics-Atlas/issues> so readers can review and verify the fix transparently.
