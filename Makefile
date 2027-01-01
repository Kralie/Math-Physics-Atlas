PYTHON ?= python3
PORT ?= 8000
OUT_DIR ?= releases
VERSION := $(shell $(PYTHON) -c "from pathlib import Path; p = Path('VERSION'); print(p.read_text(encoding='utf-8').strip() if p.exists() else '3.0.0-rc.1')")

.PHONY: help build check-build serve agent-cli agent-mcp test test-agent examples release clean clean-dist clean-release

help:
	@echo "math-physics-atlas (v$(VERSION)) Makefile targets:"
	@echo "  make build          Build dist/index.html, atlas_data_bundle.json, textbook_compiled.md, agent_catalog.json, llms.txt"
	@echo "  make check-build    Verify all 5 dist/ artifacts are up-to-date and reproducible"
	@echo "  make serve          Launch local offline preview server (PORT=$(PORT))"
	@echo "  make agent-cli      Show agent-native CLI catalog summary (scripts/atlas_cli.py catalog)"
	@echo "  make agent-mcp      Start zero-dependency MCP stdio server (scripts/atlas_mcp.py)"
	@echo "  make test           Run all 6 automated verification suites in tests/"
	@echo "  make test-agent     Run zero-dependency agent-interface E2E suite (tests/verify_agent_interfaces.py)"
	@echo "  make examples       Run all 5 standalone classroom & agent-tutoring Python examples"
	@echo "  make release        Export .tar.gz, .zip, and SHA256SUMS.txt into $(OUT_DIR)/ (override OUT_DIR=../releases)"
	@echo "  make clean-dist     Remove generated dist/ build outputs"
	@echo "  make clean-release  Remove exported release archives and checksums from $(OUT_DIR)/"
	@echo "  make clean          Remove generated build outputs, release archives, and Python caches"

build:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/build.py

check-build:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/build.py --check

serve:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/serve.py --port $(PORT)

agent-cli:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/atlas_cli.py catalog --format md

agent-mcp:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/atlas_mcp.py

test-agent:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_agent_interfaces.py

test:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_math_physics.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_atlas_graph.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_html_app.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_agent_interfaces.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_template_contract.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u tests/verify_release_hygiene.py

examples:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u examples/01_svd_coupled_oscillator.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u examples/02_fourier_gibbs_uncertainty.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u examples/03_kepler_verlet_quantum_tunneling.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u examples/04_pendulum_mismatch_dark_uncertainty.py
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) -u examples/05_agent_socratic_tutoring_demo.py

release:
	PYTHONDONTWRITEBYTECODE=1 $(PYTHON) scripts/export_release.py --out-dir $(OUT_DIR)

clean-dist:
	$(PYTHON) -c "import pathlib; [pathlib.Path(p).unlink(missing_ok=True) for p in ('dist/index.html', 'dist/atlas_data_bundle.json', 'dist/textbook_compiled.md', 'dist/agent_catalog.json', 'dist/llms.txt')]"

clean-release:
	$(PYTHON) -c "import pathlib; d = pathlib.Path('$(OUT_DIR)'); [p.unlink(missing_ok=True) for pat in ('math-physics-atlas-v*.tar.gz', 'math-physics-atlas-v*.zip', 'SHA256SUMS.txt') for p in (d.glob(pat) if d.is_dir() else [])]"

clean: clean-dist clean-release
	$(PYTHON) -c "import pathlib, shutil; [shutil.rmtree(p, ignore_errors=True) for p in (pathlib.Path('__pycache__'), pathlib.Path('scripts/__pycache__'), pathlib.Path('tests/__pycache__'), pathlib.Path('examples/__pycache__'))]"
