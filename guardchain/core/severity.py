"""Unified severity mapping as defined in Evaluation Spec v4.

Maps tool-native severity/confidence to unified {CRITICAL, HIGH, MEDIUM, LOW}.
Raw tool severities are preserved in Finding.raw_severity.
"""

from .models import UnifiedSeverity, ToolName


def map_slither_severity(severity: str, confidence: str) -> UnifiedSeverity:
    """Map Slither severity × confidence → unified severity.

    Slither reports: High/Medium/Low/Informational severity
                   + High/Medium/Low confidence
    """
    sev = severity.lower().strip()
    conf = confidence.lower().strip()

    if sev == "high":
        if conf in ("high", "medium"):
            return UnifiedSeverity.CRITICAL
        else:  # low confidence
            return UnifiedSeverity.HIGH
    elif sev == "medium":
        return UnifiedSeverity.MEDIUM
    else:  # low, informational
        return UnifiedSeverity.LOW


def map_mythril_severity(severity: str) -> UnifiedSeverity:
    """Map Mythril severity → unified severity.

    Mythril reports: High/Medium/Low severity.
    """
    sev = severity.lower().strip()

    if sev == "high":
        return UnifiedSeverity.CRITICAL
    elif sev == "medium":
        return UnifiedSeverity.HIGH
    else:  # low
        return UnifiedSeverity.LOW


# Echidna property categories → unified severity
# Pre-registered per Eval Spec v4. Do NOT modify after freeze.
ECHIDNA_PROPERTY_SEVERITY: dict[str, UnifiedSeverity] = {
    "fund_loss": UnifiedSeverity.CRITICAL,
    "access_control": UnifiedSeverity.HIGH,
    "other": UnifiedSeverity.MEDIUM,
}


def map_echidna_severity(property_category: str) -> UnifiedSeverity:
    """Map Echidna property category → unified severity.

    Categories are pre-registered before writing properties.
    """
    return ECHIDNA_PROPERTY_SEVERITY.get(
        property_category.lower().strip(),
        UnifiedSeverity.MEDIUM
    )


def map_severity(tool: ToolName, severity: str, confidence: str = "",
                 property_category: str = "") -> UnifiedSeverity:
    """Unified severity mapper for any tool."""
    if tool == ToolName.SLITHER:
        return map_slither_severity(severity, confidence)
    elif tool == ToolName.MYTHRIL:
        return map_mythril_severity(severity)
    elif tool == ToolName.ECHIDNA:
        return map_echidna_severity(property_category)
    else:
        raise ValueError(f"Unknown tool: {tool}")
