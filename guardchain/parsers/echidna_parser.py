"""Parser for Echidna output → unified Finding objects.

Echidna outputs property test results. Each violated property maps to a Finding
based on the pre-registered property category → severity mapping.
"""

import json
from typing import Optional

from ..core.models import Finding, LineRange, ToolName
from ..core.severity import map_echidna_severity


# Pre-registered property → (SWC_ID, category) mapping
# This MUST be frozen before writing property tests (Eval Spec v4)
PROPERTY_REGISTRY: dict[str, dict] = {
    # Example entries — filled in when writing Echidna properties
    # "echidna_balance_invariant": {"swc_id": "SWC-107", "category": "fund_loss"},
    # "echidna_owner_check": {"swc_id": "SWC-105", "category": "access_control"},
}


def parse_echidna_output(json_path: str,
                         contract_path: str = "") -> list[Finding]:
    """Parse Echidna JSON output into unified Finding objects.

    Echidna output format varies by version. For v2.2.x with `--format json`:
    [
        {
            "name": "echidna_balance_test",
            "status": "failed",
            "events": [...],
            ...
        }
    ]
    """
    with open(json_path, "r") as f:
        data = json.load(f)

    findings: list[Finding] = []

    # Echidna output can be a list of test results
    tests = data if isinstance(data, list) else data.get("tests", [])

    for test in tests:
        name = test.get("name", "")
        status = test.get("status", "")

        if status != "failed":
            continue

        # Look up pre-registered property mapping
        prop_info = PROPERTY_REGISTRY.get(name, {})
        swc_id = prop_info.get("swc_id", "SWC-UNKNOWN")
        category = prop_info.get("category", "other")

        unified_sev = map_echidna_severity(category)

        # Echidna does NOT report line numbers — this is a known limitation
        # We use the full contract as the span (will be handled in evaluation)
        findings.append(Finding(
            tool=ToolName.ECHIDNA,
            swc_id=swc_id,
            unified_severity=unified_sev,
            file_path=contract_path,
            line_range=LineRange(start=1, end=1),  # Placeholder — no line info
            description=f"Property '{name}' violated",
            confidence=0.8,  # Property violation is fairly reliable
            raw_severity="",
            raw_confidence="",
            raw=test,
        ))

    return findings
