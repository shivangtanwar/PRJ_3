"""Parser for Mythril JSON output → unified Finding objects."""

import json
from pathlib import Path
from typing import Optional

from ..core.models import Finding, LineRange, ToolName
from ..core.severity import map_mythril_severity


def parse_mythril_output(json_path: str) -> list[Finding]:
    """Parse Mythril JSON output into unified Finding objects.

    Mythril JSON format (via `myth analyze . -o json`):
    {
        "error": null,
        "issues": [
            {
                "title": "External Call To User-Supplied Address",
                "swc-id": "107",
                "description": "...",
                "severity": "Low",
                "filename": "/contracts/reentrancy.sol",
                "lineno": 22,
                "code": "...",
                "sourceMap": "..."
            }
        ]
    }
    """
    with open(json_path, "r") as f:
        data = json.load(f)

    findings: list[Finding] = []

    # Mythril doesn't have "success" — it uses "error": null on success
    if data.get("error"):
        return findings

    issues = data.get("issues", [])

    for issue in issues:
        # Mythril uses "swc-id" (hyphenated, bare number like "107")
        raw_swc = issue.get("swc-id", "")
        if raw_swc:
            swc_id = f"SWC-{raw_swc}" if not raw_swc.startswith("SWC-") else raw_swc
        else:
            swc_id = "SWC-UNKNOWN"

        severity = issue.get("severity", "Low")
        unified_sev = map_mythril_severity(severity)

        filename = issue.get("filename", "")
        lineno = issue.get("lineno", 0)

        # Mythril typically reports a single line number
        # Use a small span (same line) as the finding range
        if filename and lineno and lineno > 0:
            line_range = LineRange(start=lineno, end=lineno)

            findings.append(Finding(
                tool=ToolName.MYTHRIL,
                swc_id=swc_id,
                unified_severity=unified_sev,
                file_path=filename,
                line_range=line_range,
                description=issue.get("description", ""),
                confidence=0.7,  # Mythril doesn't report confidence; default
                raw_severity=severity,
                raw_confidence="",
                raw=issue,
            ))

    return findings
