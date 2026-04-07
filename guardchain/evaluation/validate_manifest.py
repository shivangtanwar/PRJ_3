"""Manifest validator for the benchmark dataset.

Validates manifest.json to ensure:
- Required fields present for each contract
- No duplicate contract paths
- SWC IDs are valid
- Instance counts are consistent
- File paths exist (optional, for local validation)

Usage:
    python -m guardchain.evaluation.validate_manifest evaluation/benchmark/manifest.json
"""

import json
import sys
from pathlib import Path


VALID_SWC_IDS = {
    "SWC-100", "SWC-101", "SWC-103", "SWC-104", "SWC-105", "SWC-106",
    "SWC-107", "SWC-108", "SWC-109", "SWC-110", "SWC-111", "SWC-112",
    "SWC-113", "SWC-114", "SWC-115", "SWC-116", "SWC-117", "SWC-118",
    "SWC-119", "SWC-120", "SWC-121", "SWC-122", "SWC-123", "SWC-124",
    "SWC-125", "SWC-126", "SWC-127", "SWC-128", "SWC-129", "SWC-130",
    "SWC-131", "SWC-132", "SWC-133", "SWC-134", "SWC-135", "SWC-136",
}

REQUIRED_CONTRACT_FIELDS = {
    "path", "source", "swc_ids", "instances", "solc_version",
}

REQUIRED_INSTANCE_FIELDS = {
    "swc_id", "line_start", "line_end", "description",
}

VALID_LABELS = {"positive", "negative_tier1", "negative_tier2"}
VALID_SPLITS = {"calibration", "validation", "none"}

MANIFEST_SCHEMA = {
    "version": str,
    "frozen_at": str,
    "contracts": list,
}


def validate_manifest(manifest_path: str, check_files: bool = False) -> list[str]:
    """Validate a manifest.json file.

    Returns a list of error messages. Empty list = valid.
    """
    errors: list[str] = []

    # Load
    try:
        with open(manifest_path, "r") as f:
            data = json.load(f)
    except (json.JSONDecodeError, FileNotFoundError) as e:
        return [f"Cannot load manifest: {e}"]

    # Top-level fields
    for field, expected_type in MANIFEST_SCHEMA.items():
        if field not in data:
            errors.append(f"Missing top-level field: '{field}'")
        elif not isinstance(data[field], expected_type):
            errors.append(f"Field '{field}' should be {expected_type.__name__}, "
                          f"got {type(data[field]).__name__}")

    if errors:
        return errors

    contracts = data["contracts"]
    seen_paths: set[str] = set()
    total_instances = 0
    instances_per_swc: dict[str, int] = {}

    for i, contract in enumerate(contracts):
        prefix = f"contracts[{i}]"

        # Required fields
        for field in REQUIRED_CONTRACT_FIELDS:
            if field not in contract:
                errors.append(f"{prefix}: missing field '{field}'")

        if errors:
            continue

        path = contract["path"]

        # Duplicate check
        if path in seen_paths:
            errors.append(f"{prefix}: duplicate path '{path}'")
        seen_paths.add(path)

        # Label
        label = contract.get("label", "")
        if label and label not in VALID_LABELS:
            errors.append(f"{prefix}: invalid label '{label}', "
                          f"expected one of {VALID_LABELS}")

        # Split assignment
        split = contract.get("split", "none")
        if split not in VALID_SPLITS:
            errors.append(f"{prefix}: invalid split '{split}', "
                          f"expected one of {VALID_SPLITS}")

        # SWC IDs
        swc_ids = contract.get("swc_ids", [])
        for swc_id in swc_ids:
            if swc_id not in VALID_SWC_IDS:
                errors.append(f"{prefix}: invalid SWC ID '{swc_id}'")

        # Instances
        instances = contract.get("instances", [])
        for j, inst in enumerate(instances):
            inst_prefix = f"{prefix}.instances[{j}]"
            for field in REQUIRED_INSTANCE_FIELDS:
                if field not in inst:
                    errors.append(f"{inst_prefix}: missing field '{field}'")

            if "swc_id" in inst:
                swc = inst["swc_id"]
                if swc not in VALID_SWC_IDS:
                    errors.append(f"{inst_prefix}: invalid SWC ID '{swc}'")
                if swc not in swc_ids:
                    errors.append(f"{inst_prefix}: SWC '{swc}' not in contract swc_ids")
                instances_per_swc[swc] = instances_per_swc.get(swc, 0) + 1

            if "line_start" in inst and "line_end" in inst:
                if inst["line_start"] > inst["line_end"]:
                    errors.append(f"{inst_prefix}: line_start > line_end")
                if inst["line_start"] < 1:
                    errors.append(f"{inst_prefix}: line_start must be >= 1")

        total_instances += len(instances)

        # SWC consistency: every SWC in swc_ids should have at least one instance
        instance_swcs = {inst.get("swc_id") for inst in instances}
        for swc in swc_ids:
            if swc not in instance_swcs and label == "positive":
                errors.append(f"{prefix}: SWC '{swc}' listed but no instance found")

        # File existence (optional)
        if check_files:
            manifest_dir = Path(manifest_path).parent
            contract_file = manifest_dir / path
            if not contract_file.exists():
                errors.append(f"{prefix}: file not found: {contract_file}")

    # Summary stats (not errors, but useful)
    if not errors:
        n_positive = sum(1 for c in contracts if c.get("label") == "positive")
        n_neg_t1 = sum(1 for c in contracts if c.get("label") == "negative_tier1")
        n_neg_t2 = sum(1 for c in contracts if c.get("label") == "negative_tier2")
        n_cal = sum(1 for c in contracts if c.get("split") == "calibration")
        n_val = sum(1 for c in contracts if c.get("split") == "validation")

        print(f"✓ Manifest valid: {len(contracts)} contracts, "
              f"{total_instances} instances")
        print(f"  Positive: {n_positive}, Negative T1: {n_neg_t1}, "
              f"Negative T2: {n_neg_t2}")
        print(f"  Calibration: {n_cal}, Validation: {n_val}")
        print(f"  Instances per SWC: {dict(sorted(instances_per_swc.items()))}")

    return errors


def main():
    if len(sys.argv) < 2:
        print("Usage: python -m guardchain.evaluation.validate_manifest <manifest.json>")
        sys.exit(1)

    manifest_path = sys.argv[1]
    check_files = "--check-files" in sys.argv

    errors = validate_manifest(manifest_path, check_files=check_files)

    if errors:
        print(f"✗ {len(errors)} validation error(s):")
        for err in errors:
            print(f"  - {err}")
        sys.exit(1)
    else:
        sys.exit(0)


if __name__ == "__main__":
    main()
