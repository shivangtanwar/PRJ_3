"""Taxonomy mapping: tool-specific detector names → unified SWC IDs.

This is the canonical mapping table for cross-tool comparison.
Unmappable detectors are flagged as SWC-UNKNOWN and excluded from cross-tool metrics.

Source: Slither documentation + manual verification.
Frozen before first benchmark run per Evaluation Spec v4.
"""

# Slither detector name → SWC ID
# Reference: https://github.com/crytic/slither/wiki/Detector-Documentation

SLITHER_TO_SWC: dict[str, str] = {
    # === SWC-107: Reentrancy ===
    "reentrancy-eth": "SWC-107",
    "reentrancy-no-eth": "SWC-107",
    "reentrancy-benign": "SWC-107",
    "reentrancy-unlimited-gas": "SWC-107",
    "reentrancy-events": "SWC-107",

    # === SWC-101: Integer Overflow/Underflow ===
    # Note: Slither doesn't have a direct overflow detector for Solidity >=0.8
    # (compiler handles it). For <0.8 contracts, these are relevant:

    # === SWC-106: Unprotected Selfdestruct ===
    "suicidal": "SWC-106",

    # === SWC-105: Unprotected Ether Withdrawal ===
    "arbitrary-send-eth": "SWC-105",
    "arbitrary-send-erc20": "SWC-105",
    "arbitrary-send-erc20-permit": "SWC-105",

    # === SWC-112: Delegatecall to Untrusted Callee ===
    "controlled-delegatecall": "SWC-112",

    # === SWC-104: Unchecked Call Return Value ===
    "unchecked-lowlevel": "SWC-104",
    "unchecked-send": "SWC-104",
    "unchecked-transfer": "SWC-104",

    # === SWC-115: Authorization through tx.origin ===
    "tx-origin": "SWC-115",

    # === SWC-100: Function Default Visibility ===
    "external-function": "SWC-100",

    # === SWC-116: Block Timestamp Dependence ===
    "timestamp": "SWC-116",
    "weak-prng": "SWC-116",

    # === SWC-109: Uninitialized Storage Pointer ===
    "uninitialized-state": "SWC-109",
    "uninitialized-storage": "SWC-109",
    "uninitialized-local": "SWC-109",

    # === SWC-110: Assert Violation ===
    # Slither doesn't directly map to SWC-110, but incorrect-equality can be related
    "incorrect-equality": "SWC-110",

    # === SWC-113: DoS with Failed Call ===
    "calls-loop": "SWC-113",

    # === SWC-114: Transaction Order Dependence ===
    # No direct Slither detector

    # === SWC-103: Floating Pragma ===
    "pragma": "SWC-103",

    # === SWC-108: State Variable Default Visibility ===
    # Covered by Slither's naming/visibility checks

    # === Detectors that don't map cleanly to SWC ===
    # These are flagged as SWC-UNKNOWN and tracked separately
}

# Detectors known to have no clean SWC mapping
UNMAPPABLE_SLITHER_DETECTORS: set[str] = {
    "naming-convention",
    "solc-version",
    "unused-state",
    "unused-return",
    "dead-code",
    "constable-states",
    "immutable-states",
    "too-many-digits",
    "low-level-calls",
    "similar-names",
    "assembly",
    "redundant-statements",
    "shadowing-state",
    "shadowing-local",
    "shadowing-builtin",
    "missing-zero-check",
    "missing-inheritance",
    "locked-ether",
    "costly-loop",
    "variable-scope",
    "boolean-cst",
    "boolean-equal",
    "divide-before-multiply",
    "events-access",
    "events-maths",
    "void-cst",
    "reentrancy-unlimited-gas",
}


# Mythril already outputs SWC IDs directly — no mapping needed
# Echidna outputs property violations — mapping is per-property (defined at property creation)


def map_slither_detector(detector_name: str) -> str:
    """Map a Slither detector name to its SWC ID.

    Returns:
        SWC ID string (e.g., "SWC-107") or "SWC-UNKNOWN" if unmappable.
    """
    if detector_name in UNMAPPABLE_SLITHER_DETECTORS:
        return "SWC-UNKNOWN"
    return SLITHER_TO_SWC.get(detector_name, "SWC-UNKNOWN")


def is_mappable(detector_name: str) -> bool:
    """Check if a Slither detector has a known SWC mapping."""
    return detector_name in SLITHER_TO_SWC


# ── Solhint rule → SWC mapping ───────────────────────────────────────────

SOLHINT_TO_SWC: dict[str, str] = {
    # === SWC-100: Function/State Default Visibility ===
    "func-visibility": "SWC-100",
    "state-visibility": "SWC-100",

    # === SWC-103: Floating Pragma ===
    "compiler-version": "SWC-103",

    # === SWC-104: Unchecked Call Return Value ===
    "check-send-result": "SWC-104",

    # === SWC-106: Unprotected Selfdestruct ===
    "avoid-suicide": "SWC-106",

    # === SWC-107: Reentrancy ===
    "reentrancy": "SWC-107",

    # === SWC-115: Authorization through tx.origin ===
    "avoid-tx-origin": "SWC-115",

    # === SWC-107: Reentrancy ===
    "reentrancy": "SWC-107",

    # === SWC-116: Block Timestamp Dependence ===
    "not-rely-on-time": "SWC-116",
}

UNMAPPABLE_SOLHINT_RULES: set[str] = {
    "no-unused-vars",
    "no-inline-assembly",
    "no-empty-blocks",
    "no-complex-fallback",
    "max-line-length",
    "no-console",
    "reason-string",
    "gas-custom-errors",
    "gas-struct-packing",
}


def map_solhint_rule(rule_id: str) -> str:
    """Map a Solhint rule ID to its SWC ID.

    Returns:
        SWC ID string (e.g., "SWC-100") or "SWC-UNKNOWN" if unmappable.
    """
    if rule_id in UNMAPPABLE_SOLHINT_RULES:
        return "SWC-UNKNOWN"
    return SOLHINT_TO_SWC.get(rule_id, "SWC-UNKNOWN")
