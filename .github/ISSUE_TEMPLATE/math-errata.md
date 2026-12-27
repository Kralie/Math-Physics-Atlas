---
name: Mathematical or Physical Errata
about: Report an equation error, unit mismatch, numerical inaccuracy, quiz key flaw, or citation error
title: "[Errata]: "
labels: ["errata", "scientific-review"]
assignees: ""
---

## Affected Location

- **Module / Primer / Quiz ID** (e.g., `PR02`, `M06`, `Q18`, `examples/02`):
- **File path(s)** (e.g., `textbook/03_...md`, `data/atlas_content.json`, `src/js/...`):
- **Version / Tag** (e.g., `v1.0.0-rc.4`):

## Exact Quote or Observed Output

Paste the exact formula, parameter value, simulation readout, or quiz item as currently shown.

## Expected Mathematical or Physical Result

State the corrected derivation, boundary condition, sign convention, unit, or numerical value.

## Authoritative Reference or Verification Script

Cite a primary source (e.g., NIST DLMF, JCGM GUM, CODATA, standard textbook) and, if possible, include a short Python/SymPy snippet demonstrating the discrepancy.

```python
# Optional minimal verification snippet
```

## Proposed Fix Checklist

- [ ] Update `data/atlas_content.json`, `data/tutor_hints.json` (if quiz options/hints/distractors changed), and/or `textbook/` so app, textbook, and agent interfaces stay synchronized.
- [ ] Add or update a regression assertion in `tests/verify_math_physics.py` and/or `tests/verify_agent_interfaces.py`.
- [ ] Re-run `make build && make test`.
