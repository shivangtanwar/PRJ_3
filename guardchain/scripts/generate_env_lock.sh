#!/usr/bin/env bash
# Generate environment.lock with pinned tool versions and Docker image digests.
# Run after building Docker images.
# Output: environment.lock (JSON)

set -euo pipefail

OUTPUT="${1:-environment.lock}"

echo "Generating environment.lock..."

# Python version
PYTHON_VERSION=$(python3 --version 2>&1 | awk '{print $2}')

# Docker image digests
get_digest() {
    docker inspect --format='{{index .RepoDigests 0}}' "$1" 2>/dev/null || echo "not-built"
}

SLITHER_DIGEST=$(get_digest "guardchain-scanners-slither" || echo "not-built")
MYTHRIL_DIGEST=$(get_digest "guardchain-scanners-mythril" || echo "not-built")
ECHIDNA_DIGEST=$(get_digest "guardchain-scanners-echidna" || echo "not-built")

# Tool versions from containers
get_tool_version() {
    docker run --rm "$1" --version 2>/dev/null || echo "not-built"
}

SLITHER_VERSION=$(docker run --rm guardchain-scanners-slither --version 2>/dev/null | head -1 || echo "not-built")
MYTHRIL_VERSION=$(docker run --rm guardchain-scanners-mythril version 2>/dev/null | head -1 || echo "not-built")
ECHIDNA_VERSION=$(docker run --rm guardchain-scanners-echidna --version 2>/dev/null | head -1 || echo "not-built")

# Generate JSON
cat > "$OUTPUT" <<EOF
{
  "generated_at": "$(date -u +%Y-%m-%dT%H:%M:%SZ)",
  "python_version": "${PYTHON_VERSION}",
  "tools": {
    "slither": {
      "version": "${SLITHER_VERSION}",
      "docker_digest": "${SLITHER_DIGEST}",
      "pip_package": "slither-analyzer==0.10.4"
    },
    "mythril": {
      "version": "${MYTHRIL_VERSION}",
      "docker_digest": "${MYTHRIL_DIGEST}",
      "pip_package": "mythril==0.24.8",
      "timeout": "TO_BE_SET_AFTER_PROFILING",
      "max_depth": "default",
      "solver": "z3",
      "solver_timeout": "30000"
    },
    "echidna": {
      "version": "${ECHIDNA_VERSION}",
      "docker_digest": "${ECHIDNA_DIGEST}",
      "seed": "TO_BE_SET",
      "time_budget": "TO_BE_SET",
      "num_runs": "TO_BE_SET"
    }
  },
  "solc_versions": {
    "default": "0.8.28",
    "note": "Per-contract versions specified in manifest.json"
  }
}
EOF

echo "✓ Written to ${OUTPUT}"
cat "$OUTPUT"
