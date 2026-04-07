#!/usr/bin/env bash
# Parsing feasibility check — Week 1 non-negotiable #4
# Runs each tool on sample contracts and checks output for:
#   - file_path presence
#   - line_start / line_end presence
#   - SWC / severity info
#
# Supports per-contract solc version via SOLC_VERSION env var in Docker.
#
# Usage: bash scripts/check_parsing.sh

set -euo pipefail

SAMPLES_DIR="evaluation/benchmark/samples"
OUTPUT_DIR="artifacts/parsing_feasibility"
mkdir -p "$OUTPUT_DIR"

CONTRACTS=("reentrancy.sol" "overflow.sol" "selfdestruct.sol")
SOLC_VERSIONS=("0.8.28" "0.7.6" "0.8.28")

echo "=========================================="
echo "PARSING FEASIBILITY CHECK"
echo "=========================================="
echo ""

# --- SLITHER ---
echo "--- Slither ---"
for i in "${!CONTRACTS[@]}"; do
    CONTRACT="${CONTRACTS[$i]}"
    SOLC="${SOLC_VERSIONS[$i]}"
    OUTFILE="${OUTPUT_DIR}/slither_${CONTRACT%.sol}.json"

    echo -n "  ${CONTRACT} (solc ${SOLC})... "
    docker run --rm \
        -e SOLC_VERSION="${SOLC}" \
        -v "$(pwd)/${SAMPLES_DIR}:/contracts:ro" \
        scanners-slither \
        "/contracts/${CONTRACT}" \
        --json /dev/stdout \
        --solc-remaps "" \
        2>/dev/null > "$OUTFILE" || true

    if [ -s "$OUTFILE" ]; then
        HAS_LINES=$(python3 -c "
import json, sys
try:
    d = json.load(open('$OUTFILE'))
    dets = d.get('results',{}).get('detectors',[])
    has_file = any(e.get('source_mapping',{}).get('filename_relative','')
                   for det in dets for e in det.get('elements',[]))
    has_lines = any(e.get('source_mapping',{}).get('lines',[])
                    for det in dets for e in det.get('elements',[]))
    print(f'findings={len(dets)} file_path={has_file} line_range={has_lines}')
except: print('PARSE_ERROR')
" 2>/dev/null || echo "SCRIPT_ERROR")
        echo "$HAS_LINES"
    else
        echo "NO OUTPUT"
    fi
done

echo ""

# --- MYTHRIL ---
echo "--- Mythril ---"
for i in "${!CONTRACTS[@]}"; do
    CONTRACT="${CONTRACTS[$i]}"
    SOLC="${SOLC_VERSIONS[$i]}"
    OUTFILE="${OUTPUT_DIR}/mythril_${CONTRACT%.sol}.json"

    echo -n "  ${CONTRACT} (solc ${SOLC})... "
    # Capture both stdout and stderr — Mythril outputs JSON to stdout on exit 1
    timeout 180 docker run --rm \
        -e SOLC_VERSION="${SOLC}" \
        -v "$(pwd)/${SAMPLES_DIR}:/contracts:ro" \
        scanners-mythril \
        analyze "/contracts/${CONTRACT}" \
        --execution-timeout 60 \
        -o json \
        > "$OUTFILE" 2>/dev/null || true

    if [ -s "$OUTFILE" ]; then
        HAS_LINES=$(python3 -c "
import json, sys
try:
    d = json.load(open('$OUTFILE'))
    issues = d.get('issues',[])
    has_file = any(i.get('filename','') for i in issues)
    has_lines = any(i.get('lineno',0) > 0 for i in issues)
    has_swc = any(i.get('swc-id','') for i in issues)
    print(f'issues={len(issues)} file_path={has_file} lineno={has_lines} swc={has_swc}')
except: print('PARSE_ERROR')
" 2>/dev/null || echo "SCRIPT_ERROR")
        echo "$HAS_LINES"
    else
        echo "NO OUTPUT (may have timed out)"
    fi
done

echo ""
echo "=========================================="
echo "Raw outputs saved to: ${OUTPUT_DIR}/"
echo "Review manually to verify extraction logic."
echo "=========================================="
