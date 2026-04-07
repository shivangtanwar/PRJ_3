"""Parser for Solhint JSON output → unified Finding objects.

Solhint JSON format (via `solhint --formatter json file.sol`):
[
    {
        "line": 14,
        "column": 5,
        "severity": "error",
        "message": "Provide an explicit visibility for setOwner",
        "ruleId": "func-visibility",
        "fix": null
    }
]
"""

import json
from pathlib import Path

from ..core.models import Finding, LineRange, ToolName, UnifiedSeverity
from ..core.taxonomy import map_solhint_rule


# Solhint severity → unified severity
SOLHINT_SEV = {
    "error": UnifiedSeverity.HIGH,
    "warn": UnifiedSeverity.MEDIUM,
    "warning": UnifiedSeverity.MEDIUM,
}


def parse_solhint_output(json_str: str, contract_path: str) -> list[Finding]:
    """Parse Solhint JSON output into unified Finding objects.

    Args:
        json_str: Raw JSON string from solhint --formatter json
        contract_path: The contract file path for context

    Returns:
        List of Finding objects.
    """
    try:
        data = json.loads(json_str)
    except (json.JSONDecodeError, ValueError):
        return []

    if not isinstance(data, list):
        return []

    findings: list[Finding] = []

    for item in data:
        rule_id = item.get("ruleId", "")
        if not rule_id:
            continue

        swc_id = map_solhint_rule(rule_id)
        sev_str = item.get("severity", "warn").lower().strip()
        unified_sev = SOLHINT_SEV.get(sev_str, UnifiedSeverity.LOW)

        line = item.get("line", 0)
        if line <= 0:
            continue

        findings.append(Finding(
            tool=ToolName.SOLHINT,
            swc_id=swc_id,
            unified_severity=unified_sev,
            file_path=contract_path,
            line_range=LineRange(start=line, end=line),
            description=item.get("message", ""),
            confidence=0.8,  # linter rules are deterministic
            raw_severity=sev_str,
            raw_confidence="high",
            raw=item,
        ))

    return findings
