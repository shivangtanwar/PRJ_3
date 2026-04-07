#!/bin/bash
# Entrypoint wrapper for Solhint.
# Runs solhint with JSON formatter on the given file(s).
# Usage: docker run scanners-solhint /contracts/file.sol

set -e

# Use the bundled config
exec solhint --config /config/.solhint.json --formatter json "$@"
