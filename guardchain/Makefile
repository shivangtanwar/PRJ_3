# GuardChain — Unified Smart Contract Security Analysis Pipeline
# ============================================================

.PHONY: setup scan scan-slither scan-mythril profile-mythril validate-manifest \
        check-parsing env-lock docker-build clean help

PYTHON ?= python3
VENV := .venv
PIP := $(VENV)/bin/pip
PY := $(VENV)/bin/python

DOCKER_COMPOSE := docker compose -f scanners/docker-compose.yml
PROJECT := guardchain

# Python path: parent dir so `python -m guardchain.xxx` resolves
export PYTHONPATH := $(shell cd .. && pwd)

# Default sample contract for quick testing
SAMPLE ?= evaluation/benchmark/samples/reentrancy.sol

# Mythril timeout (seconds) — TO BE FROZEN after Week 1 profiling
MYTHRIL_TIMEOUT ?= 300

# ============================================================
# Setup
# ============================================================

setup: $(VENV)/bin/activate  ## Create venv and install deps
	@echo "✓ Setup complete. Activate with: source $(VENV)/bin/activate"

$(VENV)/bin/activate: requirements.txt
	$(PYTHON) -m venv $(VENV)
	$(PIP) install --upgrade pip
	$(PIP) install -r requirements.txt
	touch $(VENV)/bin/activate

# ============================================================
# Docker
# ============================================================

docker-build:  ## Build all scanner Docker images
	$(DOCKER_COMPOSE) build
	@echo "✓ All scanner images built"

# ============================================================
# Scanning
# ============================================================

scan-slither: docker-build  ## Run Slither on SAMPLE contract
	@mkdir -p artifacts/raw
	@echo "Running Slither on $(SAMPLE)..."
	docker run --rm \
		-v "$$(pwd)/$$(dirname $(SAMPLE)):/contracts:ro" \
		scanners-slither \
		"/contracts/$$(basename $(SAMPLE))" \
		--json /dev/stdout > artifacts/raw/slither_output.json 2>/dev/null || true
	@echo "✓ Output: artifacts/raw/slither_output.json"

scan-mythril: docker-build  ## Run Mythril on SAMPLE contract
	@mkdir -p artifacts/raw
	@echo "Running Mythril on $(SAMPLE) (timeout: $(MYTHRIL_TIMEOUT)s)..."
	docker run --rm \
		-v "$$(pwd)/$$(dirname $(SAMPLE)):/contracts:ro" \
		scanners-mythril \
		analyze "/contracts/$$(basename $(SAMPLE))" \
		--execution-timeout $(MYTHRIL_TIMEOUT) \
		-o json > artifacts/raw/mythril_output.json 2>/dev/null || true
	@echo "✓ Output: artifacts/raw/mythril_output.json"

scan: scan-slither scan-mythril  ## Run Slither + Mythril on SAMPLE

# ============================================================
# Evaluation — Week 1
# ============================================================

profile-mythril: docker-build setup  ## Profile Mythril runtime on benchmark contracts
	@mkdir -p artifacts/profiling
	$(PY) -m guardchain.evaluation.profile_mythril \
		--contracts evaluation/benchmark/samples \
		--timeout $(MYTHRIL_TIMEOUT) \
		--output artifacts/profiling

validate-manifest: setup  ## Validate manifest.json
	$(PY) -m guardchain.evaluation.validate_manifest \
		evaluation/benchmark/manifest.json

check-parsing: docker-build  ## Run parsing feasibility check (Week 1 non-negotiable #4)
	bash scripts/check_parsing.sh

# ============================================================
# Reproducibility
# ============================================================

env-lock: docker-build  ## Generate environment.lock
	bash scripts/generate_env_lock.sh environment.lock

# ============================================================
# Utility
# ============================================================

clean:  ## Remove generated artifacts
	rm -rf artifacts/ $(VENV) environment.lock
	@echo "✓ Cleaned"

help:  ## Show this help
	@grep -E '^[a-zA-Z_-]+:.*?## .*$$' $(MAKEFILE_LIST) | \
		awk 'BEGIN {FS = ":.*?## "}; {printf "  \033[36m%-20s\033[0m %s\n", $$1, $$2}'
