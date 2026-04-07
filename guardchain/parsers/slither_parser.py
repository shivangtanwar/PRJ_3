"""Parser for Slither JSON output → unified Finding objects."""

import json
from pathlib import Path
from typing import Optional

from ..core.models import Finding, LineRange, ToolName
from ..core.taxonomy import map_slither_detector
from ..core.severity import map_slither_severity


def parse_slither_output(json_path: str) -> list[Finding]:
    """Parse Slither JSON output into unified Finding objects.

    Slither JSON format (via `slither . --json output.json`):
    {
        "success": true,
        "error": null,
        "results": {
            "detectors": [
                {
                    "check": "reentrancy-eth",
                    "impact": "High",
                    "confidence": "Medium",
                    "description": "...",
                    "elements": [
                        {
                            "type": "...",
                            "name": "...",
                            "source_mapping": {
                                "filename_relative": "contracts/Reentrancy.sol",
                                "lines": [15, 16, 17, 18, 19, 20],
                                ...
                            }
                        }
                    ]
                }
            ]
        }
    }
    """
    with open(json_path, "r") as f:
        data = json.load(f)

    findings: list[Finding] = []

    if not data.get("success", False):
        return findings

    detectors = data.get("results", {}).get("detectors", [])

    for detector in detectors:
        check_name = detector.get("check", "")
        impact = detector.get("impact", "")
        confidence = detector.get("confidence", "")
        description = detector.get("description", "")

        swc_id = map_slither_detector(check_name)
        unified_sev = map_slither_severity(impact, confidence)

        # Extract file path and line range from elements
        file_path, line_range = _extract_location(detector.get("elements", []))

        if file_path and line_range:
            findings.append(Finding(
                tool=ToolName.SLITHER,
                swc_id=swc_id,
                unified_severity=unified_sev,
                file_path=file_path,
                line_range=line_range,
                description=description,
                confidence=_normalize_confidence(confidence),
                raw_severity=impact,
                raw_confidence=confidence,
                raw=detector,
            ))

    return findings


def _extract_location(elements: list[dict]) -> tuple[Optional[str], Optional[LineRange]]:
    """Extract the primary file path and line range from Slither elements.

    Uses the first element with a valid source_mapping.
    """
    for elem in elements:
        sm = elem.get("source_mapping", {})
        filename = sm.get("filename_relative", "")
        lines = sm.get("lines", [])

        if filename and lines:
            return filename, LineRange(start=min(lines), end=max(lines))

    return None, None


def _normalize_confidence(confidence: str) -> float:
    """Normalize Slither confidence to 0-1 float."""
    mapping = {"high": 0.9, "medium": 0.6, "low": 0.3}
    return mapping.get(confidence.lower().strip(), 0.5)
