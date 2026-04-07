#!/bin/bash
# Entrypoint wrapper for Slither with runtime solc version selection.
# Set SOLC_VERSION env var to choose compiler version.
# Default: 0.8.28

set -e

if [ -n "$SOLC_VERSION" ]; then
    solc-select use "$SOLC_VERSION" >&2 2>&1 || {
        echo "ERROR: solc $SOLC_VERSION not installed. Available:" >&2
        solc-select versions >&2
        exit 1
    }
fi

exec slither "$@"
